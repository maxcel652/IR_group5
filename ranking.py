"""tfidf.py
Owner: Person 6. Milestone M4. Lectures 6 and 7.

What goes here: tf-idf ranking with cosine similarity. Your own code.
Provides (docs/CONTRACT.md section 4): tfidf_search(query, index, k=10)

Returns [(doc_id, score), ...], best first, top k only.

Decisions you write in your worklog and the report:
- Weighting scheme, for example (1 + log10(tf)) * log10(N / df).
- How you compute document vector lengths for the cosine (do it once, not per query).
- How the query vector is weighted.

Rules:
- No rank_bm25 or scikit-learn in this file.
- Query words not in the index are ignored. An empty query returns [].
- Use index["N"], index["postings"], index["doc_len"].
- Process the query with preprocess(query, stem=index["stem"]).
"""


def tfidf_search(query, index, k=10):
    """Return the top k documents as [(doc_id, score)], best first."""
    raise NotImplementedError
