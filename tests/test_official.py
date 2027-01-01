"""How saved pages become data/official.jsonl, on made-up pages."""

import json

import pytest

from schemesearch import corpus, official


def page(
    name="a_1_x", slug="blue", text="Details\nSewing machines.", saved="2027-01-01T10:00", **more
):
    category, number, _ = name.split("_")
    url = f"https://www.myscheme.gov.in/schemes/{slug}"
    file = {"file": f"{name}.mhtml", "category": category, "number": int(number), "url": url}
    file |= {"saved_at": f"{saved}:00+05:30", "sha256": name}
    document = {
        "title": slug.title(),
        "url": url,
        "saved_on": saved[:10],
        "parts": {},
        "text": text,
    }
    return file, document | {"unknown": []} | more


def test_each_address_is_one_document_and_the_first_saving_gives_the_date():
    pages = [
        page("a_1_x", "blue", saved="2027-01-02T09:00"),
        page("b_1_x", "blue", saved="2027-01-01T18:00"),
        page("b_2_y", "amber"),
    ]
    documents, manifest = official.build(pages)
    assert [d["doc_id"] for d in documents] == ["official-amber", "official-blue"]
    assert documents[1]["saved_on"] == "2027-01-01"
    assert manifest["pages_saved"] == 3 and manifest["schemes"] == 2
    assert [d["times_saved"] for d in manifest["documents"]] == [1, 2]
    assert [p["file"] for p in manifest["pages"]] == ["a_1_x.mhtml", "b_1_x.mhtml", "b_2_y.mhtml"]


def test_two_texts_at_one_address_stop_the_script():
    with pytest.raises(ValueError, match="different texts"):
        official.build([page("a_1_x"), page("b_1_x", text="Details\nAnother text.")])


@pytest.mark.parametrize(
    ("part", "ways"),
    [
        ("Application Process\nOnline\nOffline\nStep 1: Go online", ["Online", "Offline"]),
        ("Application Process\nOnline - via CSCs\nStep 1", ["Online - via CSCs"]),
        ("Application Process\nOnline applications are opened in June.\nOffline", []),
        ("Application Process", []),
    ],
)
def test_the_ways_to_apply_are_the_short_lines_at_the_start(part, ways):
    assert official.ways_to_apply({"parts": {"application-process": part}}) == ways
    assert official.ways_to_apply({"parts": {}}) == []


def test_writing_keeps_wikipedia_and_adds_the_pages(tmp_path):
    wikipedia = {"pages_kept": 0, "fetched_to": "2027-01-01T00:00:00", "documents": []}
    (tmp_path / "manifest.json").write_text(json.dumps({"wikipedia": wikipedia}))
    ways = {"application-process": "Application Process\nOnline\nOffline"}
    documents, manifest = official.build([page(title="Blue | Kite", parts=ways)])
    official.write(documents, manifest, tmp_path)
    (line,) = corpus.load(tmp_path)
    assert line == {
        "doc_id": "official-blue",
        "source": "official",
        "title": "Blue | Kite",
        "url": "https://www.myscheme.gov.in/schemes/blue",
        "saved_on": "2027-01-01",
        "text": "Details\nSewing machines.",
    }
    whole = json.loads((tmp_path / "manifest.json").read_text())
    assert whole["wikipedia"] == wikipedia and list(whole) == ["wikipedia", "official"]
    text = (tmp_path / "ATTRIBUTION.md").read_text()
    assert text.startswith(corpus.attribution(wikipedia))
    assert "| [Blue \\| Kite](<https://www.myscheme.gov.in/schemes/blue>) | 2027-01-01 |" in text
    assert "On 1 pages that offer two ways" in " ".join(text.split())


def test_a_page_that_cannot_be_read_or_has_an_unknown_part_stops_the_script(tmp_path, monkeypatch):
    (tmp_path / "a_1_x.mhtml").write_bytes(b"x")
    monkeypatch.setattr(official, "read_mhtml", lambda data: None)
    good = page(parts={p: f"{p}\ntext" for p in ("details", "benefits", "eligibility")})[1]
    monkeypatch.setattr(official, "parse", lambda data: good | {"unknown": ["fees"]})
    with pytest.raises(ValueError, match="unknown parts: fees"):
        official.read_all(tmp_path)
    monkeypatch.setattr(official, "parse", lambda data: good | {"title": ""})
    with pytest.raises(ValueError, match="no title"):
        official.read_all(tmp_path)
