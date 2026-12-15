
from textproc import preprocess


def find_phrase(phrase, index):
    """Return the set of doc ids where the words of phrase appear consecutively."""
    terms = preprocess(phrase, stem=index["stem"])
    if not terms:
        return set()

    postings = index["postings"]
    if any(term not in postings for term in terms):
        return set()

    candidate_docs = set(postings[terms[0]])
    for term in terms[1:]:
        candidate_docs.intersection_update(postings[term])

    matches = set()
    for doc_id in candidate_docs:
        starts = set(postings[terms[0]][doc_id])
        for offset, term in enumerate(terms[1:], start=1):
            term_positions = set(postings[term][doc_id])
            starts = {
                position
                for position in starts
                if position + offset in term_positions
            }
            if not starts:
                break
        if starts:
            matches.add(doc_id)
    return matches
