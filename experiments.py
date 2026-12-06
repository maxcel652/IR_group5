"""experiments.py
Owner: Person 8. Milestone M5. Lecture 8.

What goes here: running every configuration on all 225 queries and printing the table.
Run with: python experiments.py

Steps:
1. cranfield.load_all() for documents, queries and qrels.
2. Build the index twice, stem=True and stem=False (index_io.build_index).
3. For each model (tf-idf, BM25, later Rocchio) and each stemming setting:
   rank ALL documents for each query (k = len(docs)), using the query's "W" text,
   then compute P@10, MAP and nDCG@10 against qrels[query["qid"]].
4. Print a table: model | stemming | P@10 | MAP | nDCG@10
   and save it to results/results.csv.

Notes:
- Record the BM25 baseline first. M6 is judged against it.
- If MAP is near 0, check you used qid and not id.
- State the relevance threshold (codes 1 to 3) in the report.
"""


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
