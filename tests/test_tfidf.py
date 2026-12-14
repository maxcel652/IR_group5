import math

import pytest

from ranking import tfidf_search


def small_index():
    return {
        "stem": False,
        "N": 2,
        "doc_len": {1: 2, 2: 2},
        "avg_len": 2.0,
        "postings": {
            "alpha": {1: [0], 2: [0]},
            "beta": {1: [1]},
            "gamma": {2: [1]},
        },
    }


def test_tfidf_cosine_scores_for_hand_calculated_documents():
    results = tfidf_search("alpha beta", small_index(), k=2)
    alpha_idf = math.log10(2.0)
    beta_idf = math.log10(3.0)
    expected_doc_2 = alpha_idf ** 2 / math.sqrt(
        (alpha_idf ** 2 + beta_idf ** 2)
        * (alpha_idf ** 2 + beta_idf ** 2)
    )

    assert results[0] == pytest.approx((1, 1.0))
    assert results[1] == pytest.approx((2, expected_doc_2))


def test_tfidf_uses_index_stemming_setting_and_query_preprocessing():
    index = small_index()
    index["stem"] = True
    index["postings"] = {
        "run": {1: [0]},
        "runner": {2: [0]},
    }
    index["doc_len"] = {1: 1, 2: 1}

    assert tfidf_search("running", index, k=2)[0][0] == 1


def test_tfidf_unknown_empty_and_k_handling():
    index = small_index()

    assert tfidf_search("", index) == []
    assert tfidf_search("notindictionary", index) == []
    assert tfidf_search("alpha beta", index, k=0) == []
    assert len(tfidf_search("alpha beta", index, k=1)) == 1


def test_tfidf_ties_use_ascending_document_id():
    index = {
        "stem": False,
        "N": 2,
        "doc_len": {2: 1, 1: 1},
        "avg_len": 1.0,
        "postings": {"shared": {2: [0], 1: [0]}},
    }

    assert [doc_id for doc_id, _ in tfidf_search("shared", index)] == [1, 2]
