"""The frozen Wikipedia articles in data/, checked against their manifest, in CI as on the Mac."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from schemesearch import corpus

DATA = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(scope="module")
def manifest():
    return json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))["wikipedia"]


@pytest.fixture(scope="module")
def articles():
    lines = (DATA / "wiki.jsonl").read_text(encoding="utf-8").split("\n")
    assert lines.pop() == ""  # the file ends with a new line
    return [json.loads(line) for line in lines]


def test_the_file_is_the_one_the_manifest_names(manifest):
    data = (DATA / "wiki.jsonl").read_bytes()
    assert manifest["file"] == {
        "path": "data/wiki.jsonl",
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def test_every_article_has_its_revision_id_link_and_sha256_in_the_manifest(manifest, articles):
    from_file = [
        {
            "doc_id": a["doc_id"],
            "title": a["title"],
            "url": a["url"],
            "revision_id": a["revision_id"],
            "characters": len(a["text"]),
            "sha256": hashlib.sha256(a["text"].encode("utf-8")).hexdigest(),
        }
        for a in articles
    ]
    from_manifest = [{key: d[key] for key in from_file[0]} for d in manifest["documents"]]
    assert from_file == from_manifest


def test_revision_ids_links_and_dates_are_real_values(manifest):
    for d in manifest["documents"]:
        assert isinstance(d["revision_id"], int) and d["revision_id"] > 0, d["title"]
        assert d["url"].startswith("https://en.wikipedia.org/wiki/"), d["title"]
        assert d["fetched_at"].startswith("2027-01-01T"), d["title"]
        assert d["categories"], d["title"]


def test_no_article_is_there_twice(articles):
    for key in ("doc_id", "title", "url", "revision_id", "text"):
        twice = [value for value, n in Counter(a[key] for a in articles).items() if n > 1]
        assert twice == [], f"two articles share the same {key}"


def test_the_rules_for_leaving_pages_out_hold(manifest, articles):
    assert all(a["source"] == "wikipedia" for a in articles)
    assert not [a["title"] for a in articles if a["title"].startswith("List of")]
    assert not [a["title"] for a in articles if len(a["text"]) < corpus.MIN_CHARACTERS]
    assert manifest["minimum_characters"] == corpus.MIN_CHARACTERS == 500


def test_every_page_that_was_found_is_kept_or_counted_as_left_out(manifest, articles):
    left_out = manifest["pages_left_out"]
    assert set(left_out) == {"redirect", "list_of", "short"}
    assert all(rule["count"] == len(rule["pages"]) for rule in left_out.values())
    assert manifest["pages_kept"] == len(articles)
    assert manifest["pages_found"] == len(articles) + sum(r["count"] for r in left_out.values())


def test_the_texts_are_clean(articles):
    for a in articles:
        assert a["text"] == corpus.tidy(a["text"]), a["title"]
        assert "\n\n\n" not in a["text"] and "== " not in a["text"], a["title"]
        headings = {block.split("\n")[0].lower() for block in a["text"].split("\n\n")}
        assert not headings & corpus.DROPPED_SECTIONS, a["title"]


def test_the_attribution_names_every_article_with_link_and_revision(manifest):
    # The official pages follow after it (tests/test_official_data.py).
    text = (DATA / "ATTRIBUTION.md").read_text(encoding="utf-8")
    assert text.startswith(corpus.attribution(manifest))
    for d in manifest["documents"]:
        assert f"(<{d['url']}>) | [{d['revision_id']}]" in corpus.attribution(manifest)
