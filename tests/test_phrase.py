from cranfield import parse_cranfield
from index_io import build_index
from phrase_search import find_phrase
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

    assert find_phrase("", index) == set()
    assert find_phrase("the and of", index) == set()
