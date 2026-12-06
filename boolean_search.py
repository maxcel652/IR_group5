"""boolean_search.py
Owner: Person 4. Milestone M3. Lectures 2 and 3.

What goes here: Boolean queries over the inverted index.
Provides (docs/CONTRACT.md section 4): boolean_search(query, index) -> sorted list of doc ids

Supports AND, OR, NOT and "quoted phrases", for example:
    wing AND slipstream
    plate NOT wing
    boundary OR viscous
    "flat plate" AND flow

Decisions you write in your worklog: operator precedence (NOT, then AND, then OR is
the usual one), whether brackets are supported, what a bare list of words means
(AND is the sensible default).

Rules:
- Every term goes through textproc.preprocess(term, stem=index["stem"]).
- For quoted phrases, call phrase_search.find_phrase(phrase, index) (Person 5).
- NOT needs the set of all document ids: use index["doc_len"].keys().
- Return a sorted list of doc ids. No scoring here.

Test on the 3-document sample: "wing AND slipstream" -> [1]; '"flat plate"' -> [2, 3].
"""


def boolean_search(query, index):
    """Return a sorted list of doc ids matching the Boolean query."""
    raise NotImplementedError
