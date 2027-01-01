"""Cut the documents into passages (docs/decisions.md, 2027-01-01 (11), choice 2).

Whole sentences, at most 150 or 300 words, no overlap. A sentence longer than that is cut.
"""

import re
from typing import NamedTuple

from schemesearch.text import words

# A sentence ends at a line end, or at . ! ? before a space and a capital letter.
SENTENCE_END = re.compile(r"\n+|(?<=[.!?]) +(?=[A-Z])")
PIECE = re.compile(r"\S+\s*")  # anything up to the next space, with the space

# The four settings that dev chooses from: at most so many words, and the title added or not.
SETTINGS = [(limit, with_title) for limit in (150, 300) for with_title in (False, True)]


class Passage(NamedTuple):
    doc_id: str
    text: str  # a piece of the document, letter for letter
    searched: str  # what a search reads: the same, or with the title before it


def sentences(text):
    """The sentences, each with the space or line end after it. Joined, they are the text again."""
    starts = [0] + [end.end() for end in SENTENCE_END.finditer(text)]
    return [text[a:b] for a, b in zip(starts, [*starts[1:], len(text)], strict=True) if a < b]


def pack(parts, limit):
    """Join neighbours, in order, as long as the result has at most `limit` words."""
    packs, size = [], 0
    for part in parts:
        count = len(words(part))
        if packs and size + count <= limit:
            packs[-1] += part
            size += count
        else:
            packs.append(part)
            size = count
    return packs


def passages(text, limit):
    parts = []
    for sentence in sentences(text):
        if len(words(sentence)) > limit:
            parts += pack(PIECE.findall(sentence), limit)
        else:
            parts.append(sentence)
    return [passage.strip() for passage in pack(parts, limit)]


def cut(documents, limit, with_title):
    """All passages of all documents. An added title does not count for the limit."""
    return [
        Passage(d["doc_id"], text, f"{d['title']}\n{text}" if with_title else text)
        for d in documents
        for text in passages(d["text"], limit)
    ]


def name_of(limit, with_title):
    """The name of the saved vectors of one setting, for example passages_150_title."""
    return f"passages_{limit}{'_title' if with_title else ''}"
