"""metrics.py
Owner: Person 8. Milestone M5. Lecture 8.

What goes here: the evaluation measures.
Provides (docs/CONTRACT.md section 5):
    precision_at_k, average_precision, ndcg_at_k, mean_average_precision

ranking  = list of doc ids, best first
relevant = set of relevant doc ids

average_precision is already here from the starter code. Check your other functions
against it and by hand on tiny examples. On the 3-document sample the MAP must be 0.778.
For nDCG@10, state your gain function (binary relevance is acceptable) and the discount
(log2(rank + 1)) in your worklog and the report.
"""
import math


def precision_at_k(ranking, relevant, k=10):
    """Fraction of the top k results that are relevant."""
    if k <= 0:
        return 0.0
    relevant_hits = sum(document_id in relevant for document_id in ranking[:k])
    return relevant_hits / k


def average_precision(ranking, relevant):
    """Average precision for one query."""
    hits, total = 0, 0.0
    for k, d in enumerate(ranking, start=1):
        if d in relevant:
            hits += 1
            total += hits / k
    return total / len(relevant) if relevant else 0.0


def ndcg_at_k(ranking, relevant, k=10, relevance_grades=None):
    """Return nDCG@k using binary gains or Cranfield grades mapped to 4,3,2,1."""
    if k <= 0:
        return 0.0

    if relevance_grades is None:
        gains = {document_id: 1.0 for document_id in relevant}
    else:
        gains = {
            document_id: float(5 - grade)
            for document_id, grade in relevance_grades.items()
            if document_id in relevant and 1 <= grade <= 4
        }

    def discounted_gain(document_ids):
        return sum(
            gains.get(document_id, 0.0) / math.log2(rank + 1)
            for rank, document_id in enumerate(document_ids[:k], start=1)
        )

    actual_dcg = discounted_gain(ranking)
    ideal_ranking = sorted(gains, key=lambda document_id: (-gains[document_id], document_id))
    ideal_dcg = discounted_gain(ideal_ranking)
    return actual_dcg / ideal_dcg if ideal_dcg else 0.0


def mean_average_precision(all_rankings, qrels):
    """MAP over all queries. all_rankings is {qid: ranking}."""
    query_ids = set(all_rankings) | set(qrels)
    if not query_ids:
        return 0.0
    return sum(
        average_precision(
            all_rankings.get(query_id, []),
            qrels.get(query_id, set()),
        )
        for query_id in sorted(query_ids)
    ) / len(query_ids)
