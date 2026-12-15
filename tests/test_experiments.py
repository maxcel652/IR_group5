from experiments import load_graded_qrels, select_relevant_qrels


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
