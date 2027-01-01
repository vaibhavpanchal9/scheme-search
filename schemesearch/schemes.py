"""Which documents belong to one scheme, and the shuffled list of all schemes.

    python -m schemesearch.schemes

It writes data/schemes.tsv and questions/order.md (docs/decisions.md, 2027-01-01 (24) and (27)).
"""

import random

from schemesearch.corpus import load
from schemesearch.folders import Folders
from schemesearch.questions import SCHEME_COLUMNS

SEED = 20270101
# The pairs that Vaibhav confirmed. The first document gives the scheme its id.
TOGETHER = (("official-wbkanyashree", "wiki-48494550"),)  # Kanyashree Prakalpa


def scheme_rows(documents, together=TOGETHER):
    """One (scheme_id, doc_id) for each document."""
    known = [d["doc_id"] for d in documents]
    grouped = [doc_id for group in together for doc_id in group]
    if len(set(grouped)) < len(grouped) or not set(grouped) <= set(known):
        raise ValueError("a pair names a document twice, or one that is not there")
    scheme_of = {doc_id: group[0] for group in together for doc_id in group}
    rows = [(scheme_of.get(doc_id, doc_id), doc_id) for doc_id in known]
    return sorted(rows, key=lambda row: (row[0], row[0] != row[1], row[1]))


def shuffled(rows, seed=SEED):
    schemes = sorted({scheme_id for scheme_id, _ in rows})
    random.Random(seed).shuffle(schemes)
    return schemes


def order_text(order, titles):
    lines = "".join(f"{n}. `{scheme}` {titles[scheme]}\n" for n, scheme in enumerate(order, 1))
    return f"""# The order of the schemes

All {len(order)} schemes, shuffled by `schemesearch/schemes.py` with the seed {SEED}. Questions are
written from the top. So the list decides, and nobody's taste. The rules are in `GUIDE.md`.

{lines}"""


def write(folders):
    documents = load(folders.data)
    rows = scheme_rows(documents)
    order = shuffled(rows)
    titles = {d["doc_id"]: d["title"] for d in documents}
    table = "".join("\t".join(row) + "\n" for row in [SCHEME_COLUMNS, *rows])
    folders.schemes.write_text(table, encoding="utf-8")
    folders.order.write_text(order_text(order, titles), encoding="utf-8")
    return len(documents), len(order)


if __name__ == "__main__":
    print("{} documents, {} schemes".format(*write(Folders())))
