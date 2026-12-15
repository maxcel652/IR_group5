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
import math
from collections import Counter

from textproc import preprocess


def tfidf_term_weight(term_frequency, document_frequency, document_count):
    """Return the sublinear-TF, smoothed-IDF weight used by tfidf_search."""
    tf_weight = 1.0 + math.log10(term_frequency)
    inverse_document_frequency = math.log10(
        1.0 + document_count / document_frequency
    )
    return tf_weight * inverse_document_frequency


def tfidf_search(query, index, k=10):
    """Return the top k documents as [(doc_id, score)], best first."""
    if not query or k <= 0 or index["N"] <= 0:
        return []

    terms = preprocess(query, stem=index["stem"])
    query_counts = Counter(term for term in terms if term in index["postings"])
    if not query_counts:
        return []

    postings = index["postings"]
    document_count = index["N"]

    # Use sublinear tf and smoothed idf:
    # tf_weight = 1 + log10(tf), idf = log10(1 + N/df).
    # This keeps idf positive, including for terms found in every document.
    idf = {
        term: math.log10(1.0 + document_count / len(postings[term]))
        for term in query_counts
    }

    query_weights = {
        term: (1.0 + math.log10(term_count)) * idf[term]
        for term, term_count in query_counts.items()
    }
    query_norm = math.sqrt(sum(weight * weight for weight in query_weights.values()))
    if query_norm == 0.0:
        return []

    document_norm_squares = {}
    for term, document_postings in postings.items():
        for doc_id, positions in document_postings.items():
            tf_weight = tfidf_term_weight(
                len(positions), len(document_postings), document_count
            )
            document_norm_squares[doc_id] = (
                document_norm_squares.get(doc_id, 0.0)
                + tf_weight ** 2
            )

    dot_products = {}
    for term, query_weight in query_weights.items():
        for doc_id, positions in postings[term].items():
            document_weight = tfidf_term_weight(
                len(positions), len(postings[term]), document_count
            )
            dot_products[doc_id] = (
                dot_products.get(doc_id, 0.0) + document_weight * query_weight
            )

    scores = []
    for doc_id, dot_product in dot_products.items():
        document_norm = math.sqrt(document_norm_squares[doc_id])
        if document_norm:
            scores.append(
                (doc_id, dot_product / (document_norm * query_norm))
            )
    scores.sort(key=lambda result: (-result[1], result[0]))
    return scores[:k]
