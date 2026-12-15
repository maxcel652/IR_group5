"""Flask interface for the UBaSearch Cranfield search engine."""
import re
from functools import lru_cache
from pathlib import Path

from flask import Flask, current_app, has_app_context, render_template, request

from bm25 import bm25_search
from boolean_search import boolean_search
from cranfield import docs_by_id, load_all
from index_io import build_index, load_index, save_index
from phrase_search import find_phrase
from ranking import tfidf_search
from textproc import preprocess


PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_STEMMED_INDEX = PROJECT_ROOT / "saved_index" / "index.pkl"
DEFAULT_UNSTEMMED_INDEX = PROJECT_ROOT / "saved_index" / "index_no_stem.pkl"
SUPPORTED_MODELS = {"bm25", "tfidf", "boolean", "phrase", "rocchio"}


@lru_cache(maxsize=4)
def _load_search_resources(data_dir, stemmed_index_path, unstemmed_index_path):
    """Load corpus and persisted indexes once per configured path set."""
    docs, _, _ = load_all(data_dir)
    if Path(stemmed_index_path).is_file() and Path(unstemmed_index_path).is_file():
        indexes = {
            True: load_index(stemmed_index_path),
            False: load_index(unstemmed_index_path),
        }
    else:
        indexes = {
            True: build_index(docs, stem=True),
            False: build_index(docs, stem=False),
        }
        save_index(indexes[True], stemmed_index_path)
        save_index(indexes[False], unstemmed_index_path)
    for stem, index in indexes.items():
        if index["stem"] is not stem:
            raise ValueError(
                "Saved index {} has an unexpected stemming setting".format(
                    stemmed_index_path if stem else unstemmed_index_path
                )
            )
    return docs_by_id(docs), indexes


def _snippet(abstract, query, limit=240):
    """Extract a short abstract fragment near the first matching query term."""
    text = " ".join((abstract or "").split())
    if len(text) <= limit:
        return text

    terms = preprocess(query, stem=False)
    match_starts = [
        match.start()
        for term in terms
        for match in [re.search(re.escape(term), text, flags=re.IGNORECASE)]
        if match
    ]
    center = min(match_starts) if match_starts else 0
    start = max(0, center - limit // 3)
    end = min(len(text), start + limit)
    if end == len(text):
        start = max(0, end - limit)
    snippet = text[start:end]
    if start:
        snippet = "..." + snippet
    if end < len(text):
        snippet += "..."
    return snippet


def search(q, model, top_k=10, stem=True, resources=None):
    """Return formatted document hits from the requested search model."""
    if not q or not q.strip():
        return []
    if model not in SUPPORTED_MODELS:
        raise ValueError("Choose BM25, TF-IDF, Boolean, or phrase search.")
    if top_k <= 0:
        raise ValueError("top_k must be a positive number.")

    if resources is None:
        config = current_app.config if has_app_context() else {}
        data_dir = str(config.get("DATA_DIR", DEFAULT_DATA_DIR))
        stemmed_path = str(config.get("STEMMED_INDEX_PATH", DEFAULT_STEMMED_INDEX))
        unstemmed_path = str(
            config.get("UNSTEMMED_INDEX_PATH", DEFAULT_UNSTEMMED_INDEX)
        )
        resources = _load_search_resources(data_dir, stemmed_path, unstemmed_path)

    documents, indexes = resources
    index = indexes[stem]
    if model == "bm25":
        ranked = bm25_search(q, index, k=top_k)
    elif model == "tfidf":
        ranked = tfidf_search(q, index, k=top_k)
    elif model == "boolean":
        _validate_boolean_query(q)
        ranked = [(doc_id, None) for doc_id in boolean_search(q, index)[:top_k]]
    elif model == "phrase":
        phrase = q.strip()
        if len(phrase) >= 2 and phrase[0] == '"' and phrase[-1] == '"':
            phrase = phrase[1:-1]
        ranked = [(doc_id, None) for doc_id in sorted(find_phrase(phrase, index))[:top_k]]
    else:
        from improvement import rocchio_search

        ranked = rocchio_search(q, index, k=top_k)

    results = []
    for document_id, score in ranked:
        document = documents.get(document_id)
        if document is None:
            raise RuntimeError(
                "Index returned document {} which is missing from Cranfield data".format(
                    document_id
                )
            )
        abstract = document.get("W", "")
        results.append(
            {
                "id": document_id,
                "title": document.get("T", "").strip() or "Untitled document",
                "snippet": _snippet(abstract, q),
                "abstract": abstract,
                "authors": document.get("A", ""),
                "bibliography": document.get("B", ""),
                "score": score,
            }
        )
    return results


def _validate_boolean_query(query):
    """Reject unbalanced delimiters before Boolean parsing."""
    if query.count('"') % 2:
        raise ValueError("Boolean query has an unmatched quotation mark.")
    depth = 0
    for character in query:
        if character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("Boolean query has an unmatched closing parenthesis.")
    if depth:
        raise ValueError("Boolean query has an unmatched opening parenthesis.")


def create_app(test_config=None):
    """Create the Flask application; saved indexes are loaded on first search."""
    flask_app = Flask(__name__)
    flask_app.config.from_mapping(
        DATA_DIR=str(DEFAULT_DATA_DIR),
        STEMMED_INDEX_PATH=str(DEFAULT_STEMMED_INDEX),
        UNSTEMMED_INDEX_PATH=str(DEFAULT_UNSTEMMED_INDEX),
    )
    if test_config:
        flask_app.config.update(test_config)

    @flask_app.route("/", methods=["GET"])
    def home():
        query = request.args.get("q", "")
        mode = request.args.get("mode", "ranked")
        model = request.args.get("model", "bm25").lower()
        stem_values = request.args.getlist("stem")
        stem = not stem_values or "1" in stem_values
        results = []
        error = None

        if query.strip():
            try:
                if mode not in {"ranked", "boolean", "phrase"}:
                    raise ValueError("Choose ranked, Boolean, or phrase search.")
                selected_model = (
                    model if mode == "ranked" else mode
                )
                if mode == "ranked" and selected_model not in {"bm25", "tfidf"}:
                    raise ValueError("Choose BM25 or TF-IDF for ranked search.")
                resources = _load_search_resources(
                    str(flask_app.config["DATA_DIR"]),
                    str(flask_app.config["STEMMED_INDEX_PATH"]),
                    str(flask_app.config["UNSTEMMED_INDEX_PATH"]),
                )
                results = search(
                    query,
                    selected_model,
                    top_k=10,
                    stem=stem,
                    resources=resources,
                )
            except (FileNotFoundError, OSError, RuntimeError, ValueError) as exc:
                flask_app.logger.exception("Search request failed")
                error = str(exc)

        return render_template(
            "index.html",
            q=query,
            mode=mode,
            model=model,
            stem=stem,
            results=results,
            error=error,
        )

    return flask_app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
