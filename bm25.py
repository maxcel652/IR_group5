"""bm25.py
Owner: Person 7. Milestone M4. Lectures 6 and 7.

What goes here: BM25 ranking. Your own code.
Provides (docs/CONTRACT.md section 4): bm25_search(query, index, k=10)

Returns [(doc_id, score), ...], best first, top k only.

Rules:
- No rank_bm25 in this file. You may use it in tests/test_bm25.py to check your scores.
- Parameters are module constants K1 and B. Write in your worklog and the report
  which values you chose and why. Try a few and note the effect.
- Use index["N"], index["doc_len"], index["avg_len"], index["postings"].
- State which idf formula you use (and how you avoid negative idf values).
- Query words not in the index are ignored. An empty query returns [].
- Person 9 builds on your function (Rocchio), so keep the signature exactly.
"""

K1 = 1.5
B = 0.75


def bm25_search(query, index, k=10):
    """Return the top k documents as [(doc_id, score)], best first."""
    raise NotImplementedError
