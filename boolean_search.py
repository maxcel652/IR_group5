
import re

from phrase_search import find_phrase
from textproc import preprocess


def boolean_search(query, index):
    """Return a sorted list of doc ids matching the Boolean query."""
    if not query or not query.strip():
        return []

    if query.count('"') % 2:
        return []
    tokens = re.findall(r'"[^"]*"|[()]|[^\s()"]+', query)
    if "".join(tokens).replace('"', "") == "":
        return []

    universe = set(index["doc_len"])
    postings = index["postings"]
    position = 0

    def peek():
        return tokens[position].upper() if position < len(tokens) else None

    def parse_primary():
        nonlocal position
        token = tokens[position]
        if token == "(":
            position += 1
            result = parse_or()
            if peek() != ")":
                raise ValueError("Unclosed parenthesis")
            position += 1
            return result
        if token.startswith('"') and token.endswith('"'):
            position += 1
            return find_phrase(token[1:-1], index)
        if token.upper() in ("AND", "OR", "NOT", ")"):
            raise ValueError("Unexpected Boolean operator: {}".format(token))

        position += 1
        terms = preprocess(token, stem=index["stem"])
        if not terms:
            return set()
        result = set(postings.get(terms[0], {}))
        for term in terms[1:]:
            result.intersection_update(postings.get(term, {}))
        return result

    def parse_unary():
        nonlocal position
        if peek() == "NOT":
            position += 1
            return universe.difference(parse_unary())
        return parse_primary()

    def parse_and():
        nonlocal position
        result = parse_unary()
        while position < len(tokens):
            if peek() == "AND":
                position += 1
                result.intersection_update(parse_unary())
            elif peek() in ("OR", ")"):
                break
            else:
                # Adjacent terms are an implicit AND, including after a closing
                # parenthesis or quoted phrase.
                result.intersection_update(parse_unary())
        return result

    def parse_or():
        nonlocal position
        result = parse_and()
        while peek() == "OR":
            position += 1
            result.update(parse_and())
        return result

    try:
        result = parse_or()
        if position != len(tokens):
            raise ValueError("Unexpected token: {}".format(tokens[position]))
    except (ValueError, IndexError):
        return []
    return sorted(result)
