from cranfield import docs_by_id, load_all


def test_real_collection_counts():
    docs, queries, qrels = load_all("data")

    assert len(docs) == 1400
    assert len(queries) == 225
    assert len(docs) - sum(
        bool(document.get("T", "").strip() or document.get("W", "").strip())
        for document in docs
    ) == 2


def test_empty_document_ids_are_preserved():
    docs, _, _ = load_all("data")
    docs_by_document_id = docs_by_id(docs)

    assert docs_by_document_id[471]["T"] == ""
    assert docs_by_document_id[471]["W"] == ""
    assert docs_by_document_id[995]["T"] == ""
    assert docs_by_document_id[995]["W"] == ""


def test_document_fields_are_parsed():
    docs, _, _ = load_all("data")
    first = docs_by_id(docs)[1]

    assert first["id"] == 1
    assert "aerodynamics" in first["T"].lower()
    assert first["A"]
    assert first["B"]
    assert "experimental" in first["W"].lower()


def test_query_ids_are_mapped_by_file_position():
    _, queries, _ = load_all("data")

    assert len(queries) == 225
    assert queries[0]["id"] == 1
    assert queries[0]["qid"] == 1
    assert queries[-1]["id"] == 365
    assert queries[-1]["qid"] == 225
    assert len({query["id"] for query in queries}) == 225
    assert len({query["qid"] for query in queries}) == 225


def test_qrels_use_qid_and_positive_codes():
    _, _, qrels = load_all("data")

    assert len(qrels) == 222
    assert sum(len(document_ids) for document_ids in qrels.values()) == 1249
    assert 31 not in qrels
    assert 119 not in qrels
    assert 215 not in qrels

    with open("data/cranqrel", encoding="utf-8") as qrel_file:
        raw_rows = [line.strip() for line in qrel_file if line.strip()]
    assert len(raw_rows) == 1837
