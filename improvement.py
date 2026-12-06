"""improvement.py
Owner: Person 9. Milestone M6. Lectures 9 and 13.

What goes here: ONE improvement over the BM25 baseline. We go with Rocchio
pseudo-relevance feedback (the simplest of the three options in the brief).
Provides (docs/CONTRACT.md section 4): rocchio_search(query, index, k=10, ...)

Idea: run BM25, treat the top m documents as relevant, take the best terms from
them, add those terms to the query, search again.

Rules:
- Call bm25.bm25_search for the first pass (Person 7). Do not copy BM25 into this file.
- Return [(doc_id, score), ...], best first, like every other search function.
- Parameters to try and record: m (feedback documents), n_terms (terms added),
  alpha and beta (weights of original query and feedback terms).
- Evaluate with Person 8's experiments against the BM25 baseline. Report honestly
  if it did not help, and why you think so.
- Work with Person 10 so the interface can call rocchio_search.
"""


def rocchio_search(query, index, k=10, m=10, n_terms=10, alpha=1.0, beta=0.75):
    """Return the top k documents after pseudo-relevance feedback."""
    raise NotImplementedError
