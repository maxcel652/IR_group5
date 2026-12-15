
from textproc import preprocess


def build_postings(docs, stem=True):
    """Return {term: {doc_id: [positions]}} for a list of document dicts."""
    postings = {}

    for document in docs:
        doc_id = document["id"]
        text = "{} {}".format(
            document.get("T", "") or "",
            document.get("W", "") or "",
        )
        tokens = preprocess(text, stem=stem)

        for position, term in enumerate(tokens):
            term_postings = postings.setdefault(term, {})
            term_postings.setdefault(doc_id, []).append(position)

    return postings
