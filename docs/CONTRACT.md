# Contract

The agreed shapes of data and functions. Every file is written against this.
Only me edits this file. If something here blocks you, message me.

## 1. Data

    document = {"id": int, "T": str, "A": str, "B": str, "W": str}
        T = title, W = abstract. Some fields may be missing, use .get().
    query    = {"id": int, "qid": int, "W": str}
        "id" is the number printed in cran.qry (skips values).
        "qid" is the position in the file, 1 to 225. Relevance judgments use qid.
        ALWAYS use qid when you look up answers.
    qrels    = {qid: set(doc_id)}
        Relevance codes 1, 2 and 3 count as relevant (code 4 and -1 do not).

All document ids and query ids are `int`.

## 2. Text processing (Person 1, `textproc.py`)

    preprocess(text: str, stem: bool = True) -> list[str]

Lower-case, tokenise, remove stop words, Porter-stem if `stem` is True.
One function for documents and queries. Nobody else tokenises text.

## 3. The index

One dictionary, built once, passed to every search function:

    index = {
        "stem":     bool,                        # was stemming used?
        "N":        int,                         # number of documents
        "doc_len":  {doc_id: int},               # number of processed tokens in each document
        "avg_len":  float,                       # average of doc_len
        "postings": {term: {doc_id: [positions]}},
    }

- Text indexed for each document: title + " " + abstract (`T` and `W`).
- `positions` are 0-based positions in the list returned by `preprocess`
  (after stop-word removal), in increasing order.
- term frequency of `term` in `doc_id` = `len(postings[term][doc_id])`
- document frequency of `term` = `len(postings[term])`
- Every search function must process the query with
  `preprocess(query, stem=index["stem"])`. Never pass your own stem value.

### Who builds what
- Person 2, `index.py`: `build_postings(docs, stem=True) -> postings`
- Person 3, `index_io.py`: `build_index(docs, stem=True) -> index`
  (calls `build_postings`, then fills `stem`, `N`, `doc_len`, `avg_len`),
  `save_index(index, path)`, `load_index(path) -> index`, `index_stats(index) -> dict`

`load_index` must give back an index equal to the one that was saved
(careful: JSON turns integer keys into strings, so convert them back).

## 4. Search functions

All take an already-built index and a query string.

    boolean_search(query, index) -> list[int]
        Person 4. Sorted list of matching doc ids. Supports AND, OR, NOT and "quoted phrases".
    find_phrase(phrase, index) -> set[int]
        Person 5. Doc ids where the words of `phrase` appear next to each other, in order.
        Person 4 calls this for every quoted phrase in a Boolean query.
    tfidf_search(query, index, k=10) -> list[(doc_id, score)]
        Person 6. tf-idf with cosine similarity.
    bm25_search(query, index, k=10) -> list[(doc_id, score)]
        Person 7. Own implementation, parameters K1 and B as constants.
    rocchio_search(query, index, k=10, ...) -> list[(doc_id, score)]
        Person 9. BM25 with pseudo-relevance feedback.

Ranked functions return the top `k` only, best first, higher score is better.
For evaluation, call with `k=len(docs)` to get the full ranking.
Query words that are not in the index are ignored, not an error.
An empty query returns an empty list.

## 5. Metrics (Person 8, `metrics.py`)

    precision_at_k(ranking, relevant, k=10) -> float
    average_precision(ranking, relevant) -> float
    ndcg_at_k(ranking, relevant, k=10) -> float
    mean_average_precision(all_rankings, qrels) -> float

`ranking` is a list of doc ids, best first. `relevant` is a set of doc ids.
`all_rankings` is `{qid: ranking}`.

## 6. Loading data (Person 1, `cranfield.py`)

    load_all(data_dir="data") -> (docs: list[document], queries: list[query], qrels)
    docs_by_id(docs) -> {doc_id: document}

## 7. Interface (Person 10, `app.py`)

    search(q, model, top_k=10) -> list[{"id", "title", "snippet", "score"}]
        model is one of "bm25", "tfidf", "boolean", "rocchio".
        For "boolean", score can be None.

## 8. Changing this contract
Message me with what you need and why. I update this file, post in the group,
and affected owners adjust. Do not change it by yourself, even for a good reason.
