# UBaSearch: A Mini Search Engine for the Cranfield Collection

Information Retrieval, Final-year Computer Engineering  
University of Bamenda  
Prepared 15 December 2026

## Abstract

UBaSearch is a small search engine built in Python for the Cranfield 1400
aeronautics collection. It reads the collection and its relevance judgments,
applies a shared text-processing pipeline to documents and queries, and builds
positional inverted indexes with and without Porter stemming. It supports
Boolean and phrase search, ranked search with TF-IDF and BM25, evaluation over
the 225 Cranfield queries, Rocchio pseudo-relevance feedback, and a Flask
interface.

The stemmed BM25 configuration achieved P@10 of 0.240444, MAP of 0.315385 and
nDCG@10 of 0.374584. Rocchio feedback raised these measures to 0.260444,
0.343705 and 0.391921. It improved AP for 140 queries, reduced it for 74 and
left 11 tied. These figures come from the project experiment outputs, not the
reference figures in the collection guide.

## 1. Introduction and objectives

The aim of this project was to build a working search engine that makes the
main ideas from the Information Retrieval course visible in code. The system
uses a standard test collection, so its search results can be evaluated
against supplied relevance judgments rather than judged by appearance alone.

The project objectives were to:

1. Read the Cranfield document, query and relevance-judgment files without
   losing their identifiers.
2. Apply the same lowercasing, tokenisation, stopword removal and optional
   stemming to documents and queries.
3. Build and save positional inverted indexes in both stemming configurations.
4. Support Boolean retrieval and exact phrase matching.
5. Implement TF-IDF cosine ranking and BM25 directly.
6. Measure retrieval quality on the Cranfield queries.
7. Test Rocchio pseudo-relevance feedback against the BM25 baseline.
8. Provide a Flask interface backed by the same search modules.

The implementation is divided into small modules so that parsing, processing,
indexing, retrieval, evaluation and the web interface can be explained and
tested separately. The command-line and Flask entry points reuse the same
search functions.

## 2. System architecture

The document path and query path meet at the shared preprocessing and index
representations. The web application loads the saved indexes and passes a
query to the selected retrieval module.

```mermaid
flowchart TD
    A[Cranfield files] --> B[cranfield.py parser]
    B --> C[textproc.py shared preprocessing]
    C --> D[index.py positional postings]
    D --> E[index_io.py statistics and persistence]
    E --> F[saved stemmed and unstemmed indexes]
    G[User query] --> H[Flask app or command line]
    H --> I{Search mode}
    I --> J[Boolean retrieval]
    I --> K[Phrase retrieval]
    I --> L[TF-IDF ranking]
    I --> M[BM25 ranking]
    M --> N[Rocchio feedback]
    F --> J
    F --> K
    F --> L
    F --> M
    J --> O[Document records and results]
    K --> O
    L --> O
    M --> O
    N --> O
    P[Cranfield qrels] --> Q[Evaluation metrics and CSV reports]
    L --> Q
    M --> Q
    N --> Q
```

`cranfield.py` parses the collection. `textproc.py` owns token processing.
`index.py` creates postings, while `index_io.py` adds index statistics and
save/load support. `boolean_search.py` and `phrase_search.py` use postings
directly. `ranking.py` and `bm25.py` rank documents. `metrics.py` and
`experiments.py` calculate and report evaluation scores. `improvement.py`
implements feedback and its comparison. `app.py` connects the search modules
to the browser.

## 3. Dataset

The project uses the Cranfield collection distributed for research and
teaching through the University of Glasgow test collections page. The files
are kept together in the repository's `data/` directory:

| File | Contents |
|---|---|
| `cran.all.1400` | 1,400 aerodynamics document records |
| `cran.qry` | 225 information needs |
| `cranqrel` | 1,837 query-document relevance judgments |
| `english_stopwords.txt` | 198 English stopwords used offline |

Two document records, 471 and 995, contain no indexable text. They remain in
the collection and in the index's document count, with document length zero.
This keeps every document identifier aligned with the judgments. The
collection guide notes that document 995 is relevant to one query despite
being empty, so a text-based system cannot retrieve it.

