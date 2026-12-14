"""index.py
Owner: Person 2. Milestone M2. Lectures 2 and 5.

What goes here: building the inverted index with word positions.
Provides (docs/CONTRACT.md section 3): build_postings(docs, stem=True)

Returns: {term: {doc_id: [positions]}}
- Index title + " " + abstract (fields "T" and "W") of each document.
- Run the text through textproc.preprocess.
- Positions are 0-based positions in the token list that preprocess returns
  (after stop words are removed), in increasing order.
- Documents with no "T" or no "W" must not crash the function.

Person 3 (index_io.py) takes your postings and adds N, document lengths and
saving. Agree early with Person 3 and Person 5 (phrase search uses your positions).

Test: on tests/sample_data.py, check by hand that frequencies and positions are right.
"""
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
