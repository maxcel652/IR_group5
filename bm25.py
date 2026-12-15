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

import math
from collections import Counter
from collections.abc import Mapping

from textproc import preprocess


K1 = 1.2
B = 0.75


def bm25_search(query, index, k=10, query_term_weights=None):
    """Return the top k documents as [(doc_id, score)], best first."""
    if not query or k <= 0 or index["N"] <= 0:
        return []

    query_terms = preprocess(query, stem=index["stem"])
    return _bm25_search_normalized(
        query_terms,
        index,
        k=k,
        query_term_weights=query_term_weights,
    )


def _bm25_search_normalized(query_terms, index, k=10, query_term_weights=None):
    """Rank already-normalized terms without preprocessing them again."""
    if not query_terms or k <= 0 or index["N"] <= 0:
        return []

    query_counts = Counter(
        term for term in query_terms if term in index["postings"]
    )
    if not query_counts:
        return []

    term_weights = {} if query_term_weights is None else query_term_weights
    if not isinstance(term_weights, Mapping):
        raise TypeError("query_term_weights must map normalized terms to weights")

    document_count = index["N"]
    average_length = index["avg_len"]
    if average_length <= 0:
        return []

    scores = {}
    for term, query_frequency in query_counts.items():
        query_weight = float(term_weights.get(term, 1.0))
        if not math.isfinite(query_weight) or query_weight < 0:
            raise ValueError("query term weights must be finite and non-negative")
        if query_weight == 0:
            continue
        term_postings = index["postings"][term]
        document_frequency = len(term_postings)

        # Robertson-Sparck Jones idf is written with log1p so it remains
        # positive even for terms present in every document. We therefore
        # preserve every term's contribution rather than clipping negatives.
        inverse_document_frequency = math.log1p(
            (document_count - document_frequency + 0.5)
            / (document_frequency + 0.5)
        )

        for doc_id, positions in term_postings.items():
            term_frequency = len(positions)
            document_length = index["doc_len"][doc_id]
            length_normalisation = (
                1.0 - B + B * document_length / average_length
            )
            term_score = inverse_document_frequency * (
                term_frequency * (K1 + 1.0)
                / (term_frequency + K1 * length_normalisation)
            )
            scores[doc_id] = (
                scores.get(doc_id, 0.0)
                + query_frequency * query_weight * term_score
            )

    ranked = sorted(scores.items(), key=lambda result: (-result[1], result[0]))
    return ranked[:k]