The printed `.I` query numbers skip values and do not match the query numbers
in the relevance file. `cranfield.py` assigns each query a `qid` from its
position in `cran.qry`, from 1 through 225. The judgments use these file-order
numbers. Joining by the printed query number would therefore produce incorrect
evaluation.

The raw relevance file contains 225 judgments with code `-1`, 128 with code 1,
387 with code 2, 734 with code 3 and 363 with code 4. In the scale described
with the collection, code 1 is the strongest relevance and code 4 is the
weakest positive relevance. Code `-1` is excluded from the positive grades.

## 4. Text processing

Documents and queries use `textproc.preprocess()`. It lowercases the text,
finds tokens with the regular expression `[a-z0-9]+`, removes words in the
local stopword file, and optionally applies NLTK's Porter stemmer. The
stemmer's repeated calls are cached. No NLTK corpus download is needed.

The same function and settings are used when building an index and processing
a query. This matters because a query token must have the same form as the
term stored in the index. The system retains numbers because the token pattern
includes digits.

Across all document titles and abstracts, the tokenizer finds 242,776 tokens
before stopword removal. After removing 98,943 stopword occurrences, 143,833
tokens remain. Stemming changes their forms but not their count. Titles and
abstracts are indexed together. This follows the collection guide, although
some abstracts repeat their titles.

For example, processing “The boundary layers are flowing” with stemming
produces the meaningful tokens `boundary`, `layer` and `flow`. Without
stemming, the plural and inflected forms are retained. The project saves both
index configurations so that experiments and searches can select either one.

## 5. Indexing approach and statistics

The index is positional rather than set-only. Its central structure is
`term -> document ID -> list of positions`. Positions are zero-based in the
processed token sequence, after stopword removal. The length of a term's
position list is its term frequency in that document. Document frequency is
the number of document IDs in the term's postings.

The full index also records the total document count, each document's
processed length, average document length, stemming configuration, and
postings. The two empty records count toward the document total but contribute
no tokens. Indexes are saved using Python pickle format and can be reloaded
without rebuilding. The saved files are ignored by Git and can be recreated
from the tracked collection.

| Configuration | Documents | Tokens after stopword removal | Vocabulary | Term-document postings | Saved index size |
|---|---:|---:|---:|---:|---:|
| No stemming | 1,400 | 143,833 | 7,348 | 92,608 | 963,664 bytes |
| Porter stemming | 1,400 | 143,833 | 4,706 | 86,562 | 884,490 bytes |

Both indexes have an average processed length of about 102.74 tokens per
record. Stemming reduces the vocabulary by combining related word forms. It
does not reduce the number of token positions, since each processed
non-stopword still occupies one position.

## 6. Boolean and phrase retrieval

Boolean search returns document IDs without ranking scores. The parser
supports `AND`, `OR`, `NOT`, parentheses, quoted phrases, and implicit `AND`
between adjacent terms. Operator precedence is `NOT`, then `AND`, then `OR`.
For example, `boundary AND layer` returns documents containing both terms.
`NOT` uses the full set of document IDs, including empty records, as its
universe. Unknown words safely produce no matching documents.

Phrase search uses the position lists. For a two-term phrase, the second term
must occur at position `p + 1` after the first term at position `p`, in the
same document. The same check is extended to phrases of any length. This
avoids treating a document that contains the words far apart as an exact
phrase match.

Positions are assigned after stopwords are removed. A phrase containing a
stopword is therefore interpreted in the processed sequence. For example,
the phrase words on either side of a removed stopword may become adjacent in
the index. This is a known limitation: phrase matching is exact after
preprocessing, not necessarily exact to the original unprocessed text.

## 7. Ranked retrieval

### TF-IDF with cosine similarity

The TF-IDF implementation uses sublinear term frequency and smoothed inverse
document frequency:

`tf_weight = 1 + log10(tf)`

`idf = log10(1 + N / df)`

The document and query term weights are the product of these values. The
system computes the dot product between a query vector and each matching
document vector, then divides by their Euclidean lengths to obtain cosine
similarity. Results are ordered by descending score, with document ID used
for deterministic ties.

