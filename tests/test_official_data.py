"""The official pages in data/, checked against their manifest. The saved files are not needed."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from schemesearch import corpus, official
from schemesearch.parse_official import ADDRESS, FILE_NAME

DATA = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(scope="module")
def whole():
    return json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def manifest(whole):
    return whole["official"]


@pytest.fixture(scope="module")
def documents():
    lines = (DATA / "official.jsonl").read_text(encoding="utf-8").split("\n")
    assert lines.pop() == ""
    return [json.loads(line) for line in lines]


def test_the_file_is_the_one_the_manifest_names(manifest):
    data = (DATA / "official.jsonl").read_bytes()
    assert manifest["file"] == {
        "path": "data/official.jsonl",
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def test_every_document_is_in_the_manifest_with_its_sha256(manifest, documents):
    from_file = [
        {
            "doc_id": d["doc_id"],
            "title": d["title"],
            "url": d["url"],
            "saved_on": d["saved_on"],
            "characters": len(d["text"]),
            "sha256": hashlib.sha256(d["text"].encode("utf-8")).hexdigest(),
        }
        for d in documents
    ]
    assert from_file == [{k: d[k] for k in from_file[0]} for d in manifest["documents"]]


def test_all_five_places_of_all_fifteen_categories_are_there(manifest):
    places = Counter((p["category"], p["number"]) for p in manifest["pages"])
    categories = {category for category, _ in places}
    assert len(categories) == 15 and set(places.values()) == {1}
    assert set(places) == {(c, n) for c in categories for n in range(1, 6)}
    assert manifest["pages_saved"] == len(manifest["pages"]) == 75


def test_every_saved_page_belongs_to_a_document_and_names_its_file(manifest, documents):
    addresses = Counter(p["url"] for p in manifest["pages"])
    assert addresses == {d["url"]: d["times_saved"] for d in manifest["documents"]}
    for p in manifest["pages"]:
        name = FILE_NAME.fullmatch(p["file"])
        assert (name.group(1), int(name.group(2))) == (p["category"], p["number"])
        assert len(p["sha256"]) == 64 and p["saved_at"].startswith("2027-01-01T")
    assert len({p["sha256"] for p in manifest["pages"]}) == 75


def test_no_document_is_there_twice_and_all_have_the_agreed_fields(documents):
    for key in ("doc_id", "title", "url", "text"):
        assert len({d[key] for d in documents}) == len(documents), key
    for d in documents:
        assert tuple(d) == official.FIELDS and d["source"] == "official"
        assert ADDRESS.fullmatch(d["url"]) and d["doc_id"].isascii()
        assert d["text"] == corpus.tidy(d["text"])
        for heading in ("Details", "Benefits", "Eligibility"):
            assert heading in d["text"].split("\n"), (d["doc_id"], heading)


def test_no_words_of_the_sites_own_windows_are_in_the_texts(documents):
    windows = ("sign in before applying", "Something went wrong", "sure you want to sign out")
    for d in documents:
        assert not [words for words in windows if words in d["text"]], d["doc_id"]
        assert "Apply Now" not in d["text"].split("\n"), d["doc_id"]


def test_the_attribution_names_both_sources(whole):
    text = (DATA / "ATTRIBUTION.md").read_text(encoding="utf-8")
    wikipedia, pages = whole["wikipedia"], whole["official"]
    assert text == corpus.attribution(wikipedia) + official.attribution(pages)
    assert all(f"(<{d['url']}>) | {d['saved_on']} |" in text for d in pages["documents"])
    assert official.POLICY in text
