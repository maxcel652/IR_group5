from cranfield import parse_cranfield
from index import build_postings
from tests.sample_data import SAMPLE_DOCS


def build_sample_postings(stem=False):
    docs = parse_cranfield(SAMPLE_DOCS)
    return build_postings(docs, stem=stem)


def test_postings_contain_known_terms():
    postings = build_sample_postings()

    assert "plate" in postings
    assert set(postings["plate"]) == {2, 3}
    assert "wing" in postings
    assert set(postings["wing"]) == {1}


def test_term_frequency_comes_from_position_count():
    postings = build_sample_postings()

    assert len(postings["plate"][2]) == 1
    assert len(postings["plate"][3]) == 1
    assert len(postings["wing"][1]) == 2


def test_document_frequency_is_posting_list_length():
    postings = build_sample_postings()

    assert len(postings["plate"]) == 2
    assert len(postings["wing"]) == 1
    assert len(postings["flow"]) == 2


def test_position_retrieval():
    postings = build_sample_postings()

    assert postings["plate"][2]
    assert all(
        isinstance(position, int)
        for positions in postings["plate"].values()
        for position in positions
    )
    assert postings["plate"][2] == [5]
    assert postings["plate"][3] == [7]


def test_missing_term_has_no_postings():
    postings = build_sample_postings()

    assert "thermodynamic" not in postings


def test_stemming_configuration_changes_terms():
    unstemmed = build_sample_postings(stem=False)
    stemmed = build_sample_postings(stem=True)

    assert "experimental" in unstemmed
    assert "experiment" in stemmed
