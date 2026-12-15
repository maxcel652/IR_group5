import math

import pytest

from bm25 import B, K1, bm25_search


def small_index():
    return {
        "stem": False,
        "N": 2,
        "doc_len": {1: 2, 2: 1},
        "avg_len": 1.5,
        "postings": {
            "alpha": {1: [0, 1], 2: [0]},
            "beta": {1: [1]},
        },
    }


def test_bm25_score_matches_hand_calculation():
    result = bm25_search("alpha", small_index(), k=2)
    idf = math.log1p((2 - 2 + 0.5) / (2 + 0.5))
    length_norm = 1.0 - B + B * 2 / 1.5
    expected_doc_1 = idf * (2 * (K1 + 1) / (2 + K1 * length_norm))
    length_norm_doc_2 = 1.0 - B + B * 1 / 1.5
    expected_doc_2 = idf * (K1 + 1) / (1 + K1 * length_norm_doc_2)

    assert result[0] == pytest.approx((1, expected_doc_1))
    assert result[1] == pytest.approx((2, expected_doc_2))


def test_bm25_parameters_and_positive_common_term_idf():
    assert K1 == 1.2
    assert B == 0.75
    index = {
        "stem": False,
        "N": 2,
        "doc_len": {1: 1, 2: 1},
        "avg_len": 1.0,
        "postings": {"common": {1: [0], 2: [0]}},
    }

    scores = bm25_search("common", index, k=2)

    assert len(scores) == 2
    assert scores[0][1] > 0.0
    assert scores[0][1] == pytest.approx(scores[1][1])


def test_bm25_unknown_empty_and_k_handling():
    index = small_index()

    assert bm25_search("", index) == []
    assert bm25_search("unknownterm", index) == []
    assert bm25_search("alpha", index, k=0) == []
    assert len(bm25_search("alpha", index, k=1)) == 1


def test_bm25_ties_use_ascending_document_id():
    index = {
        "stem": False,
        "N": 2,
        "doc_len": {2: 1, 1: 1},
        "avg_len": 1.0,
        "postings": {"shared": {2: [0], 1: [0]}},
    }

    assert [doc_id for doc_id, _ in bm25_search("shared", index)] == [1, 2]


def test_bm25_supports_fractional_rocchio_query_weights():
    index = small_index()
    baseline = bm25_search("alpha", index, k=2)
    weighted = bm25_search(
        "alpha",
        index,
        k=2,
        query_term_weights={"alpha": 0.5},
    )

    assert [doc_id for doc_id, _ in weighted] == [doc_id for doc_id, _ in baseline]
    for (doc_id, weighted_score), (_, baseline_score) in zip(weighted, baseline):
        assert weighted_score == pytest.approx(baseline_score * 0.5)


def test_bm25_rejects_negative_query_term_weights():
    with pytest.raises(ValueError):
        bm25_search(
            "alpha",
            small_index(),
            query_term_weights={"alpha": -0.5},
        )
