"""The numbers in the README come from the files (log entry 36)."""

import json
import re

import made_up
import pytest

from schemesearch import guard, readme
from schemesearch.folders import Folders
from schemesearch.questions import DEV, TOTAL

FOLDERS = Folders()
README = (FOLDERS.root / "README.md").read_text(encoding="utf-8")
MANIFEST = json.loads((FOLDERS.data / "manifest.json").read_text(encoding="utf-8"))
WIKI, OFFICIAL = MANIFEST["wikipedia"]["pages_kept"], MANIFEST["official"]["schemes"]
SAVED, TEST = MANIFEST["official"]["pages_saved"], TOTAL - DEV

# Every number outside the markers. A new one has to be written down here, with its reason.
FROM_FILES = {str(n) for n in (WIKI + OFFICIAL, WIKI, OFFICIAL, SAVED, TOTAL, DEV, TEST)}
FIXED = {
    *("3", "2027"),  # the deadline
    *("1", "2", "3", "4"),  # the four methods, and "1 point"
    *("1/2", "1/3", "0", "10", "95%"),  # how the score and the ranges work
    *("5", "15", "6"),  # the plan of the saved pages, and the places that may be wrong (entry 22)
    *("3.12", "26", "1.6", "4.0"),  # Python, Node, GB on the disk, CC BY-SA
}


def test_between_the_markers_stands_exactly_what_the_script_writes():
    _, between, _ = readme.parts(README)
    assert between == readme.expected(FOLDERS)


def test_outside_the_markers_every_number_is_known():
    before, _, after = readme.parts(README)
    text = re.sub(r"```.*?```", " ", before + after, flags=re.S)
    text = re.sub(r"^\[e\d+\]: .*$", " ", text, flags=re.M)  # the addresses of the log entries
    text = re.sub(r"`[^`]*`|\]\([^)]*\)|\]\[e\d+\]|[Ee]ntry \d+", " ", text)
    text = re.sub(r"MRR@10|BM25|sha256", " ", text)
    numbers = set(re.findall(r"\d+(?:[.,/]\d+)*%?", text))
    assert numbers - FROM_FILES - FIXED == set()


@pytest.mark.parametrize(
    "sentence",
    [
        f"There are {WIKI + OFFICIAL}: {WIKI} articles of the English Wikipedia and {OFFICIAL} "
        "official pages",
        f"of the {SAVED} saved places",
        f"{TOTAL} questions",
        f"The first {DEV} (*dev*)",
        f"the other {TEST} (*test*)",
        f"Only {TEST} test questions",
    ],
)
def test_the_counts_in_the_text_are_those_of_the_files(sentence):
    assert sentence in " ".join(README.split())


def test_the_readme_says_whether_the_test_has_run():
    scored = (FOLDERS.results / "test.json").exists()
    assert ("The test has not run yet" in README) is not scored
    assert (readme.WAITING in README) is not scored


# --- The script, on the made-up project -----------------------------------------------------------

EMPTY = f"# x\n\n## What was found\n\n{readme.START}\nold\n{readme.END}\n\n## How\n\nit works\n"


def test_the_block_holds_the_three_claims_and_all_numbers(tmp_path):
    folders = made_up.scored(tmp_path)
    block = readme.expected(folders)
    result = guard.real_result(folders)
    bold = re.findall(r"^- \*\*(.+)\*\*$", block, flags=re.M)
    assert bold == [row["claim"] for row in result["differences"]] and len(bold) == 3
    assert block.startswith("3 test questions, 4 documents.")
    assert "at most 150 words, without the title." in block
    assert "| Method | MRR@10 | At place 1 | In the first 5 | In the first 10 |" in block
    # By hand, see test_evaluate.py: meaning search has the places 1, 2 and 1.
    places = "0.833 (0.500 to 1.000) | 0.666 (0.000 to 1.000) | 1.000 (1.000 to 1.000) | "
    assert f"| Meaning search | {places}1.000 (1.000 to 1.000) |" in block
    assert block.count("\n| ") == 5
    assert not re.search("better|best|worse", re.sub(r"\*\*.+\*\*", "", block))


def test_filling_changes_only_what_stands_between_the_markers():
    once = readme.fill(EMPTY, "new\n\nlines")
    assert once == EMPTY.replace("\nold\n", "\n\nnew\n\nlines\n\n")
    assert readme.fill(once, "new\n\nlines") == once
    assert readme.parts(once)[1] == "new\n\nlines"


@pytest.mark.parametrize(
    "broken",
    [
        EMPTY.replace(readme.START, ""),
        EMPTY.replace(readme.END, ""),
        EMPTY + readme.START,
        EMPTY.replace("## What was found", "## Something else"),
        f"# x\n\n## What was found\n\n{readme.END}\nold\n{readme.START}\n\n## How\n",
    ],
)
def test_a_readme_without_its_two_markers_is_refused(broken):
    with pytest.raises(ValueError, match="wrong order|needs this line"):
        readme.fill(broken, "new")


def test_a_result_that_is_not_real_never_gets_into_the_readme(tmp_path):
    folders = made_up.scored(tmp_path)
    path = folders.results / "test.json"
    path.write_text(path.read_text().replace("{", '{"made_up": true,', 1))
    with pytest.raises(guard.NotAllowed, match="made up"):
        readme.expected(folders)
