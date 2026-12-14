import pytest

from cranfield import load_all
from textproc import preprocess


def test_lowercase_and_alphanumeric_tokenisation():
    assert preprocess(
        "The Boundary-Layer: TEST 123!",
        stem=False,
        remove_stopwords=False,
    ) == ["the", "boundary", "layer", "test", "123"]


def test_stopword_removal():
    assert preprocess(
        "the boundary layer is flowing",
        stem=False,
        remove_stopwords=True,
    ) == ["boundary", "layer", "flowing"]


def test_stopword_switch_can_disable_removal():
    tokens = preprocess(
        "the boundary layer is flowing",
        stem=False,
        remove_stopwords=False,
    )
    assert tokens == ["the", "boundary", "layer", "is", "flowing"]


def test_porter_stemming():
    assert preprocess(
        "boundary layers are flowing",
        stem=True,
        remove_stopwords=True,
    ) == ["boundari", "layer", "flow"]


def test_stemming_switch():
    assert preprocess("boundaries", stem=True, remove_stopwords=False) == ["boundari"]
    assert preprocess("boundaries", stem=False, remove_stopwords=False) == ["boundaries"]


def test_none_text_returns_empty_list():
    assert preprocess(None) == []
