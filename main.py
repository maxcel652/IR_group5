"""Command-line tools for building the index and searching Cranfield."""
import argparse
from pathlib import Path

from bm25 import bm25_search
from boolean_search import boolean_search
from cranfield import docs_by_id, load_all
from index_io import build_index, index_stats, load_index, save_index
from phrase_search import find_phrase
from ranking import tfidf_search


INDEX_FILENAMES = {
    True: "index.pkl",
    False: "index_no_stem.pkl",
}


def build_indexes(data_dir="data", index_dir="saved_index"):
    """Build and persist both stemming variants, returning their statistics."""
    docs, _, _ = load_all(data_dir)
    output_dir = Path(index_dir)
    stats = {}
    for stem, filename in INDEX_FILENAMES.items():
        index = build_index(docs, stem=stem)
        path = output_dir / filename
        save_index(index, path)
        stats[stem] = index_stats(index)
        stats[stem]["size_bytes"] = path.stat().st_size
    return stats


def run_search(
    query,
    model="bm25",
    top_k=10,
    stem=True,
    data_dir="data",
    index_dir="saved_index",
):
    """Run a query against the saved index and return result records."""
    if top_k <= 0:
        raise ValueError("top_k must be a positive number.")
    if model not in {"bm25", "tfidf", "boolean", "phrase", "rocchio"}:
        raise ValueError("Unsupported search model: {}".format(model))

    docs, _, _ = load_all(data_dir)
    filename = INDEX_FILENAMES[stem]
    index = load_index(Path(index_dir) / filename)
    documents = docs_by_id(docs)

    if model == "bm25":
        ranked = bm25_search(query, index, k=top_k)
    elif model == "tfidf":
        ranked = tfidf_search(query, index, k=top_k)
    elif model == "boolean":
        ranked = [(doc_id, None) for doc_id in boolean_search(query, index)[:top_k]]
    elif model == "phrase":
        phrase = query.strip()
        if len(phrase) >= 2 and phrase[0] == '"' and phrase[-1] == '"':
            phrase = phrase[1:-1]
        ranked = [
            (doc_id, None)
            for doc_id in sorted(find_phrase(phrase, index))[:top_k]
        ]
    else:
        from improvement import rocchio_search

        ranked = rocchio_search(query, index, k=top_k)

    results = []
    for document_id, score in ranked:
        document = documents.get(document_id)
        if document is None:
            raise RuntimeError(
                "Index returned document {} which is missing from Cranfield data".format(
                    document_id
                )
            )
        results.append(
            {
                "id": document_id,
                "title": document.get("T", "").strip() or "Untitled document",
                "abstract": document.get("W", ""),
                "score": score,
            }
        )
    return results


def main(argv=None):
    """Parse and run a UBaSearch command."""
    parser = argparse.ArgumentParser(description="UBaSearch Cranfield search engine")
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build", help="build and save both indexes")
    build_parser.add_argument("--data-dir", default="data")
    build_parser.add_argument("--index-dir", default="saved_index")

    search_parser = subparsers.add_parser("search", help="search the saved index")
    search_parser.add_argument("query")
    search_parser.add_argument(
        "--model",
        default="bm25",
        choices=["bm25", "tfidf", "boolean", "phrase", "rocchio"],
    )
    search_parser.add_argument("--top-k", type=int, default=10)
    search_parser.add_argument("--no-stem", action="store_true")
    search_parser.add_argument("--data-dir", default="data")
    search_parser.add_argument("--index-dir", default="saved_index")

    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            stats = build_indexes(args.data_dir, args.index_dir)
            for stem in (True, False):
                configuration = "stemming on" if stem else "stemming off"
                values = stats[stem]
                print(
                    "{}: vocabulary {}, postings {}, tokens {}, "
                    "saved bytes {}".format(
                        configuration,
                        values["vocabulary_size"],
                        values["total_postings"],
                        values["total_tokens"],
                        values["size_bytes"],
                    )
                )
        else:
            results = run_search(
                args.query,
                model=args.model,
                top_k=args.top_k,
                stem=not args.no_stem,
                data_dir=args.data_dir,
                index_dir=args.index_dir,
            )
            if not results:
                print("No matching documents found.")
            for rank, result in enumerate(results, start=1):
                score = (
                    "match"
                    if result["score"] is None
                    else "{:.4f}".format(result["score"])
                )
                snippet = " ".join(result["abstract"].split())[:220]
                print(
                    "{:>2}. [doc {}] {} | score: {}\n    {}".format(
                        rank,
                        result["id"],
                        result["title"],
                        score,
                        snippet,
                    )
                )
    except (FileNotFoundError, OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
