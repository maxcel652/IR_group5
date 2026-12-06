# UBaSearch

Mini search engine on the Cranfield collection.
Information Retrieval (Final Year, Computer Engineering), NAHPI, University of Bamenda, 2026/2027.
Due: Friday 18 December 2026.

This README is the front page. Read the other files in this order:

1. `INSTRUCTIONS.md`: what you do, step by step, from setup to pull request
2. `docs/RULES.md`: the rules we all work under
3. `docs/CONTRACT.md`: the exact data formats and function signatures
4. Your own worklog in `docs/worklog/`

## Setup and commands

    pip install -r requirements.txt
    python starter.py                         # must end with: MAP = 0.778

    python main.py build                      # build and save the index
    python main.py search "boundary layer flat plate"
    python experiments.py                     # all 225 queries, results table
    python app.py                             # web page, http://127.0.0.1:5000
    python -m pytest tests/                   # run all tests

Put `cran.all.1400`, `cran.qry` and `cranqrel` (from the LMS) in `data/` first.

## Who owns which file

One file, one owner. You write in your files only.

| Person | Milestone | Files | Branch |
|--------|-----------|-------|--------|
| 1 (leader) | M1 Text processing | `cranfield.py`, `textproc.py`, plus `main.py`, `docs/`, this README | `m1-textproc` |
| 2 | M2 Indexing | `index.py` | `m2-postings` |
| 3 | M2 Indexing | `index_io.py` | `m2-storage` |
| 4 | M3 Boolean and phrase | `boolean_search.py` | `m3-boolean` |
| 5 | M3 Boolean and phrase | `phrase_search.py` | `m3-phrase` |
| 6 | M4 Ranking | `tfidf.py` | `m4-tfidf` |
| 7 | M4 Ranking | `bm25.py` | `m4-bm25` |
| 8 | M5 Evaluation | `metrics.py`, `experiments.py` | `m5-evaluation` |
| 9 | M6 Improvement | `improvement.py` | `m6-rocchio` |
| 10 | M6 Improvement | `app.py`, `templates/index.html` | `m6-interface` |

Each person also owns `tests/test_<their file>.py` and `docs/worklog/personNN_*.md`.

## How the pieces connect

    data files -> M1 preprocess -> M2 index -> M3 boolean/phrase search
                                          \-> M4 tf-idf, BM25 -> M6 Rocchio
                                                      \-> M5 evaluation (225 queries)
    interface (app.py) calls M3, M4 and M6 and shows the top 10

## Results

To be filled in after M5: table of P@10, MAP and nDCG@10 for each configuration.
