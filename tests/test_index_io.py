from cranfield import load_all, parse_cranfield
from index_io import build_index, index_stats, load_index, save_index
from tests.sample_data import SAMPLE_DOCS


def test_build_sample_index_fields():
    docs = parse_cranfield(SAMPLE_DOCS)
    index = build_index(docs, stem=False)

    assert index["stem"] is False
    assert index["N"] == 3
    assert set(index["doc_len"]) == {1, 2, 3}
    assert index["doc_len"][1] > 0
    assert index["doc_len"][2] > 0
    assert index["doc_len"][3] > 0
    assert index["avg_len"] == sum(index["doc_len"].values()) / 3


def test_empty_real_documents_have_zero_length():
    docs, _, _ = load_all("data")
    index = build_index(docs, stem=True)

    assert index["N"] == 1400
    assert index["doc_len"][471] == 0
    assert index["doc_len"][995] == 0
    assert index["avg_len"] == sum(index["doc_len"].values()) / index["N"]


def test_save_and_reload_index(tmp_path):
    docs = parse_cranfield(SAMPLE_DOCS)
    original = build_index(docs, stem=False)
    path = tmp_path / "index.pkl"

    save_index(original, path)
    reloaded = load_index(path)

    assert reloaded == original
    assert reloaded["postings"] == original["postings"]
    assert reloaded["doc_len"] == original["doc_len"]


def test_index_stats(tmp_path):
    docs = parse_cranfield(SAMPLE_DOCS)
    index = build_index(docs, stem=False)
    path = tmp_path / "index.pkl"
    save_index(index, path)

    stats = index_stats(index)

    assert stats["vocabulary_size"] > 0
    assert stats["total_postings"] > 0
    assert stats["size_bytes"] > 0
    assert stats["total_tokens"] == sum(index["doc_len"].values())
