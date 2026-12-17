"""phrase_search.py
Owner: Person 5 (Ndangsa Daniel). Milestone M3. Lectures 2 and 3.

Matches exact phrase queries against positional postings in ``index["postings"]``.

Algorithm:
1. Normalize the input phrase using ``textproc.preprocess(phrase, stem=index["stem"])``
   so phrase tokens match the exact form stored in the index.
2. Intersect candidate documents starting from the rarest query term (lowest
   document frequency) to prune non-matching documents early.
3. Verify within each candidate document that terms appear at consecutive
   zero-based positions ``p, p + 1, ..., p + m - 1``.

Known limitation:
Positions are assigned after stopword removal, so phrases containing stopwords
match documents where the remaining non-stopword tokens are adjacent in the
processed index.
"""

from textproc import preprocess


def _candidate_documents(terms, postings):
    """Return doc IDs containing all terms, intersecting rarest-first."""
    if any(term not in postings for term in terms):
        return set()

    ordered_terms = sorted(set(terms), key=lambda term: len(postings[term]))
    candidates = set(postings[ordered_terms[0]])
    for term in ordered_terms[1:]:
        candidates.intersection_update(postings[term])
        if not candidates:
            break
    return candidates


def _has_consecutive_positions(doc_id, terms, postings):
    """Return True if terms occur at p, p + 1, ..., p + m - 1 in doc_id."""
    starts = set(postings[terms[0]][doc_id])
    if not starts:
        return False

    for offset, term in enumerate(terms[1:], start=1):
        next_positions = set(postings[term][doc_id])
        starts = {pos for pos in starts if pos + offset in next_positions}
        if not starts:
            return False
    return True


def find_phrase(phrase, index):
    """Return the set of doc ids where the words of phrase appear consecutively."""
    terms = preprocess(phrase, stem=index["stem"])
    if not terms:
        return set()

    postings = index["postings"]
    if len(terms) == 1:
        term_postings = postings.get(terms[0])
        if not term_postings:
            return set()
        return {doc_id for doc_id, positions in term_postings.items() if positions}

    candidate_docs = _candidate_documents(terms, postings)
    return {
        doc_id
        for doc_id in candidate_docs
        if _has_consecutive_positions(doc_id, terms, postings)
    }
