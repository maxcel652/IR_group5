"""phrase_search.py
Owner: Person 5. Milestone M3. Lectures 2 and 3.

What goes here: matching exact phrases using word positions.
Provides (docs/CONTRACT.md section 4): find_phrase(phrase, index) -> set of doc ids

A phrase such as "flat plate" matches a document when "flat" is at position p and
"plate" is at position p + 1 in that same document.

Rules:
- Process the phrase with textproc.preprocess(phrase, stem=index["stem"]).
- Use index["postings"][term][doc_id], the position lists from Person 2's index.
- Stop words are removed before positions are assigned, so the positions are of the
  processed tokens. Write in your worklog what this means for phrases containing
  stop words (it is a limitation worth mentioning in the report).
- A phrase containing a word that is not in the index matches nothing.
- Person 4 calls your function from boolean_search. Keep the signature exactly.
"""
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
