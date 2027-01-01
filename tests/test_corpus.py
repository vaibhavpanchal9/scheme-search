"""The cleaning and the rules for leaving pages out, on small made-up articles."""

import json

import pytest

from schemesearch import corpus
from schemesearch import fetch_wikipedia as fw


def test_headings_lose_their_signs_and_paragraphs_stay():
    raw = "It gives money.\n\n\n== Eligibility ==\nFarmers.\nWith land.\n\n=== Age ===\nOver 18."
    assert corpus.clean(raw) == (
        "It gives money.\n\nEligibility\nFarmers.\nWith land.\n\nAge\nOver 18."
    )


def test_sections_that_are_not_about_the_scheme_go_with_their_sub_sections():
    raw = (
        "Text.\n== See also ==\nAnother scheme\n=== More ===\nA third scheme\n"
        "== Impact ==\nIt helped.\n== References ==\n== External links ==\nOfficial site"
    )
    assert corpus.clean(raw) == "Text.\n\nImpact\nIt helped."


def test_a_heading_without_text_goes_but_one_with_a_filled_sub_heading_stays():
    raw = "Text.\n== Table ==\n== Benefits ==\n=== Money ===\n6,000 a year.\n=== Empty ===\n"
    assert corpus.clean(raw) == "Text.\n\nBenefits\n\nMoney\n6,000 a year."


def test_footnote_marks_go_but_other_words_in_brackets_stay():
    raw = "It paid 82.8 million.[1][23] An NSC [National Saving Certificate] is given.[4]"
    assert corpus.clean(raw) == (
        "It paid 82.8 million. An NSC [National Saving Certificate] is given."
    )


def test_odd_spaces_become_normal_and_invisible_characters_go():
    assert corpus.clean("Rs.\u00a06,000\u2009 a\u200b year\u00ad \t.") == "Rs. 6,000 a year ."


def test_hindi_keeps_the_invisible_characters_that_it_needs():
    word = "\u0915\u094d\u200d\u0937"  # a zero width joiner changes how the letters are drawn
    assert corpus.clean(word) == word


LONG = "This scheme pays a pension to people who have no other income. " * 10


def extract_page(pageid, title, extract, **more):
    return {
        "pageid": pageid,
        "ns": 0,
        "title": title,
        "lastrevid": pageid * 10,
        "canonicalurl": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
        "revisions": [{"revid": pageid * 10, "timestamp": "2026-12-01T00:00:00Z"}],
        "extract": extract,
        **more,
    }


@pytest.fixture
def cache(tmp_path):
    """A small cache, written by the fetch script itself from a made-up server."""
    pages = {
        1: extract_page(1, "Pension A|B", LONG),
        2: extract_page(2, "Short one", "Only this.\n== References ==\n" + LONG),
        5: extract_page(5, "a loan scheme", LONG),
    }
    members = [
        {"pageid": 1, "ns": 0, "title": "Pension A|B"},
        {"pageid": 2, "ns": 0, "title": "Short one"},
        {"pageid": 3, "ns": 0, "title": "List of pensions"},
        {"pageid": 4, "ns": 0, "title": "Old name", "redirect": True},
        {"pageid": 5, "ns": 0, "title": "a loan scheme"},
    ]

    def get(url):
        number = url.partition("pageids=")[2].partition("&")[0]
        found = [pages[int(number)]] if number else members
        return 200, {}, json.dumps({"query": {"pages": found}}).encode()

    folder = tmp_path / "cache"
    fetcher = fw.Fetcher(folder, get=get, sleep=lambda seconds: None)
    _, articles = fw.listing(fetcher)
    fw.fetch_texts(fetcher, articles)
    assert fetcher.requests == 4  # the list, and three texts: none for the two left out by name
    return folder


def test_every_page_is_kept_or_counted_under_one_rule(cache):
    documents, manifest = corpus.build(cache)
    assert [d["title"] for d in documents] == ["a loan scheme", "Pension A|B"]
    out = manifest["pages_left_out"]
    assert {rule: pages["count"] for rule, pages in out.items()} == {
        "redirect": 1,
        "list_of": 1,
        "short": 1,
    }
    # "Short one" is long as Wikipedia sends it and short after the cleaning: the rule counts after.
    assert out["short"]["pages"] == [{"title": "Short one", "characters": 10}]
    assert manifest["pages_found"] == 5 and manifest["pages_kept"] == 2


def test_the_same_cache_gives_the_same_files(cache, tmp_path):
    for name in ("one", "two"):
        corpus.write(*corpus.build(cache), folder=tmp_path / name)
    for file in ("wiki.jsonl", "manifest.json", "ATTRIBUTION.md"):
        assert (tmp_path / "one" / file).read_bytes() == (tmp_path / "two" / file).read_bytes()


def test_a_sign_of_the_table_inside_a_title_does_not_break_the_attribution(cache):
    _, manifest = corpus.build(cache)
    assert "| [Pension A\\|B](<https://en.wikipedia.org/wiki/Pension_A|B>) | [10]" in (
        corpus.attribution(manifest)
    )


def test_a_text_that_does_not_belong_to_its_revision_stops_the_build(cache):
    name = "page_1.json"
    answer = json.loads((cache / name).read_text())
    answer["query"]["pages"][0]["lastrevid"] = 999
    fetcher = fw.Fetcher(cache)
    fetcher.keep(name, fetcher.log[name]["url"], json.dumps(answer).encode())
    with pytest.raises(ValueError, match="do not belong together"):
        corpus.build(cache)


def test_building_never_asks_wikipedia(tmp_path):
    with pytest.raises(fw.FetchError, match="not in the cache"):
        corpus.build(tmp_path / "empty")
