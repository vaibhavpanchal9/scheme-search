"""The question files, and the check of a question's wording (docs/decisions.md, 2027-01-01 (16)).

This file compares words. It runs no search.
"""

import os
import re

from schemesearch.text import words

QUESTION_COLUMNS = ("id", "question", "lang", "scheme_id", "note")
SKIPPED_COLUMNS = ("scheme_id", "reason")
SCHEME_COLUMNS = ("scheme_id", "doc_id")
LANGUAGES = ("en", "hinglish")
DEV = 30  # questions 1 to 30 are for choosing the settings
TOTAL = 100

RUN = 4  # this many words in a row from a document are a copy
# Words that say nothing about a scheme. They may stand in a title and in a question.
SMALL_WORDS = frozenset(
    "a an and are as at be by for from in into is it its of on or per that the this to under with "
    "aur hai hain ka ke ki ko me mein par se".split()
)
HINDI_LETTERS = re.compile("[\u0900-\u097f]")
ORDER_LINE = re.compile(r"\d+\. `([^`]+)`")
ID = re.compile(r"q(\d{3})")


# --- The files ------------------------------------------------------------------------------------


def read_rows(path, columns):
    """The lines of a table with tabs, each as a dict. A file that is not there yet is empty."""
    if not path.exists():
        return []
    first, *lines = path.read_text(encoding="utf-8").rstrip("\n").split("\n")
    if tuple(first.split("\t")) != columns:
        raise ValueError(f"{path.name}: the first line must be the columns {', '.join(columns)}")
    rows = []
    for number, line in enumerate(lines, start=2):
        fields = line.split("\t")
        if len(fields) != len(columns):
            raise ValueError(f"{path.name}, line {number}: {len(fields)} columns in this line")
        rows.append(dict(zip(columns, fields, strict=True)))
    return rows


def add_row(path, columns, row):
    """Add one line and make sure that it is on the disk before we go on."""
    fields = [row[column] for column in columns]
    if any(re.search(r"[\t\r\n]", field) for field in fields):
        raise ValueError("a field may not hold a tab or a line end")
    path.parent.mkdir(parents=True, exist_ok=True)
    before = path.read_text(encoding="utf-8") if path.exists() else ""
    start = "\t".join(columns) + "\n" if not before else ""
    if before and not before.endswith("\n"):  # the file was changed by hand
        start = "\n"
    with path.open("a", encoding="utf-8") as file:
        file.write(start + "\t".join(fields) + "\n")
        file.flush()
        os.fsync(file.fileno())


def read_schemes(path):
    """For each scheme its documents. Any of them is a right answer to the scheme's question."""
    schemes = {}
    for row in read_rows(path, SCHEME_COLUMNS):
        schemes.setdefault(row["scheme_id"], []).append(row["doc_id"])
    return schemes


def read_order(path):
    """The scheme_ids of order.md, from the top."""
    lines = path.read_text(encoding="utf-8").split("\n")
    return [found.group(1) for found in map(ORDER_LINE.match, lines) if found]


def read_questions(path, schemes):
    """The questions of one file. Stops at the first one that is not in order."""
    rows = read_rows(path, QUESTION_COLUMNS)
    seen = set()
    for row in rows:
        wrong = (
            (not ID.fullmatch(row["id"]) and "an id looks like q001")
            or (row["id"] in seen and "the id is there twice")
            or (not words(row["question"]) and "the question is empty")
            or (row["lang"] not in LANGUAGES and f"unknown language {row['lang']}")
            or (row["scheme_id"] not in schemes and f"unknown scheme {row['scheme_id']}")
        )
        if wrong:
            raise ValueError(f"{path.name}, question {row['id']}: {wrong}")
        seen.add(row["id"])
    return rows


# --- The check of the wording ---------------------------------------------------------------------


def runs(tokens):
    return [tuple(tokens[n : n + RUN]) for n in range(len(tokens) - RUN + 1)]


def copied(question, documents):
    """The pieces of the question that stand word for word, 4 words or more, in a document."""
    theirs = {
        run
        for document in documents
        for text in (document["title"], document["text"])
        for run in runs(words(text))
    }
    mine = words(question)
    inside = set()
    for start, run in enumerate(runs(mine)):
        if run in theirs and not SMALL_WORDS.issuperset(run):
            inside.update(range(start, start + RUN))
    pieces = []
    for n in sorted(inside):
        if n - 1 in inside:
            pieces[-1] += " " + mine[n]
        else:
            pieces.append(mine[n])
    return pieces


def from_title(question, documents):
    """The words of the question that stand in a title, without the small ones."""
    titles = {word for document in documents for word in words(document["title"])}
    own = dict.fromkeys(words(question))
    return [w for w in own if w in titles and w not in SMALL_WORDS and len(w) > 1]


def same_text(question, others):
    """The id of the first other question with the same words in the same order, or None."""
    mine = words(question)
    return next((other["id"] for other in others if words(other["question"]) == mine), None)


def note(kept, reworded):
    parts = ["reworded"] if reworded else []
    return "; ".join(parts + ([f"kept: {', '.join(kept)}"] if kept else []))


def still_flagged(row, documents):
    """What the check says about a saved question, without the words that were kept on purpose."""
    kept = set(words(row["note"].partition("kept:")[2]))
    title = [word for word in from_title(row["question"], documents) if word not in kept]
    return copied(row["question"], documents), title