### BM25

BM25 is implemented in `bm25.py`; `rank_bm25` is not used as the final
ranking implementation. The project uses `k1 = 1.2` and `b = 0.75`. The
document-frequency component is the positive Robertson-Sparck Jones form:

`idf = ln(1 + (N - df + 0.5) / (df + 0.5))`

The term-frequency contribution is:

`tf × (k1 + 1) / (tf + k1 × (1 - b + b × document_length / average_length))`

The IDF and term-frequency factors are multiplied and added to each matching
document's score. The positive IDF form preserves contributions from common
terms rather than clipping negative values. BM25 scores are not cosine
similarities and should not be compared numerically with TF-IDF scores.

## 8. Evaluation methodology and results

All four baseline configurations use the same 225 queries and relevance
judgments. Precision@10 is the number of relevant documents in the first ten
results divided by ten. Average Precision rewards relevant documents found
early in a ranking; MAP is the mean AP over all queries, including queries
with no relevant retrieved results. For nDCG@10, Cranfield codes 1, 2, 3 and
4 are converted to gains 4, 3, 2 and 1, then discounted by
`log2(rank + 1)` and normalized by the ideal ranking.

The chosen binary cutoff is codes 1 through 4 as relevant, with code `-1`
excluded. This matches the Cranfield package walkthrough. The project brief
also presents a cutoff of codes 1 through 3. Both are defensible, but they
produce different P@10 and MAP values. The experiment command accepts
`--relevance-threshold 3` for that alternative. The results below use
threshold 4 throughout. nDCG uses the positive graded judgments rather than
the binary cutoff.

| Configuration | P@10 | MAP | nDCG@10 |
|---|---:|---:|---:|
| TF-IDF, no stemming | 0.207556 | 0.258369 | 0.316215 |
| TF-IDF, Porter stemming | 0.223556 | 0.282893 | 0.345499 |
| BM25, no stemming | 0.232889 | 0.294296 | 0.362178 |
| BM25, Porter stemming | 0.240444 | 0.315385 | 0.374584 |
| BM25 with Rocchio feedback | 0.260444 | 0.343705 | 0.391921 |

The experiments write aggregate and per-query CSV files under `results/`.
The baseline results are in `results/results.csv`; the feedback comparison
and expansion terms are in `results/rocchio_results.csv` and
`results/rocchio_per_query.csv`. The aggregate rows were checked against the
per-query values.

The Cranfield package's reference baseline uses `rank_bm25`, no stopword
removal and no stemming. It reports P@10 0.2200, MAP 0.2689 and nDCG@10
0.3373. Our baseline uses the project stopword list and a manually written
BM25 implementation with the parameters above, so it is not the same
configuration. The figures are useful context, not a pass/fail target.

## 9. Rocchio pseudo-relevance feedback

The feedback method starts with a BM25 search and treats its top ten results
as pseudo-relevant for that query. It builds raw TF-IDF document vectors with
the same weighting helper as the TF-IDF ranker, averages the vectors into a
centroid, and selects up to ten high-weight terms not present in the original
processed query. These terms are added with feedback weight `w = 0.5`; the
original query has `alpha = 1.0`. The non-relevant centroid has weight
`gamma = 0.0`, so it is not subtracted. The expanded query is then ranked
using BM25.

The selected documents are determined separately for each query by BM25;
the relevance file is not used to select feedback documents or expansion
terms. The correction made for this final run passes the once-normalized
original query terms and already-normalized expansion terms directly to
BM25's scoring routine. This avoids applying Porter stemming a second time
to stems that came from the index. The ordinary BM25 search path still
preprocesses raw user queries as usual.

Rocchio improved MAP by 0.028320 over the stemmed BM25 baseline, from
0.315385 to 0.343705. P@10 increased by 0.020000 and nDCG@10 by 0.017338.
AP improved for 140 queries, decreased for 74 and tied for 11. The aggregate
improvement does not mean every query benefits. Pseudo-relevance feedback
can promote an initially high-ranked but weakly related document, and the
collection's judgments do not assess every document for every query.

