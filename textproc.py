"""textproc.py
Owner: Person 1 (leader). Milestone M1. Lecture 3.

What goes here: turning raw text into a clean list of tokens.
Provides (docs/CONTRACT.md section 2): preprocess(text, stem=True)

Steps: lower-case -> split into words (letters and digits) -> remove stop words
-> Porter stemming (only if stem=True).

Decisions you make and write in your worklog:
- Stop-word list: NLTK's English list, or our own list (no download needed).
- Whether to keep numbers.
- Tokenising rule (the starter uses re.findall(r"[a-z0-9]+", text.lower())).

Rules:
- Documents and queries use this same function. Nobody else tokenises text.
- stem=False must skip stemming. Milestone 5 compares with and without.
- NLTK's PorterStemmer is allowed.
"""


def preprocess(text, stem=True):
    """Return a list of normalised tokens from text."""
    raise NotImplementedError
