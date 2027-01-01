"""The index file for the search in the browser, and the lists for its check against Python
(docs/decisions.md, 2027-01-01 (19) and (36)).

    python -m schemesearch.web_index build passages_150    writes web/public/index.json
    python -m schemesearch.web_index check                 writes web/check/, for all four settings

What they write is made new from data/ and is not in git. Nobody reads web/check/: it holds what a
search finds in the real documents. The check is web/scripts/agree.mjs, and it prints only numbers.
"""

import argparse
import gzip
import json
import random

from schemesearch.bm25 import K1, B, passage_search
from schemesearch.chunk import SETTINGS, cut, name_of
from schemesearch.corpus import load
from schemesearch.folders import ROOT, Folders
from schemesearch.questions import read_questions, read_schemes

WEB = ROOT / "web"
SEED = 20270101
LISTS = 300
MOST_WORDS = 12
TOP = 10
# What the page needs to show a document. An article has a revision_id, an official page a date.
SHOWN = ("doc_id", "title", "url", "source", "revision_id", "saved_on")


def build(documents, limit, with_title):
    """Everything the browser needs for the keyword search. The numbers come from the BM25 class."""
    strange = [d["doc_id"] for d in documents if not d["doc_id"].isascii()]
    if strange:
        raise ValueError(f"Python and JavaScript may order these doc_ids differently: {strange}")
    passages = cut(documents, limit, with_title)
    search = passage_search(passages)
    number = {d["doc_id"]: n for n, d in enumerate(documents)}
    found_in = search.found_in
    return {
        "setting": name_of(limit, with_title),
        "k1": K1,
        "b": B,
        "average_length": search.average,
        "documents": [{key: d[key] for key in SHOWN if key in d} for d in documents],
        "passages": {
            "document": [number[p.doc_id] for p in passages],
            "length": search.lengths,
            "text": [p.text for p in passages],
        },
        # For a word that stands in n passages the browser looks up idf[n].
        "idf": {str(len(found)): search.idf(word) for word, found in found_in.items()},
        # For each word: passage, how often, next passage, how often, and so on.
        "words": {word: [x for pair in found_in[word] for x in pair] for word in sorted(found_in)},
    }


def random_lists(documents):
    """300 lists of 1 to 12 random words, as they stand in the texts: "Rs.6,000," or "farmer's"."""
    draw = random.Random(SEED)
    running = [word for d in documents for word in f"{d['title']} {d['text']}".split()]
    different = sorted(set(running))
    return [
        " ".join(draw.choices(source, k=draw.randint(1, MOST_WORDS)))
        for _ in range(LISTS // 2)
        for source in (running, different)
    ]


def scored_questions(folders):
    """The questions that were scored already. Before the test, test.tsv is not even opened."""
    parts = ["dev", "test"] if (folders.results / "test.json").exists() else ["dev"]
    schemes = read_schemes(folders.schemes)
    return [q["question"] for p in parts for q in read_questions(folders.part(p), schemes)]


def expected(documents, limit, with_title, lists):
    """What Python finds for each list: doc_id, score and the number of the best passage."""
    search = passage_search(cut(documents, limit, with_title))
    return [[list(hit) for hit in search.rank(question)[:TOP]] for question in lists]


def as_bytes(content):
    return json.dumps(content, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = as_bytes(content)
    path.write_bytes(data)
    packed = len(gzip.compress(data, 9, mtime=0))
    print(f"{path.name}: {len(data):,} bytes, {packed:,} bytes as the browser gets it (gzip)")


def main(argv=None, documents=None, web=WEB, folders=None):
    settings = {name_of(*setting): setting for setting in SETTINGS}
    parser = argparse.ArgumentParser(description="Write the index for the search in the browser.")
    steps = parser.add_subparsers(dest="step", required=True)
    steps.add_parser("build", help="the index of the page").add_argument(
        "setting", choices=settings
    )
    steps.add_parser("check", help="all four settings, and what Python finds")
    args = parser.parse_args(argv)
    documents = documents or load()

    if args.step == "build":
        write(web / "public" / "index.json", build(documents, *settings[args.setting]))
        return
    questions = scored_questions(folders or Folders())
    lists = random_lists(documents) + questions
    for name, setting in settings.items():
        write(web / "check" / f"{name}.index.json", build(documents, *setting))
        found = expected(documents, *setting, lists)
        write(
            web / "check" / f"{name}.expected.json",
            {"lists": lists, "questions": len(questions), "found": found},
        )


if __name__ == "__main__":
    main()
