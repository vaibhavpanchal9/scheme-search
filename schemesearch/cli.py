"""Search from the command line.

    python -m schemesearch.cli "yearly money for a small farmer"
    python -m schemesearch.cli "yearly money for a small farmer" --method title --top 3

Meaning search and hybrid come with the vectors of stage 3.
"""

import argparse

from schemesearch.bm25 import passage_search, title_search
from schemesearch.chunk import cut
from schemesearch.corpus import DATA, load

SHOWN = 200  # characters of the best passage


def search(documents, question, method, limit, with_title):
    """The ranked documents, each with its score and the text that gave it this score."""
    if method == "title":
        index, texts = title_search(documents), [d["title"] for d in documents]
    else:
        passages = cut(documents, limit, with_title)
        index, texts = passage_search(passages), [p.text for p in passages]
    by_id = {d["doc_id"]: d for d in documents}
    return [(by_id[hit.doc_id], hit.score, texts[hit.passage]) for hit in index.rank(question)]


def main(argv=None, folder=DATA):
    parser = argparse.ArgumentParser(description="Search the scheme documents.")
    parser.add_argument("question")
    parser.add_argument("--method", choices=["bm25", "title"], default="bm25")
    parser.add_argument("--words", type=int, choices=[150, 300], default=150, help="passage length")
    parser.add_argument("--with-title", action="store_true", help="add the title to each passage")
    parser.add_argument("--top", type=int, default=5, help="how many documents to show")
    args = parser.parse_args(argv)

    found = search(load(folder), args.question, args.method, args.words, args.with_title)
    if not found:
        print("No document shares a word with this question.")
    for place, (document, score, text) in enumerate(found[: args.top], start=1):
        print(f"{place}. {document['title']}  ({document['source']}, score {score:.3f})")
        print(f"   {document['url']}")
        if args.method != "title":
            line = " ".join(text.split())
            print(f"   {line[:SHOWN]}{'...' if len(line) > SHOWN else ''}")


if __name__ == "__main__":
    main()
