"""cranfield.py
Owner: Person 1 (Maxcel). Milestone M1.

What goes here: reading the three Cranfield files.
Provides (see docs/CONTRACT.md section 6): load_all(), docs_by_id().

Notes:
- parse_cranfield and parse_qrels come from the brief's starter code and work.
  Check them on the real files: you must get 1398 documents and 225 queries.
- The query "id" skips numbers in cran.qry. The answers file counts queries 1..225
  in file order. That is why load_all gives each query a separate "qid".
"""
import re
from collections import defaultdict
from pathlib import Path


def parse_cranfield(text):
    """Parse the text of cran.all.1400 or cran.qry into a list of record dicts."""
    records = []
    for block in re.split(r"^\.I ", text, flags=re.M)[1:]:
        lines = block.split("\n")
        record, field = {"id": int(lines[0])}, None
        for line in lines[1:]:
            if re.match(r"^\.[TABW]$", line.strip()):
                field = line.strip()[1]
                record[field] = ""
            elif field:
                record[field] += line.strip() + " "
        for f in "TABW":
            if f in record:
                record[f] = record[f].strip()
        records.append(record)
    return records


def parse_qrels(text, max_code=3):
    """Return {qid: set(doc_id)}, counting relevance codes 1..max_code as relevant."""
    qrels = defaultdict(set)
    for line in text.strip().split("\n"):
        qid, doc_id, code = map(int, line.split())
        if 1 <= code <= max_code:
            qrels[qid].add(doc_id)
    return qrels


def load_all(data_dir="data"):
    """Read the three files. Return (docs, queries, qrels). Each query gets a 'qid'."""
    data_path = Path(data_dir)
    data_files = {
        "documents": data_path / "cran.all.1400",
        "queries": data_path / "cran.qry",
        "qrels": data_path / "cranqrel",
    }
    missing = [str(path) for path in data_files.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing Cranfield data file(s): " + ", ".join(missing)
        )

    with data_files["documents"].open(encoding="utf-8", errors="ignore") as f:
        docs = parse_cranfield(f.read())
    with data_files["queries"].open(encoding="utf-8", errors="ignore") as f:
        queries = parse_cranfield(f.read())
    for position, q in enumerate(queries, start=1):
        q["qid"] = position
    with data_files["qrels"].open(encoding="utf-8") as f:
        qrels = parse_qrels(f.read())
    return docs, queries, qrels


def docs_by_id(docs):
    """Return {doc_id: document}. Used by the interface to fetch titles and abstracts."""
    return {d["id"]: d for d in docs}
