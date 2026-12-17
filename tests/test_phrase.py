from cranfield import load_all, parse_cranfield
from index_io import build_index
from phrase_search import find_phrase
from textproc import preprocess
from tests.sample_data import SAMPLE_DOCS


def build_sample_index(stem=True):
    return build_index(parse_cranfield(SAMPLE_DOCS), stem=stem)


def test_sample_phrase_matches_exact_consecutive_words():
    index = build_sample_index()

    assert find_phrase("flat plate", index) == {2, 3}


def test_phrase_order_and_adjacency_must_match():
    index = build_sample_index()

    assert find_phrase("plate flat", index) == set()
    assert find_phrase("flat simple plate", index) == set()


def test_phrase_with_unknown_term_has_no_matches():
    index = build_sample_index()

    assert find_phrase("flat thermodynamic", index) == set()


def test_phrase_uses_index_stemming_setting():
    stemmed_index = build_sample_index(stem=True)
    unstemmed_index = build_sample_index(stem=False)

    assert find_phrase("boundary layers", stemmed_index) == {3}
    assert find_phrase("boundary layers", unstemmed_index) == set()


def test_empty_or_stopword_only_phrase_has_no_matches():
    index = build_sample_index()

    for query in ("", "   ", None, "the and of", "!!!"):
        assert find_phrase(query, index) == set()


def test_single_word_phrase_returns_matching_documents():
    index = build_sample_index()

    assert find_phrase("slipstream", index) == {1}
    assert find_phrase("boundary", index) == {3}


def test_multi_word_phrase_matches_three_or_more_terms():
    index = build_sample_index()

    assert find_phrase("simple shear flow", index) == {2, 3}
    assert find_phrase("steady incompressible flow", index) == {3}


def test_phrase_with_stopwords_matches_processed_adjacency():
    index = build_sample_index()

    assert find_phrase("flow past a flat plate", index) == {2, 3}


def test_repeated_terms_require_distinct_consecutive_positions():
    synthetic_index = {
        "stem": False,
        "N": 3,
        "doc_len": {1: 1, 2: 2, 3: 3},
        "avg_len": 2.0,
        "postings": {
            "flow": {1: [0], 2: [0, 1], 3: [1]},
            "wing": {3: [0, 2]},
        },
    }

    assert find_phrase("flow flow", synthetic_index) == {2}
    assert find_phrase("wing flow wing", synthetic_index) == {3}


def test_full_cranfield_corpus_matches_brute_force_subsequence():
    docs, _, _ = load_all("data")
    index = build_index(docs, stem=True)

    boundary_layer_matches = find_phrase("boundary layer", index)
    heat_transfer_matches = find_phrase("heat transfer", index)

    assert len(boundary_layer_matches) == 365
    assert len(heat_transfer_matches) == 181

    target = preprocess("heat transfer", stem=True)
    expected = set()
    for doc in docs:
        text = "{} {}".format(doc.get("T", "") or "", doc.get("W", "") or "")
        tokens = preprocess(text, stem=True)
        for i in range(len(tokens) - len(target) + 1):
            if tokens[i : i + len(target)] == target:
                expected.add(doc["id"])
                break

    assert heat_transfer_matches == expected
