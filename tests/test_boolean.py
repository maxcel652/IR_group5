from cranfield import load_all, parse_cranfield
from index_io import build_index
from boolean_search import boolean_search
from tests.sample_data import SAMPLE_DOCS


def build_sample_index():
    return build_index(parse_cranfield(SAMPLE_DOCS), stem=True)


def test_explicit_and_or_not():
    index = build_sample_index()

    assert boolean_search("wing AND slipstream", index) == [1]
    assert boolean_search("flat OR wing", index) == [1, 2, 3]
    assert boolean_search("plate NOT wing", index) == [2, 3]


def test_not_complements_over_all_indexed_documents():
    index = build_sample_index()

    assert boolean_search("NOT wing", index) == [2, 3]
    assert boolean_search("NOT missingterm", index) == [1, 2, 3]


def test_operator_precedence_and_parentheses():
    index = build_sample_index()

    assert boolean_search("wing OR flat AND plate", index) == [1, 2, 3]
    assert boolean_search("(wing OR flat) AND plate", index) == [2, 3]
    assert boolean_search("NOT (wing OR flat)", index) == []
    assert boolean_search("wing OR (flat plate)", index) == [1, 2, 3]


def test_quoted_phrase_combines_with_boolean_operators():
    index = build_sample_index()

    assert boolean_search('"flat plate"', index) == [2, 3]
    assert boolean_search('"flat plate" AND viscous', index) == [2]
    assert boolean_search('"plate flat"', index) == []


def test_bare_words_imply_and_and_unknown_terms_are_safe():
    index = build_sample_index()

    assert boolean_search("flat plate", index) == [2, 3]
    assert boolean_search("flat unindexedterm", index) == []
    assert boolean_search("", index) == []
    assert boolean_search("wing AND", index) == []
    assert boolean_search("and wing", index) == []


def test_full_corpus_example_counts():
    docs, _, _ = load_all("data")
    index = build_index(docs, stem=True)
    result_counts = {
        "boundary": len(boolean_search("boundary", index)),
        "layer": len(boolean_search("layer", index)),
        "boundary AND layer": len(boolean_search("boundary AND layer", index)),
        "boundary OR layer": len(boolean_search("boundary OR layer", index)),
        '"boundary layer"': len(boolean_search('"boundary layer"', index)),
        '"heat transfer"': len(boolean_search('"heat transfer"', index)),
    }

    assert result_counts == {
        "boundary": 468,
        "layer": 413,
        "boundary AND layer": 369,
        "boundary OR layer": 512,
        '"boundary layer"': 365,
        '"heat transfer"': 181,
    }
    assert result_counts["boundary AND layer"] <= result_counts["boundary"]
    assert result_counts["boundary AND layer"] <= result_counts["layer"]
    assert result_counts["boundary OR layer"] >= result_counts["boundary"]
    assert result_counts["boundary OR layer"] >= result_counts["layer"]
