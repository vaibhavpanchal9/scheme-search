"""The list of schemes: the rules on made-up documents, and the real files in the repository."""

import hashlib
import re
from collections import Counter

import pytest

from schemesearch import corpus, schemes
from schemesearch.folders import ROOT, Folders
from schemesearch.questions import read_order, read_schemes

FOLDERS = Folders()
MADE_UP = [{"doc_id": i} for i in ("wiki-3", "wiki-1", "official-b", "official-a")]


def test_a_pair_shares_the_id_of_its_first_document_and_all_others_stand_alone():
    assert schemes.scheme_rows(MADE_UP, [("official-b", "wiki-1")]) == [
        ("official-a", "official-a"),
        ("official-b", "official-b"),
        ("official-b", "wiki-1"),
        ("wiki-3", "wiki-3"),
    ]


def test_the_document_that_gives_the_id_comes_first():
    rows = schemes.scheme_rows(MADE_UP, [("wiki-3", "official-a", "wiki-1")])
    assert rows[1:] == [("wiki-3", "wiki-3"), ("wiki-3", "official-a"), ("wiki-3", "wiki-1")]


@pytest.mark.parametrize(
    "pairs", [[("wiki-1", "wiki-9")], [("wiki-1", "wiki-3"), ("wiki-3", "official-a")]]
)
def test_a_pair_with_an_unknown_or_a_repeated_document_is_refused(pairs):
    with pytest.raises(ValueError, match="a pair names"):
        schemes.scheme_rows(MADE_UP, pairs)


def test_the_shuffle_depends_on_the_seed_and_not_on_the_order_of_the_documents():
    rows = [(f"s{n}", f"d{n}") for n in range(30)]
    assert schemes.shuffled(rows) == schemes.shuffled(rows[::-1])
    assert schemes.shuffled(rows) != schemes.shuffled(rows, seed=1) != sorted(r[0] for r in rows)


# --- The real files -------------------------------------------------------------------------------


def test_every_document_belongs_to_one_scheme_and_only_the_confirmed_pairs_share_one():
    table = read_schemes(FOLDERS.schemes)
    in_table = Counter(doc_id for doc_ids in table.values() for doc_id in doc_ids)
    assert in_table == Counter(d["doc_id"] for d in corpus.load())
    shared = {scheme: doc_ids for scheme, doc_ids in table.items() if len(doc_ids) > 1}
    assert shared == {"official-wbkanyashree": ["official-wbkanyashree", "wiki-48494550"]}


def test_the_files_are_what_the_script_writes(tmp_path):
    copy = Folders(tmp_path)
    copy.data.mkdir()
    copy.questions.mkdir()
    for name in ("wiki.jsonl", "official.jsonl"):
        (copy.data / name).write_bytes((FOLDERS.data / name).read_bytes())
    schemes.write(copy)
    assert copy.schemes.read_bytes() == FOLDERS.schemes.read_bytes()
    assert copy.order.read_bytes() == FOLDERS.order.read_bytes()


def test_the_order_names_every_scheme_once():
    order = read_order(FOLDERS.order)
    assert sorted(order) == sorted(read_schemes(FOLDERS.schemes))
    assert len(order) == len(set(order))


@pytest.mark.parametrize(
    ("heading", "paths"),
    [
        (
            "the documents are frozen",
            ("data/wiki.jsonl", "data/official.jsonl", "data/schemes.tsv", "questions/order.md"),
        ),
        ("the 30 dev questions are frozen", ("questions/dev.tsv",)),
        (
            "dev is scored, and the setting is chosen",
            (
                "artifacts/questions_dev.npy",
                "results/dev_choice.json",
                "results/dev_passages_150.json",
                "results/dev_passages_150_title.json",
                "results/dev_passages_300.json",
                "results/dev_passages_300_title.json",
                "results/dev_tables.md",
            ),
        ),
        (
            "the 70 test questions are frozen",
            (
                "questions/test.tsv",
                "data/wiki.jsonl",
                "data/official.jsonl",
                "data/schemes.tsv",
                "questions/order.md",
                "questions/dev.tsv",
                "artifacts/passages_150.npy",
                "artifacts/passages_150_title.npy",
                "artifacts/passages_300.npy",
                "artifacts/passages_300_title.npy",
                "results/dev_choice.json",
            ),
        ),
        (
            "the test was scored, once",
            (
                "results/test.json",
                "results/test_tables.md",
                "results/test_analysis.md",
                "artifacts/questions_test.npy",
            ),
        ),
    ],
)
def test_the_frozen_files_are_the_ones_that_the_log_names(heading, paths):
    log = (ROOT / "docs" / "decisions.md").read_text(encoding="utf-8")
    (entry,) = [e for e in re.split(r"^## ", log, flags=re.M) if heading in e.split("\n")[0]]
    for path in paths:
        digest = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        assert re.search(rf"^\| `{re.escape(path)}` \| `{digest}` \|$", entry, flags=re.M), path