## 10. Flask interface and running the project

The Flask application supports ranked BM25 and TF-IDF searches, Boolean
queries, phrase searches, and Rocchio search. Users can choose whether
stemming is enabled. Results show document title and ID, score for ranked
search, an abstract snippet, and an expandable full record. Empty results
and invalid queries display messages. The application loads saved indexes
once per configured path and reuses them; if the saved indexes are absent,
it builds and saves both configurations.

The data files are included in `data/`. The project requires Python 3.9 or
newer and the packages in `requirements.txt`. From the project root, create a
virtual environment, install requirements, and run tests:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest tests/
```

Build both indexes with `python main.py build`. Run all baseline experiments
with `python experiments.py`, and run the Rocchio comparison with
`python improvement.py`. Start the web interface with `python app.py`, then
open `http://127.0.0.1:5000`. These commands and additional query examples are
also in the project [README](../../README.md).

The full test suite contains 68 passing tests at the time this report was
prepared. Tests cover data parsing, text processing, IDs, index persistence,
Boolean and phrase retrieval, both ranking functions, evaluation, Rocchio,
the command-line tools and Flask search modes.

The README setup was also tried in a separate clean virtual environment using
Python 3.15.2. Installing `requirements.txt`, running the starter example,
the test suite, index build, baseline experiments, Rocchio experiment and a
Flask search smoke test all completed successfully.

## 11. Group member contributions

The repository worklogs divide the work by module and milestone. The
contribution file itself has not been filled in, and several worklogs contain
the assigned file list rather than a day-by-day account. The following list
therefore records the documented responsibility areas, not a measurement of
individual effort.

| Worklog member | Documented responsibility |
|---|---|
| Person 1, Mukem Maxcel | Cranfield reading, text processing and project documentation |
| Person 2, Maxcel | Positional postings in `index.py` |
| Person 3, name not provided in the worklog | Index persistence and statistics in `index_io.py` |
| Person 4, Beukam | Boolean search |
| Person 5, Ndangsa Daniel | Phrase search |
| Person 6, Abanda Glory | TF-IDF ranking |
| Person 7, Neh Praise | BM25 ranking |
| Person 8, Manuelle Kenne | Evaluation metrics and experiments |
| Person 9, Ngwa Juthel | Rocchio feedback |
| Person 10, Dobgima Daniel | Flask interface and template |

The module ownership notes are available in `docs/worklog/`. Person 3's
worklog uses “MYSTERY” in its name field; this report does not guess the
person's identity. The report's technical descriptions and results refer to
the repository implementation and generated outputs.

## 12. Limitations and conclusion

The Cranfield collection is small, old and focused on aerodynamics. Results
on it do not establish how the system would perform on a modern, broader
collection. The two empty records cannot be retrieved by their text. The
judgments are incomplete for many query-document pairs, which makes it hard
to label an unjudged retrieved document as genuinely irrelevant.

The stopword list and stemming choices affect both retrieval and phrase
semantics. The selected relevance cutoff also affects P@10 and MAP, so it
must be stated when comparing results. Rocchio is sensitive to the initial
top results and helped fewer queries than the total number evaluated. The
reported average improvement should be considered alongside its 74 AP
regressions.

Within those limits, UBaSearch demonstrates a complete retrieval workflow:
the same processed terms connect the corpus to the index and query; positions
enable exact processed-token phrases; two independent ranking methods can be
compared against Cranfield judgments; and a web interface exposes the
implemented functions. The current saved results and test suite make the
project reproducible from the included data and README instructions.

## References

1. University of Glasgow, Information Retrieval Group, Cranfield test
   collection. https://ir.dcs.gla.ac.uk/resources/test_collections/cran/
2. Porter, M. F. (1980). An algorithm for suffix stripping. Program, 14(3),
   130–137.
3. Robertson, S. and Zaragoza, H. (2009). The probabilistic relevance
   framework: BM25 and beyond. Foundations and Trends in Information
   Retrieval, 3(4), 333–389.
