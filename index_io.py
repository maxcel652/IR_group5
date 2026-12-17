
import pickle
from pathlib import Path

from index import build_postings
from textproc import preprocess


def build_index(docs, stem=True):
    """Return the full index dictionary."""

    docs = list(docs)
    doc_len = {}

    for document in docs:
        if "id" not in document:
            raise ValueError("Every document must have an 'id'.")

        doc_id = document["id"]

        if doc_id in doc_len:
            raise ValueError("Duplicate document ID: {}".format(doc_id))

        text = "{} {}".format(
            document.get("T", "") or "",
            document.get("W", "") or "",
        )

        doc_len[doc_id] = len(preprocess(text, stem=stem))

    postings = build_postings(docs, stem=stem)

    total_tokens = sum(doc_len.values())
    avg_len = total_tokens / len(docs) if docs else 0.0

    return {
        "stem": stem,
        "N": len(docs),
        "doc_len": doc_len,
        "avg_len": avg_len,
        "postings": postings,
    }


def save_index(index, path):
    """Write the index to disk at path."""

    required_keys = {"stem", "N", "doc_len", "avg_len", "postings"}

    if not isinstance(index, dict) or not required_keys.issubset(index):
        raise ValueError("Invalid index structure.")

    index_path = Path(path)
    index_path.parent.mkdir(parents=True, exist_ok=True)

    with index_path.open("wb") as index_file:
        pickle.dump(index, index_file, protocol=pickle.HIGHEST_PROTOCOL)


def load_index(path):
    """Read an index from path and return it."""

    index_path = Path(path)

    if not index_path.is_file():
        raise FileNotFoundError(
            "Missing index file: {}".format(index_path)
        )

    with index_path.open("rb") as index_file:
        index = pickle.load(index_file)

    required_keys = {"stem", "N", "doc_len", "avg_len", "postings"}

    if not isinstance(index, dict) or not required_keys.issubset(index):
        raise ValueError("Invalid or incomplete index file.")

    postings = index["postings"]

    index["postings"] = {
        term: {
            doc_id: positions
            for doc_id, positions in document_postings.items()
        }
        for term, document_postings in postings.items()
    }

    index["doc_len"] = {
        doc_id: length
        for doc_id, length in index["doc_len"].items()
    }

    index["N"] = int(index["N"])
    index["avg_len"] = float(index["avg_len"])
    index["stem"] = bool(index["stem"])

    return index


def index_stats(index):
    """Return vocabulary size, posting count, and index size statistics."""

    postings = index["postings"]

    posting_count = sum(
        len(document_postings)
        for document_postings in postings.values()
    )

    size_bytes = len(
        pickle.dumps(index, protocol=pickle.HIGHEST_PROTOCOL)
    )

    total_tokens = sum(index["doc_len"].values())

    return {
        "vocabulary_size": len(postings),
        "vocab_size": len(postings),
        "total_postings": posting_count,
        "posting_count": posting_count,
        "size_bytes": size_bytes,
        "size_on_disk": size_bytes,
        "size_on_disk_bytes": size_bytes,
        "total_tokens": total_tokens,
    }
