"""Rocchio pseudo-relevance feedback on the stemmed BM25 baseline."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

from bm25 import _bm25_search_normalized, bm25_search
from cranfield import load_all
from experiments import load_graded_qrels, select_relevant_qrels
from index_io import build_index
from metrics import (
    average_precision,
    mean_average_precision,
    ndcg_at_k,
    precision_at_k,
)
from ranking import tfidf_term_weight
from textproc import preprocess


FEEDBACK_DOCS = 10
EXPANSION_TERMS = 10
EXPANSION_WEIGHT = 0.5
ALPHA = 1.0
GAMMA = 0.0


def expand_query(query, index, feedback_doc_ids, n_terms=10, alpha=1.0, w=0.5):
    """Return the unchanged query plus unique expansion terms and BM25 weights."""
    return _expand_query(
        query,
        index,
        feedback_doc_ids,
        n_terms=n_terms,
        alpha=alpha,
        w=w,
    )[:3]


def _expand_query(query, index, feedback_doc_ids, n_terms=10, alpha=1.0, w=0.5):
    """Build the expanded text and its once-normalized BM25 term sequence."""
    _validate_feedback_parameters(n_terms, alpha, w)
    original_query = query or ""
    original_query_terms = preprocess(original_query, stem=index["stem"])
    original_terms = set(original_query_terms)
    feedback_doc_ids = list(dict.fromkeys(feedback_doc_ids))

    term_totals = defaultdict(float)
    for doc_id in feedback_doc_ids:
        vector = _document_tfidf_vector(doc_id, index)
        for term, weight in vector.items():
            term_totals[term] += weight

    if feedback_doc_ids:
        centroid = {
            term: total / len(feedback_doc_ids)
            for term, total in term_totals.items()
        }
    else:
        centroid = {}

    candidates = [
        term for term in centroid
        if term not in original_terms
    ]
    candidates.sort(key=lambda term: (-centroid[term], term))
    expansion_terms = candidates[:n_terms]

    query_weights = {term: alpha for term in original_terms}
    query_weights.update({
        term: w * centroid[term]
        for term in expansion_terms
    })
    expanded_query = " ".join(
        part for part in (original_query.strip(), " ".join(expansion_terms)) if part
    )
    normalized_query_terms = original_query_terms + expansion_terms
    return expanded_query, expansion_terms, query_weights, normalized_query_terms


def rocchio_search(
    query,
    index,
    k=10,
    m=FEEDBACK_DOCS,
    n_terms=EXPANSION_TERMS,
    alpha=ALPHA,
    w=EXPANSION_WEIGHT,
    return_expansion=False,
):
    """Rerank with BM25 after Rocchio expansion from the top m documents."""
    _validate_feedback_parameters(n_terms, alpha, w)
    if m <= 0:
        raise ValueError("m must be a positive number of feedback documents")

    initial_results = bm25_search(query, index, k=m)
    feedback_doc_ids = [doc_id for doc_id, _ in initial_results]
    _, expansion_terms, query_weights, normalized_query_terms = _expand_query(
        query,
        index,
        feedback_doc_ids,
        n_terms=n_terms,
        alpha=alpha,
        w=w,
    )

    # Rocchio is q' = alpha*q + w*centroid(relevant) - gamma*centroid(nonrelevant).
    # The guide fixes gamma=0, so no non-relevant centroid is subtracted.
    results = _bm25_search_normalized(
        normalized_query_terms,
        index,
        k=k,
        query_term_weights=query_weights,
    )
    if return_expansion:
        return results, expansion_terms
    return results


def _document_tfidf_vector(doc_id, index):
    """Build the raw TF-IDF document vector used before cosine normalisation."""
    vector = {}
    for term, term_postings in index["postings"].items():
        positions = term_postings.get(doc_id)
        if positions:
            vector[term] = tfidf_term_weight(
                len(positions),
                len(term_postings),
                index["N"],
            )
    return vector


def _validate_feedback_parameters(n_terms, alpha, w):
    """Reject invalid Rocchio weights and expansion limits."""
    if n_terms < 0:
        raise ValueError("n_terms must be non-negative")
    if not math.isfinite(alpha) or alpha < 0:
        raise ValueError("alpha must be finite and non-negative")
    if not math.isfinite(w) or w < 0:
        raise ValueError("w must be finite and non-negative")


def run_rocchio_experiment(
    data_dir="data",
    results_dir="results",
    relevance_threshold=4,
    m=FEEDBACK_DOCS,
    n_terms=EXPANSION_TERMS,
    alpha=ALPHA,
    w=EXPANSION_WEIGHT,
):
    """Compare stemmed BM25 with Rocchio over all Cranfield queries."""
    docs, queries, _ = load_all(data_dir)
    index = build_index(docs, stem=True)
    graded_qrels = load_graded_qrels(
        Path(data_dir) / "cranqrel",
        [query["qid"] for query in queries],
    )
    relevant_qrels = select_relevant_qrels(graded_qrels, relevance_threshold)

    baseline_rankings = {}
    rocchio_rankings = {}
    per_query_rows = []
    baseline_p = []
    baseline_ndcg = []
    rocchio_p = []
    rocchio_ndcg = []

    for query in queries:
        query_id = query["qid"]
        query_text = query.get("W", "")
        baseline_results = bm25_search(query_text, index, k=len(docs))
        improved_results, expansion_terms = rocchio_search(
            query_text,
            index,
            k=len(docs),
            m=m,
            n_terms=n_terms,
            alpha=alpha,
            w=w,
            return_expansion=True,
        )
        baseline = [doc_id for doc_id, _ in baseline_results]
        improved = [doc_id for doc_id, _ in improved_results]
        relevant = relevant_qrels[query_id]
        grades = graded_qrels[query_id]

        baseline_rankings[query_id] = baseline
        rocchio_rankings[query_id] = improved
        baseline_ap = average_precision(baseline, relevant)
        improved_ap = average_precision(improved, relevant)
        baseline_p.append(precision_at_k(baseline, relevant, k=10))
        rocchio_p.append(precision_at_k(improved, relevant, k=10))
        baseline_ndcg.append(
            ndcg_at_k(baseline, set(grades), k=10, relevance_grades=grades)
        )
        rocchio_ndcg.append(
            ndcg_at_k(improved, set(grades), k=10, relevance_grades=grades)
        )
        per_query_rows.append(
            {
                "qid": query_id,
                "query_id": query["id"],
                "expansion_terms": " ".join(expansion_terms),
                "bm25_ap": baseline_ap,
                "rocchio_ap": improved_ap,
                "bm25_p_at_10": baseline_p[-1],
                "rocchio_p_at_10": rocchio_p[-1],
                "bm25_ndcg_at_10": baseline_ndcg[-1],
                "rocchio_ndcg_at_10": rocchio_ndcg[-1],
            }
        )

    improved_count = sum(
        row["rocchio_ap"] > row["bm25_ap"]
        for row in per_query_rows
    )
    worse_count = sum(
        row["rocchio_ap"] < row["bm25_ap"]
        for row in per_query_rows
    )
    tied_count = len(queries) - improved_count - worse_count
    aggregate_rows = [
        _aggregate_row(
            "BM25 baseline",
            baseline_rankings,
            relevant_qrels,
            baseline_p,
            baseline_ndcg,
            len(queries),
            relevance_threshold,
            m,
            n_terms,
            alpha,
            w,
            0,
            0,
            len(queries),
        ),
        _aggregate_row(
            "Rocchio",
            rocchio_rankings,
            relevant_qrels,
            rocchio_p,
            rocchio_ndcg,
            len(queries),
            relevance_threshold,
            m,
            n_terms,
            alpha,
            w,
            improved_count,
            worse_count,
            tied_count,
        ),
    ]

    output_dir = Path(results_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(
        output_dir / "rocchio_per_query.csv",
        [
            "qid",
            "query_id",
            "expansion_terms",
            "bm25_ap",
            "rocchio_ap",
            "bm25_p_at_10",
            "rocchio_p_at_10",
            "bm25_ndcg_at_10",
            "rocchio_ndcg_at_10",
        ],
        per_query_rows,
    )
    _write_csv(
        output_dir / "rocchio_results.csv",
        list(aggregate_rows[0]),
        aggregate_rows,
    )
    return aggregate_rows, per_query_rows


def _aggregate_row(
    model,
    rankings,
    relevant_qrels,
    precision_values,
    ndcg_values,
    query_count,
    relevance_threshold,
    m,
    n_terms,
    alpha,
    w,
    improved_count,
    worse_count,
    tied_count,
):
    """Build an aggregate evaluation row for the baseline or feedback model."""
    return {
        "model": model,
        "queries_evaluated": query_count,
        "relevance_threshold": relevance_threshold,
        "p_at_10": sum(precision_values) / query_count if query_count else 0.0,
        "map": mean_average_precision(rankings, relevant_qrels),
        "ndcg_at_10": sum(ndcg_values) / query_count if query_count else 0.0,
        "feedback_docs": m,
        "expansion_terms": n_terms,
        "alpha": alpha,
        "w": w,
        "gamma": GAMMA,
        "queries_improved_by_ap": improved_count,
        "queries_worse_by_ap": worse_count,
        "queries_tied_by_ap": tied_count,
    }


def _write_csv(path, fieldnames, rows):
    """Write deterministic UTF-8 CSV output."""
    with path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    """Run the full 225-query Rocchio comparison from the command line."""
    parser = argparse.ArgumentParser(description="Evaluate BM25 with Rocchio feedback.")
    parser.add_argument("--data-dir", default="data")
    parser.add_argument("--results-dir", default="results")
    parser.add_argument("--relevance-threshold", type=int, choices=range(1, 5), default=4)
    parser.add_argument("--feedback-docs", type=int, default=FEEDBACK_DOCS)
    parser.add_argument("--expansion-terms", type=int, default=EXPANSION_TERMS)
    parser.add_argument("--alpha", type=float, default=ALPHA)
    parser.add_argument("--w", type=float, default=EXPANSION_WEIGHT)
    args = parser.parse_args(argv)
    aggregate_rows, per_query_rows = run_rocchio_experiment(
        data_dir=args.data_dir,
        results_dir=args.results_dir,
        relevance_threshold=args.relevance_threshold,
        m=args.feedback_docs,
        n_terms=args.expansion_terms,
        alpha=args.alpha,
        w=args.w,
    )

    print(
        "Parameters: feedback_docs={}, expansion_terms={}, alpha={}, w={}, gamma={}".format(
            args.feedback_docs,
            args.expansion_terms,
            args.alpha,
            args.w,
            GAMMA,
        )
    )
    print("Queries evaluated: {}".format(len(per_query_rows)))
    print("{:<16} {:>8} {:>8} {:>10}".format("Model", "P@10", "MAP", "nDCG@10"))
    for row in aggregate_rows:
        print("{:<16} {:>8.3f} {:>8.3f} {:>10.3f}".format(
            row["model"],
            row["p_at_10"],
            row["map"],
            row["ndcg_at_10"],
        ))
    rocchio_row = aggregate_rows[1]
    print(
        "Queries improved/worse/tied by AP: {}/{}/{}".format(
            rocchio_row["queries_improved_by_ap"],
            rocchio_row["queries_worse_by_ap"],
            rocchio_row["queries_tied_by_ap"],
        )
    )
    for row in per_query_rows[:3]:
        print("qid {} expansion terms: {}".format(row["qid"], row["expansion_terms"]))
    print(
        "Wrote {} and {}".format(
            Path(args.results_dir) / "rocchio_results.csv",
            Path(args.results_dir) / "rocchio_per_query.csv",
        )
    )


if __name__ == "__main__":
    main()
