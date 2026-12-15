"""Run reproducible Cranfield retrieval experiments and write their metrics."""
import argparse
import csv
from pathlib import Path

from bm25 import bm25_search
from cranfield import load_all
from index_io import build_index
from metrics import (
    average_precision,
    mean_average_precision,
    ndcg_at_k,
    precision_at_k,
)
from ranking import tfidf_search


CONFIGURATIONS = (
    ("TF-IDF", False, tfidf_search, "tfidf_no_stem_ap"),
    ("TF-IDF", True, tfidf_search, "tfidf_stem_ap"),
    ("BM25", False, bm25_search, "bm25_no_stem_ap"),
    ("BM25", True, bm25_search, "bm25_stem_ap"),
)
QRELS_FILE = "cranqrel"


def load_graded_qrels(path, query_ids):
    """Load all positive Cranfield grades, excluding the non-relevant -1 code."""
    qrels = {query_id: {} for query_id in query_ids}
    with Path(path).open(encoding="utf-8") as qrel_file:
        for line_number, line in enumerate(qrel_file, start=1):
            if not line.strip():
                continue
            fields = line.split()
            if len(fields) != 3:
                raise ValueError(
                    "Invalid qrels row {}: expected three columns".format(line_number)
                )
            query_id, document_id, grade = map(int, fields)
            if 1 <= grade <= 4:
                qrels.setdefault(query_id, {})[document_id] = grade
    return qrels


def select_relevant_qrels(graded_qrels, relevance_threshold=4):
    """Apply the configurable binary relevance cutoff to graded judgments."""
    if relevance_threshold not in range(1, 5):
        raise ValueError("relevance_threshold must be between 1 and 4")
    return {
        query_id: {
            document_id
            for document_id, grade in grades.items()
            if grade <= relevance_threshold
        }
        for query_id, grades in graded_qrels.items()
    }


def run_experiments(data_dir="data", results_dir="results", relevance_threshold=4):
    """Evaluate the four ranking configurations and write CSV result files."""
    docs, queries, _ = load_all(data_dir)
    if relevance_threshold not in range(1, 5):
        raise ValueError("relevance_threshold must be between 1 and 4")

    query_ids = [query["qid"] for query in queries]
    graded_qrels = load_graded_qrels(
        Path(data_dir) / QRELS_FILE,
        query_ids,
    )
    relevant_qrels = select_relevant_qrels(graded_qrels, relevance_threshold)

    indexes = {
        stem: build_index(docs, stem=stem)
        for stem in (False, True)
    }
    per_query_rows = []
    for query in queries:
        per_query_ap = {
            "qid": query["qid"],
            "query_id": query["id"],
        }
        per_query_rows.append(per_query_ap)

    aggregate_rows = []
    for model_name, stem, search_function, ap_column in CONFIGURATIONS:
        index = indexes[stem]
        all_rankings = {}
        p_at_10_values = []
        ndcg_values = []
        for query, ap_row in zip(queries, per_query_rows):
            query_id = query["qid"]
            ranking = search_function(query.get("W", ""), index, k=len(docs))
            ranked_ids = [document_id for document_id, _ in ranking]
            all_rankings[query_id] = ranked_ids
            relevant = relevant_qrels[query_id]
            ap_row[ap_column] = average_precision(ranked_ids, relevant)
            p_at_10_values.append(precision_at_k(ranked_ids, relevant, k=10))
            ndcg_values.append(
                ndcg_at_k(
                    ranked_ids,
                    set(graded_qrels[query_id]),
                    k=10,
                    relevance_grades=graded_qrels[query_id],
                )
            )

        aggregate_rows.append(
            {
                "model": model_name,
                "stemming": "yes" if stem else "no",
                "relevance_threshold": relevance_threshold,
                "ndcg_gain_mapping": "5 - qrel grade (4,3,2,1)",
                "queries_evaluated": len(queries),
                "p_at_10": sum(p_at_10_values) / len(queries) if queries else 0.0,
                "map": mean_average_precision(all_rankings, relevant_qrels),
                "ndcg_at_10": sum(ndcg_values) / len(queries) if queries else 0.0,
            }
        )

    output_dir = Path(results_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(
        output_dir / "per_query_ap.csv",
        ["qid", "query_id"] + [configuration[3] for configuration in CONFIGURATIONS],
        per_query_rows,
    )
    _write_csv(
        output_dir / "results.csv",
        [
            "model",
            "stemming",
            "relevance_threshold",
            "ndcg_gain_mapping",
            "queries_evaluated",
            "p_at_10",
            "map",
            "ndcg_at_10",
        ],
        aggregate_rows,
    )
    return aggregate_rows, per_query_rows


def _write_csv(path, fieldnames, rows):
    """Write rows to a UTF-8 CSV file with a deterministic column order."""
    with path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    """Run experiments from the command line."""
    parser = argparse.ArgumentParser(description="Evaluate Cranfield retrieval models.")
    parser.add_argument("--data-dir", default="data", help="Cranfield data directory")
    parser.add_argument(
        "--results-dir",
        default="results",
        help="Directory for aggregate and per-query CSV output",
    )
    parser.add_argument(
        "--relevance-threshold",
        type=int,
        choices=range(1, 5),
        default=4,
        help="Treat qrel grades 1 through this value as relevant (default: 4)",
    )
    args = parser.parse_args(argv)
    aggregate_rows, _ = run_experiments(
        data_dir=args.data_dir,
        results_dir=args.results_dir,
        relevance_threshold=args.relevance_threshold,
    )

    print(
        "Relevance rule: grades 1-{} relevant; grade -1 excluded; "
        "nDCG gains map grades 1-4 to 4,3,2,1.".format(args.relevance_threshold)
    )
    print(
        "The brief's parser uses codes 1-3; the collection guide's starter uses "
        "codes 1-4. Override with --relevance-threshold 3 to compare the brief rule."
    )
    print("Queries evaluated: {}".format(
        aggregate_rows[0]["queries_evaluated"] if aggregate_rows else 0
    ))
    print("{:<8} {:<9} {:>8} {:>8} {:>10}".format(
        "Model", "Stemming", "P@10", "MAP", "nDCG@10"
    ))
    for row in aggregate_rows:
        print("{:<8} {:<9} {:>8.3f} {:>8.3f} {:>10.3f}".format(
            row["model"],
            row["stemming"],
            row["p_at_10"],
            row["map"],
            row["ndcg_at_10"],
        ))
    print(
        "Wrote {} and {}".format(
            Path(args.results_dir) / "results.csv",
            Path(args.results_dir) / "per_query_ap.csv",
        )
    )


if __name__ == "__main__":
    main()
