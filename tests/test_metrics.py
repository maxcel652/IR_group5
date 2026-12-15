import math

import pytest

from metrics import (
    average_precision,
    mean_average_precision,
    ndcg_at_k,
    precision_at_k,
)


def test_precision_at_k_and_invalid_cutoff():
    assert precision_at_k([1, 2, 3], {1, 3}, k=3) == pytest.approx(2 / 3)
    assert precision_at_k([1, 2, 3], {1}, k=10) == pytest.approx(0.1)
    assert precision_at_k([1, 2], {1}, k=0) == 0.0


def test_average_precision_and_empty_relevance():
    assert average_precision([2, 1, 3], {2}) == 1.0
    assert average_precision([1, 2, 3], {1, 3}) == pytest.approx(5 / 6)
    assert average_precision([1, 2], set()) == 0.0


def test_map_includes_queries_with_no_relevant_documents():
    rankings = {1: [1, 2], 2: [3, 4], 3: []}
    qrels = {1: {1}, 2: set(), 3: {5}}

    assert mean_average_precision(rankings, qrels) == pytest.approx(1 / 3)


def test_map_reproduces_three_query_starter_example():
    rankings = {
        1: [2, 1, 3],
        2: [3, 2, 1],
        3: [3, 2, 1],
    }
    qrels = {1: {2}, 2: {1}, 3: {2, 3}}

    assert mean_average_precision(rankings, qrels) == pytest.approx(0.7777778)


def test_binary_ndcg_and_zero_ideal_gain():
    assert ndcg_at_k([1, 2, 3], {1, 2}, k=3) == pytest.approx(1.0)
    assert ndcg_at_k([1, 2], set(), k=2) == 0.0
    assert ndcg_at_k([1, 2], {1}, k=0) == 0.0


def test_graded_ndcg_maps_qrel_codes_to_requested_gains():
    grades = {1: 1, 2: 2, 3: 4}
    ideal_dcg = 4 + 3 / math.log2(3) + 1 / math.log2(4)
    actual_dcg = 1 + 3 / math.log2(3) + 4 / math.log2(4)

    assert ndcg_at_k(
        [3, 2, 1],
        set(grades),
        k=3,
        relevance_grades=grades,
    ) == pytest.approx(actual_dcg / ideal_dcg)
