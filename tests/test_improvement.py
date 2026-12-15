import pytest

import improvement
from bm25 import bm25_search
from improvement import expand_query, rocchio_search
from ranking import tfidf_term_weight


def small_index():
    return {
        "stem": False,
        "N": 3,
        "doc_len": {1: 3, 2: 3, 3: 2},
        "avg_len": 8 / 3,
        "postings": {
            "seed": {1: [0], 2: [0]},
            "alpha": {1: [1], 3: [0]},
            "beta": {1: [2], 2: [1]},
            "gamma": {2: [2], 3: [1]},
        },
    }


def stemmed_index():
    return {
        "stem": True,
        "N": 2,
        "doc_len": {1: 2, 2: 2},
        "avg_len": 2.0,
        "postings": {
            "seed": {1: [0], 2: [0]},
            "experiment": {1: [1]},
            "experi": {2: [1]},
        },
    }


def test_query_expansion_uses_feedback_centroid_and_weight():
    expanded, terms, weights = expand_query(
        "seed",
        small_index(),
        feedback_doc_ids=[1],
        n_terms=2,
        w=0.5,
    )

    assert expanded == "seed alpha beta"
    assert terms == ["alpha", "beta"]
    assert weights["seed"] == 1.0
    expected_expansion_weight = 0.5 * tfidf_term_weight(1, 2, 3)
    assert weights["alpha"] == pytest.approx(expected_expansion_weight)
    assert weights["beta"] == pytest.approx(expected_expansion_weight)


def test_expansion_excludes_original_terms_and_has_no_duplicates():
    expanded, terms, _ = expand_query(
        "seed alpha",
        small_index(),
        feedback_doc_ids=[1, 1],
        n_terms=10,
    )

    assert terms == ["beta"]
    assert expanded == "seed alpha beta"
    assert len(expanded.split()) == len(set(expanded.split()))


def test_expansion_handles_no_feedback_documents():
    expanded, terms, weights = expand_query(
        "seed",
        small_index(),
        feedback_doc_ids=[],
    )

    assert expanded == "seed"
    assert terms == []
    assert weights == {"seed": 1.0}


def test_rocchio_runs_bm25_first_and_reranks_with_expansion():
    index = small_index()

    results, terms = rocchio_search(
        "seed",
        index,
        k=3,
        m=1,
        n_terms=2,
        return_expansion=True,
    )

    assert terms == ["alpha", "beta"]
    assert results
    assert results[0][0] == 1
    assert all(
        results[position][1] >= results[position + 1][1]
        for position in range(len(results) - 1)
    )


def test_stemmed_rocchio_passes_normalized_terms_and_weights_to_bm25(monkeypatch):
    index = stemmed_index()
    normalized_calls = []
    normalized_search = improvement._bm25_search_normalized

    def capture_normalized_search(query_terms, index, k=10, query_term_weights=None):
        normalized_calls.append((list(query_terms), dict(query_term_weights)))
        return normalized_search(
            query_terms,
            index,
            k=k,
            query_term_weights=query_term_weights,
        )

    monkeypatch.setattr(
        improvement,
        "_bm25_search_normalized",
        capture_normalized_search,
    )

    _, expansion_terms, weights = expand_query(
        "seed",
        index,
        feedback_doc_ids=[1],
        n_terms=1,
        alpha=1.0,
        w=0.5,
    )
    results, used_terms = rocchio_search(
        "seed",
        index,
        k=2,
        m=1,
        n_terms=1,
        alpha=1.0,
        w=0.5,
        return_expansion=True,
    )

    assert expansion_terms == used_terms == ["experiment"]
    assert all(term in index["postings"] for term in used_terms)
    assert weights["seed"] == 1.0
    expected_expansion_weight = 0.5 * tfidf_term_weight(1, 1, 2)
    assert weights["experiment"] == pytest.approx(expected_expansion_weight)
    assert normalized_calls[-1][0] == ["seed", "experiment"]
    assert normalized_calls[-1][1] == weights
    assert results[0][0] == 1
    assert bm25_search("seed experiment", index, k=2)[0][0] == 2

    assert improvement.preprocess("experimental", stem=True) == ["experiment"]
    rocchio_search("experimental", index, k=2, m=1, n_terms=1)
    assert normalized_calls[-1][0] == ["experiment", "seed"]
    assert normalized_calls[-1][1]["experiment"] == 1.0
    assert improvement.GAMMA == 0.0


def test_ordinary_bm25_and_non_stemmed_rocchio_still_work():
    assert bm25_search("experiment", stemmed_index())
    assert bm25_search("alpha", small_index())
    results, terms = rocchio_search(
        "seed",
        small_index(),
        k=3,
        m=1,
        n_terms=2,
        return_expansion=True,
    )
    assert results
    assert terms == ["alpha", "beta"]


def test_rocchio_unknown_query_returns_empty_without_expansion():
    results, terms = rocchio_search(
        "unknownterm",
        small_index(),
        return_expansion=True,
    )

    assert results == []
    assert terms == []


def test_rocchio_rejects_invalid_feedback_parameters():
    with pytest.raises(ValueError):
        rocchio_search("seed", small_index(), m=0)
    with pytest.raises(ValueError):
        expand_query("seed", small_index(), [1], w=-0.1)
