"""textproc.py
Owner: Person 1 (Maxcel). Milestone M1. Lecture 3.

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
import re
from functools import lru_cache
from pathlib import Path

from nltk.stem import PorterStemmer


TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
_stemmer = PorterStemmer()


@lru_cache(maxsize=1)
def _load_stopwords():
    """Load stopwords once from the project data file."""
    stopword_path = Path(__file__).resolve().parent / "data" / "english_stopwords.txt"
    if not stopword_path.is_file():
        raise FileNotFoundError("Missing stopword file: {}".format(stopword_path))
    with stopword_path.open(encoding="utf-8") as stopword_file:
        return frozenset(
            line.strip().lower()
            for line in stopword_file
            if line.strip()
        )


@lru_cache(maxsize=100000)
def _stem_token(token):
    """Return the cached Porter-stemmed form of one token."""
    return _stemmer.stem(token)


def preprocess(text, stem=True, remove_stopwords=True):
    """Return lower-case, tokenised and optionally filtered Cranfield text."""
    if text is None:
        return []

    tokens = TOKEN_PATTERN.findall(str(text).lower())
    if remove_stopwords:
        stopwords = _load_stopwords()
        tokens = [token for token in tokens if token not in stopwords]
    if stem:
        tokens = [_stem_token(token) for token in tokens]
    return tokens
