"""index_io.py
Owner: Person 3. Milestone M2. Lectures 2, 3 and 5.

What goes here: the full index object, saving it, loading it, and its statistics.
Provides (docs/CONTRACT.md section 3):
    build_index(docs, stem=True) -> index
    save_index(index, path)
    load_index(path) -> index
    index_stats(index) -> dict

build_index calls index.build_postings (Person 2), then adds:
    "stem": the stem flag, "N": number of documents,
    "doc_len": {doc_id: token count}, "avg_len": average document length.
A document with no indexable text still counts in N and has length 0.

save/load:
- Save into saved_index/ (ignored by Git). pickle is simplest. JSON also works,
  but it turns integer keys into strings, so convert them back on load.
- After save then load, the index must equal the original. Test that.

index_stats must give: vocabulary size, total number of postings, size on disk in bytes.
The report needs these numbers, with and without stemming.
"""


def build_index(docs, stem=True):
    """Return the full index dict described in the contract."""
    raise NotImplementedError


def save_index(index, path):
    """Write the index to disk at path."""
    raise NotImplementedError


def load_index(path):
    """Read an index from path and return it."""
    raise NotImplementedError


def index_stats(index):
    """Return a dict with vocabulary size, number of postings, and size on disk."""
    raise NotImplementedError
