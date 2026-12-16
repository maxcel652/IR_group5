import csv

from experiments import (
    load_graded_qrels,
    run_experiments,
    select_relevant_qrels,
)
from tests.sample_data import SAMPLE_DOCS, SAMPLE_QUERIES, SAMPLE_QRELS



def test_qrels_loader_keeps_all_grades_and_excludes_negative(tmp_path):
    qrels_path = tmp_path / "cranqrel"
    qrels_path.write_text(
        "1 10 4\n1 11 3\n1 12 -1\n2 20 1\n",
        encoding="utf-8",
    )

    grades = load_graded_qrels(qrels_path, query_ids=[1, 2, 3])

    assert grades == {1: {10: 4, 11: 3}, 2: {20: 1}, 3: {}}


def test_qrels_threshold_must_be_a_relevance_grade(tmp_path):
    try:
        select_relevant_qrels({1: {10: 4}}, relevance_threshold=5)
    except ValueError as error:
        assert "between 1 and 4" in str(error)
    else:
        raise AssertionError("Invalid relevance threshold was accepted")


def test_real_qrels_cover_all_queries_and_threshold_counts():
    qrels_path = "data\\cranqrel"
    query_ids = range(1, 226)
    grades_1_to_4 = load_graded_qrels(
        qrels_path,
        query_ids,
    )
    relevant_1_to_4 = select_relevant_qrels(grades_1_to_4, 4)
    relevant_1_to_3 = select_relevant_qrels(grades_1_to_4, 3)

    assert len(grades_1_to_4) == 225
    assert sum(map(len, grades_1_to_4.values())) == 1612
    assert sum(len(relevant) for relevant in relevant_1_to_4.values()) == 1612
    assert sum(bool(relevant) for relevant in relevant_1_to_3.values()) == 222
    assert sum(len(relevant) for relevant in relevant_1_to_3.values()) == 1249


def test_run_experiments_creates_complete_csv_results(tmp_path):
    data_dir = tmp_path / "data"
    results_dir = tmp_path / "results"
    data_dir.mkdir()

    (data_dir / "cran.all.1400").write_text(
        SAMPLE_DOCS, encoding="utf-8"
    )
    (data_dir / "cran.qry").write_text(
        SAMPLE_QUERIES, encoding="utf-8"
    )
    (data_dir / "cranqrel").write_text(
        SAMPLE_QRELS, encoding="utf-8"
    )

    aggregate_rows, per_query_rows = run_experiments(
        data_dir=data_dir,
        results_dir=results_dir,
    )

    assert len(aggregate_rows) == 4
    assert len(per_query_rows) == 3

    assert {
        (row["model"], row["stemming"])
        for row in aggregate_rows
    } == {
        ("TF-IDF", "no"),
        ("TF-IDF", "yes"),
        ("BM25", "no"),
        ("BM25", "yes"),
    }

    for row in aggregate_rows:
        assert row["queries_evaluated"] == 3
        assert 0 <= row["p_at_10"] <= 1
        assert 0 <= row["map"] <= 1
        assert 0 <= row["ndcg_at_10"] <= 1

    results_file = results_dir / "results.csv"
    per_query_file = results_dir / "per_query_ap.csv"

    assert results_file.is_file()
    assert per_query_file.is_file()

    with results_file.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 4
    assert "map" in rows[0]
    assert "p_at_10" in rows[0]
    assert "ndcg_at_10" in rows[0]

    with per_query_file.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 3
    assert [int(row["qid"]) for row in rows] == [1, 2, 3]
    assert all(row["tfidf_no_stem_ap"] for row in rows)
