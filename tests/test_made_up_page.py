"""The made-up files of the page are what the real scripts make today (log entry 20)."""

import json
import re

import made_up_page
import pytest

from schemesearch import web_index
from schemesearch.questions import SMALL_WORDS


def same(a, b):
    """Equal, but the last digits of a number may differ from one computer to another."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[key], b[key]) for key in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    return a == pytest.approx(b, abs=2e-6) if isinstance(a, float) else a == b


@pytest.fixture(scope="module")
def made():
    # As in a file: lists and no tuples.
    return json.loads(json.dumps(made_up_page.make()))


def saved(name):
    return json.loads((made_up_page.FOLDER / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", ["index.json", "test.json", "dev.json"])
def test_the_saved_files_are_up_to_date(made, name):
    new, old = made[name], saved(name)
    # The made-up vectors may differ in their last digit too, and then their sha256 is another one.
    new.pop("made_from", None), old.pop("made_from", None)
    assert same(new, old), "run: python tests/made_up_page.py"


def test_all_files_say_that_they_are_made_up_and_name_no_real_address():
    for name in ("index.json", "test.json", "dev.json"):
        assert saved(name)["made_up"] is True
    for document in saved("index.json")["documents"]:
        assert document["url"].startswith("https://example.org/")


def test_the_real_scripts_never_write_this_mark():
    for path in (made_up_page.ROOT / "schemesearch").glob("*.py"):
        code = path.read_text(encoding="utf-8")
        if path.name == "guard.py":  # it reads the mark, to refuse such a file. It writes no file.
            assert "write" not in code.partition('"""\n\nimport')[2] and "open(" not in code
        else:
            assert "made_up" not in code, path.name


def test_the_index_has_what_the_source_line_of_the_page_needs():
    document = {"doc_id": "a", "title": "A", "url": "u", "text": "one two"}
    article = {**document, "source": "wikipedia", "revision_id": 5}
    page = {**document, "doc_id": "b", "source": "official", "saved_on": "2027-01-01"}
    shown = web_index.build([article, page], 150, False)["documents"]
    assert shown[0]["revision_id"] == 5 and "saved_on" not in shown[0]
    assert shown[1]["saved_on"] == "2027-01-01" and "revision_id" not in shown[1]


def test_the_link_to_what_is_weak_leads_to_a_heading_of_the_readme():
    code = (made_up_page.ROOT / "web" / "src" / "parts" / "How.tsx").read_text(encoding="utf-8")
    readme = (made_up_page.ROOT / "README.md").read_text(encoding="utf-8")
    (target,) = re.findall(r"README\.md#([\w-]+)", code)
    headings = re.findall(r"^## (.+)$", readme, flags=re.MULTILINE)
    assert target in [heading.lower().replace(" ", "-") for heading in headings]


def test_the_page_has_the_same_small_words_as_the_check_of_the_questions():
    code = (made_up_page.ROOT / "web" / "src" / "search" / "mark.ts").read_text(encoding="utf-8")
    block = code[code.index("const SMALL") : code.index("// A number")]
    assert set(" ".join(re.findall(r'"([a-z ]+)"', block)).split()) == SMALL_WORDS
