"""main.py
Owner: Person 1 (leader). Command-line entry point.

    python main.py build
    python main.py search "your query" [--model bm25|tfidf|boolean|rocchio] [--no-stem]

build:  load data, build the index (index_io.build_index), save it into saved_index/,
        print index_stats.
search: load the saved index, run the query with the chosen model, print the top 10:
        rank, doc id, title, start of the abstract.

I fill this in once the other modules are merged.
"""
import argparse


def main():
    parser = argparse.ArgumentParser(description="UBaSearch")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="build and save the index")
    s = sub.add_parser("search", help="run a query")
    s.add_argument("query")
    s.add_argument("--model", default="bm25", choices=["bm25", "tfidf", "boolean", "rocchio"])
    s.add_argument("--no-stem", action="store_true")
    args = parser.parse_args()
    raise NotImplementedError(f"'{args.command}' is not implemented yet")


if __name__ == "__main__":
    main()
