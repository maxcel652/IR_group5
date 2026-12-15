# UBaSearch

UBaSearch is a small, explainable search engine for the Cranfield 1400
aeronautics collection. It was built for the Information Retrieval course in
final-year Computer Engineering at the University of Bamenda.

The project reads and preprocesses Cranfield data, builds positional inverted
indexes, supports Boolean and phrase retrieval, ranks documents with manually
implemented TF-IDF and BM25, evaluates retrieval over all 225 queries, and
offers Rocchio pseudo-relevance feedback and a Flask web interface.

## Requirements

- Python 3.9 or newer
- Packages listed in `requirements.txt`: NLTK, NumPy, Flask, rank_bm25 and pytest

`rank_bm25` is used by `starter.py` as a reference baseline only. The final
BM25 implementation in `bm25.py` is implemented in this project. NumPy is
available for coursework experiments but is not required by the core search
functions.

## Installation

From the project root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS/Linux, activate the environment with:

```sh
source .venv/bin/activate
```

Check the setup with:

```powershell
python --version
python starter.py
```

The starter program is a three-document walkthrough and should end with
`MAP = 0.778`. It verifies the provided example, not the full collection.

## Dataset placement

Place the collection files together in `data/`:

```text
data/
  cran.all.1400
  cran.qry
  cranqrel
  english_stopwords.txt
```

The collection has 1,400 document records, including empty records 471 and
995; 225 queries; and 1,837 relevance-judgment rows. Preserve all document IDs.
The query number printed in `.I` is not the qrels query number: queries must be
numbered by their file order as `qid` 1 through 225.

## Build and save indexes

Build both index configurations from the project root:

```powershell
python main.py build
```

This writes:

- `saved_index/index.pkl` — Porter stemming enabled.
- `saved_index/index_no_stem.pkl` — stemming disabled.

The indexes include term positions, so they can be used by phrase retrieval.
The saved files are ignored by Git and can be rebuilt from the dataset. The web
application also builds and saves both indexes once if either is missing.

Optional data and output directories can be supplied:

```powershell
python main.py build --data-dir data --index-dir saved_index
```

## Search from the command line

Examples:

```powershell
python main.py search "boundary layer flow" --model bm25
python main.py search "boundary layer flow" --model tfidf --no-stem
python main.py search "boundary AND layer" --model boolean
python main.py search "boundary layer" --model phrase
python main.py search "boundary layer" --model rocchio
```

`--top-k` controls the number of results (default 10); `--no-stem` selects the
matching unstemmed index. Ranked results include scores; Boolean and phrase
matches do not have ranking scores.

## Run retrieval experiments

Run the four baseline configurations across all 225 queries:

```powershell
python experiments.py
```

The command evaluates TF-IDF and BM25 both with and without stemming, prints
P@10, MAP and nDCG@10, and writes:

- `results/results.csv` — one aggregate row per configuration.
- `results/per_query_ap.csv` — AP for each query and configuration.

Relevance has two cutoffs in the course materials. The default experiment rule
matches the collection walkthrough: grades 1–4 are relevant for P@10 and
MAP; `-1` is excluded. To compare with the brief walkthrough, which treats only
grades 1–3 as relevant, run:

```powershell
python experiments.py --relevance-threshold 3
```

The relevance cutoff affects P@10 and AP/MAP. nDCG uses all positive qrel grades
and maps Cranfield codes 1, 2, 3, 4 to gains 4, 3, 2, 1 respectively; `-1` has
gain zero. This preserves the direction of Cleverdon's relevance scale, where
grade 1 is most relevant.

Run the Rocchio comparison against stemmed BM25 with:

```powershell
python improvement.py
```

It evaluates all 225 queries and writes
`results/rocchio_results.csv` and `results/rocchio_per_query.csv`, including
expansion terms and per-query baseline/improved metrics. Defaults are the
top 10 BM25 documents, 10 expansion terms, original-query weight 1.0,
feedback weight 0.5 and gamma 0. Parameters can be changed with
`--feedback-docs`, `--expansion-terms`, `--alpha`, `--w` and
`--relevance-threshold`.

## Launch the web application

From the project root:

```powershell
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). Stop the local server with
Ctrl+C.

The application loads the saved indexes once and reuses them between requests.
If indexes are absent, it builds both variants and persists them. The Cranfield
files and stopword list must be present in `data/`.

### Search modes

- **Ranked:** choose BM25 or TF-IDF; results are sorted by descending score.
- **Boolean:** use `AND`, `OR`, `NOT`, parentheses and quoted phrases. Operator
  precedence is `NOT`, then `AND`, then `OR`; adjacent words imply `AND`.
- **Exact phrase:** enter a phrase such as `boundary layer`. Terms must occur
  consecutively in the processed index.
- **Porter stemming:** toggle stemming on or off. The interface loads the
  corresponding saved index so query and document processing agree.

Each result displays its title, document ID, score (for ranked modes), and a
short abstract snippet. Expand **Inspect full record** to see the full abstract,
authors and bibliographic information where available. Empty results and search
errors are shown in the page.

## Important implementation decisions

- `cranfield.py` parses `.I`, `.T`, `.A`, `.B` and `.W` fields. `qid` is the
  query's file-order position; qrels are joined using `qid`, not the printed
  query ID.
- `textproc.py` lowercases, tokenizes with `[a-z0-9]+`, removes words from the
  local `english_stopwords.txt`, and optionally applies NLTK's Porter stemmer.
  Documents and queries share this preprocessing pipeline.
- `index.py` indexes title plus abstract together. Postings store each term's
  document IDs and zero-based positions after stopword removal. Empty records
  471 and 995 remain in the index with length zero.
- `ranking.py` implements cosine TF-IDF with sublinear term frequency
  `1 + log10(tf)` and smoothed IDF `log10(1 + N/df)`.
- `bm25.py` implements BM25 with `k1=1.2`, `b=0.75`, and positive
  Robertson–Sparck Jones IDF `ln(1 + (N-df+0.5)/(df+0.5))`. Thus even common
  terms have non-negative contributions rather than being silently clipped.
- `phrase_search.py` uses positional postings. Since positions are assigned
  after stopword removal, a phrase containing stopwords is matched against the
  remaining processed words.
- `improvement.py` uses the top BM25 documents as pseudo-relevant, builds a
  centroid from the project's TF-IDF document vectors, adds the strongest
  terms not already in the query, applies weight 0.5, and uses gamma 0.
- `metrics.py` implements P@10, AP, MAP and nDCG. Queries with no relevant
  retrieved documents score zero and remain in the overall averages.

## Tests

Run all unit and integration tests:

```powershell
python -m pytest tests/
```

The tests cover parsing, preprocessing, IDs, positional postings, save/reload,
Boolean and phrase retrieval, TF-IDF, BM25, evaluation, Rocchio, CLI integration,
and Flask search modes.
