from main import build_indexes, run_search
from tests.sample_data import SAMPLE_DOCS, SAMPLE_QRELS, SAMPLE_QUERIES


def create_sample_data(data_dir):
    data_dir.mkdir()
    (data_dir / "cran.all.1400").write_text(SAMPLE_DOCS, encoding="utf-8")
    (data_dir / "cran.qry").write_text(SAMPLE_QUERIES, encoding="utf-8")
    (data_dir / "cranqrel").write_text(SAMPLE_QRELS, encoding="utf-8")


def test_build_indexes_saves_both_preprocessing_variants(tmp_path):
    data_dir = tmp_path / "data"
    index_dir = tmp_path / "indexes"
    create_sample_data(data_dir)

    stats = build_indexes(data_dir, index_dir)

    assert (index_dir / "index.pkl").is_file()
    assert (index_dir / "index_no_stem.pkl").is_file()
    assert stats[True]["vocabulary_size"] > 0
    assert stats[False]["vocabulary_size"] > 0


def test_cli_search_dispatches_ranked_boolean_and_phrase(tmp_path):
    data_dir = tmp_path / "data"
    index_dir = tmp_path / "indexes"
    create_sample_data(data_dir)
    build_indexes(data_dir, index_dir)

    ranked = run_search(
        "flat plate",
        model="bm25",
        data_dir=data_dir,
        index_dir=index_dir,
    )
    boolean = run_search(
        "flat AND plate",
        model="boolean",
        data_dir=data_dir,
        index_dir=index_dir,
    )
    phrase = run_search(
        "flat plate",
        model="phrase",
        data_dir=data_dir,
        index_dir=index_dir,
    )

    assert ranked[0]["id"] in {2, 3}
    assert [result["id"] for result in boolean] == [2, 3]
    assert [result["id"] for result in phrase] == [2, 3]


def test_cli_search_respects_stemming_index(tmp_path):
    data_dir = tmp_path / "data"
    index_dir = tmp_path / "indexes"
    create_sample_data(data_dir)
    build_indexes(data_dir, index_dir)

    stemmed = run_search(
        "boundaries layers",
        model="phrase",
        stem=True,
        data_dir=data_dir,
        index_dir=index_dir,
    )
    unstemmed = run_search(
        "boundaries layers",
        model="phrase",
        stem=False,
        data_dir=data_dir,
        index_dir=index_dir,
    )

    assert [result["id"] for result in stemmed] == [3]
    assert unstemmed == []
