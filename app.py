"""app.py
Owner: Person 10. Milestone M6 (interface). Run: python app.py -> http://127.0.0.1:5000

What goes here: a small Flask page. The page has no search logic of its own. It calls
the search functions and shows the results.
Provides (docs/CONTRACT.md section 7): search(q, model, top_k=10)

Requirements from the brief: type a query, see the top 10 results with titles and snippets.
Add a model selector (bm25, tfidf, boolean, rocchio) so we can compare in the demo.

Notes:
- Load the index and the documents ONCE when the server starts, not on each request.
- Index: index_io.load_index("saved_index/index.pkl"), or build it if the file is missing.
- Documents: cranfield.load_all and docs_by_id, for titles and abstracts.
- Snippet: the abstract text around the first query word is better than the first
  200 characters. Start simple.
- Until the real functions exist, build the layout with fake results.
- Also build a command-line version that prints the same top 10. Person 1 will use
  it in main.py.
"""
from flask import Flask, request, render_template

app = Flask(__name__)

# TODO: load the index and documents once here


def search(q, model, top_k=10):
    """Return a list of dicts: {"id", "title", "snippet", "score"}."""
    return []  # TODO: call the real search functions


@app.route("/")
def home():
    q = request.args.get("q", "")
    model = request.args.get("model", "bm25")
    results = search(q, model) if q else []
    return render_template("index.html", q=q, model=model, results=results)


if __name__ == "__main__":
    app.run(debug=True)
