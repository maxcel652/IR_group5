from app import create_app
from cranfield import parse_cranfield
from index_io import build_index, save_index
from tests.sample_data import SAMPLE_DOCS, SAMPLE_QRELS, SAMPLE_QUERIES


def create_test_app(tmp_path, save_indexes=True):
    data_dir = tmp_path / "data"
    index_dir = tmp_path / "saved_index"
    data_dir.mkdir()
    (data_dir / "cran.all.1400").write_text(SAMPLE_DOCS, encoding="utf-8")
    (data_dir / "cran.qry").write_text(SAMPLE_QUERIES, encoding="utf-8")
    (data_dir / "cranqrel").write_text(SAMPLE_QRELS, encoding="utf-8")

    docs = parse_cranfield(SAMPLE_DOCS)
    stemmed_path = index_dir / "index.pkl"
    unstemmed_path = index_dir / "index_no_stem.pkl"
    if save_indexes:
        save_index(build_index(docs, stem=True), stemmed_path)
        save_index(build_index(docs, stem=False), unstemmed_path)

    flask_app = create_app(
        {
            "TESTING": True,
            "DATA_DIR": str(data_dir),
            "STEMMED_INDEX_PATH": str(stemmed_path),
            "UNSTEMMED_INDEX_PATH": str(unstemmed_path),
        }
    )
    return flask_app.test_client()


def test_ranked_modes_and_stemming_options_use_real_search_modules(tmp_path):
    client = create_test_app(tmp_path)

    for model in ("bm25", "tfidf"):
        response = client.get(
            "/",
            query_string={
                "q": "flat plate",
                "mode": "ranked",
                "model": model,
                "stem": "1",
            },
        )
        page = response.get_data(as_text=True)
        assert response.status_code == 200
        assert "Document <strong>2</strong>" in page
        assert "Document <strong>3</strong>" in page
        assert "Inspect full record" in page
        assert "Score" in page

    unstemmed = client.get(
        "/",
        query_string={
            "q": "flat plate",
            "mode": "ranked",
            "model": "bm25",
            "stem": "0",
        },
    )
    assert unstemmed.status_code == 200
    assert "stemming off" in unstemmed.get_data(as_text=True)


def test_boolean_and_exact_phrase_modes(tmp_path):
    client = create_test_app(tmp_path)

    boolean_response = client.get(
        "/", query_string={"q": "flat AND plate", "mode": "boolean", "stem": "1"}
    )
    phrase_response = client.get(
        "/", query_string={"q": "flat plate", "mode": "phrase", "stem": "1"}
    )

    assert boolean_response.status_code == 200
    assert "Document <strong>2</strong>" in boolean_response.get_data(as_text=True)
    assert phrase_response.status_code == 200
    assert "Document <strong>3</strong>" in phrase_response.get_data(as_text=True)


def test_no_results_and_query_errors_are_clear(tmp_path):
    client = create_test_app(tmp_path)

    no_results = client.get(
        "/", query_string={"q": "notincollection", "mode": "ranked"}
    )
    bad_boolean = client.get(
        "/", query_string={"q": "(flat AND plate", "mode": "boolean"}
    )

    assert "No matching documents found" in no_results.get_data(as_text=True)
    assert "unmatched opening parenthesis" in bad_boolean.get_data(as_text=True)


def test_missing_saved_indexes_are_built_once_and_persisted(tmp_path):
    client = create_test_app(tmp_path, save_indexes=False)

    first_response = client.get(
        "/", query_string={"q": "flat plate", "mode": "ranked"}
    )
    index_path = tmp_path / "saved_index" / "index.pkl"
    initial_modified_time = index_path.stat().st_mtime_ns
    second_response = client.get(
        "/", query_string={"q": "flat plate", "mode": "ranked"}
    )

    assert first_response.status_code == 200
    assert "Document <strong>2</strong>" in first_response.get_data(as_text=True)
    assert second_response.status_code == 200
    assert index_path.stat().st_mtime_ns == initial_modified_time


def test_missing_data_is_shown_as_search_error(tmp_path):
    client = create_test_app(tmp_path)
    client.application.config["DATA_DIR"] = str(tmp_path / "missing_data")

    response = client.get(
        "/", query_string={"q": "flat plate", "mode": "ranked"}
    )

    assert response.status_code == 200
    assert "Search could not be completed" in response.get_data(as_text=True)
    assert "Missing Cranfield data file" in response.get_data(as_text=True)


def test_search_can_be_used_without_flask_request_context(tmp_path):
    client = create_test_app(tmp_path)
    response = client.get("/", query_string={"q": "flat plate", "model": "bm25"})

    assert response.status_code == 200
