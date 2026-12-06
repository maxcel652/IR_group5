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


def precision_at_k(ranking, relevant, k=10):
    """Fraction of the top k results that are relevant."""
    raise NotImplementedError


def average_precision(ranking, relevant):
    """Average precision for one query."""
    hits, total = 0, 0.0
    for k, d in enumerate(ranking, start=1):
        if d in relevant:
            hits += 1
            total += hits / k
    return total / len(relevant) if relevant else 0.0


def ndcg_at_k(ranking, relevant, k=10):
    """Normalised discounted cumulative gain at k."""
    raise NotImplementedError


def mean_average_precision(all_rankings, qrels):
    """MAP over all queries. all_rankings is {qid: ranking}."""
    raise NotImplementedError
