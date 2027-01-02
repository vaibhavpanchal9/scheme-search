"""The numbers in the README come from the files (log entry 36)."""

import json
import re

import made_up
import pytest

from schemesearch import guard, readme
from schemesearch.chunk import SETTINGS, name_of
from schemesearch.evaluate import three
from schemesearch.folders import Folders
from schemesearch.questions import DEV, TOTAL
from schemesearch.text import words

FOLDERS = Folders()
README = (FOLDERS.root / "README.md").read_text(encoding="utf-8")
MANIFEST = json.loads((FOLDERS.data / "manifest.json").read_text(encoding="utf-8"))
WIKI, OFFICIAL = MANIFEST["wikipedia"]["pages_kept"], MANIFEST["official"]["schemes"]
SAVED, TEST = MANIFEST["official"]["pages_saved"], TOTAL - DEV
LOSES = README.partition("\n## Where each method loses\n")[2].partition("\n## ")[0]
RESULT = json.loads((FOLDERS.results / "test.json").read_text(encoding="utf-8"))["by_question"]

CHOICE = json.loads((FOLDERS.results / "dev_choice.json").read_text(encoding="utf-8"))
# For BM25 alone: the length and the title of its best setting on dev, and its number there.
BM25 = {setting: CHOICE["mrr@10"][name_of(*setting)]["bm25"] for setting in SETTINGS}
OWN = max(BM25, key=BM25.get)
ON_DEV = {three(BM25[OWN]), three(CHOICE["mrr@10"][CHOICE["chosen"]]["bm25"]), str(OWN[0])}

# Every number outside the markers. A new one has to be written down here, with its reason.
FROM_FILES = {str(n) for n in (WIKI + OFFICIAL, WIKI, OFFICIAL, SAVED, TOTAL, DEV, TEST)}
FIXED = {
    *("3", "2027"),  # the deadline
    *("1", "2", "3", "4"),  # the four methods, and "1 point"
    *("1/2", "1/3", "0", "10", "95%"),  # how the score and the ranges work
    *("5", "15", "6"),  # the plan of the saved pages, and the places that may be wrong (entry 22)
    *("3.12", "26", "1.6", "4.0"),  # Python, Node, GB on the disk, CC BY-SA and CC BY
}


def test_between_the_markers_stands_exactly_what_the_script_writes():
    _, between, _ = readme.parts(README)
    assert between == readme.expected(FOLDERS)


def test_outside_the_markers_every_number_is_known():
    before, _, after = readme.parts(README)
    assert after.count(LOSES) == 1  # its numbers have a test of their own, a stricter one
    text = re.sub(r"```.*?```", " ", before + after.replace(LOSES, ""), flags=re.S)
    text = re.sub(r"^\[e\d+\]: .*$", " ", text, flags=re.M)  # the addresses of the log entries
    text = re.sub(r"`[^`]*`|\]\([^)]*\)|\]\[e\d+\]|[Ee]ntry \d+", " ", text)
    text = re.sub(r"MRR@10|BM25|sha256", " ", text)
    numbers = set(re.findall(r"\d+(?:[.,/]\d+)*%?", text))
    assert numbers - FROM_FILES - ON_DEV - FIXED == set()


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


def test_the_setting_that_was_better_for_bm25_on_dev_is_named():
    length, with_title = OWN
    assert name_of(*OWN) != CHOICE["chosen"]
    chosen = CHOICE["mrr@10"][CHOICE["chosen"]]
    assert chosen["average"] == max(row["average"] for row in CHOICE["mrr@10"].values())
    assert (
        f"by the best average of BM25 and meaning search on the {DEV} dev questions. "
        f"For BM25 alone, another setting had a higher MRR@10 there: {three(BM25[OWN])} "
        f"with passages of {length} words and {'the' if with_title else 'no'} title, "
        f"against {three(chosen['bm25'])} with the chosen setting "
        f"([the numbers](results/dev_choice.json)). With {DEV} questions this can be chance."
    ) in " ".join(README.split())


def test_the_licence_of_the_questions_is_named():
    licences = " ".join(README.split("\n## Licences\n")[1].split())
    assert (
        "- **The questions** in `questions/`: "
        "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), by Vaibhav Panchal."
    ) in licences


# --- "Where each method loses" --------------------------------------------------------------------


def place(number, method):
    return next(q for q in RESULT if q["id"] == f"q{number:03}")["methods"][method]["place"]


def example(number):
    """The question and its right document."""
    question = next(q for q in RESULT if q["id"] == f"q{number:03}")
    lines = [
        json.loads(line)
        for name in ("wiki.jsonl", "official.jsonl")
        for line in (FOLDERS.data / name).read_text(encoding="utf-8").splitlines()
    ]
    (right,) = question["right"]
    return question["question"], next(doc for doc in lines if doc["doc_id"] == right)


def has_not(number, method):
    assert place(number, method) is None
    return "does not have it in the first 10"


def test_every_number_in_where_each_method_loses_comes_from_the_result():
    text = " ".join(LOSES.split())
    places = [[method["place"] for method in q["methods"].values()] for q in RESULT]
    titles = [q["methods"]["title"]["place"] for q in RESULT]
    title_misses = sum(p is None or p > 5 for p in titles)
    missed = [q for q, found in zip(RESULT, places, strict=True) if found == [None] * 4]
    hinglish = sum(q["lang"] == "hinglish" for q in missed)
    sentences = [
        f"on the {TEST} test questions, and no claims.",
        f"For {title_misses} of the {TEST} questions it does not have the right scheme in the "
        "first 5.",
        "In the three examples below it does not have it in the first 10 either.",
        f"BM25 {has_not(49, 'bm25')}, and meaning search has it at place {place(49, 'meaning')}.",
        f"Meaning search {has_not(47, 'meaning')}, although",
        f"BM25 has it at place {place(47, 'bm25')}, and hybrid search at place "
        f"{place(47, 'hybrid')}.",
        f"meaning search has the right scheme at place {place(49, 'meaning')}, and hybrid search "
        f"{has_not(49, 'hybrid')}.",
        f"For {len(missed)} of the {TEST} questions no search has the right scheme in the "
        "first 10.",
        f"Of these {len(missed)}, {hinglish} are in Hinglish. "
        f"Of all {TEST}, {sum(q['lang'] == 'hinglish' for q in RESULT)} are.",
    ]
    for number in (47, 49, 51):
        question, document = example(number)
        assert place(number, "title") is None
        sentences += [
            f'uestion {number}: "{question}"',
            f"The right scheme is *{document['title']}*.",
        ]
    assert "q051" in [q["id"] for q in missed]
    for sentence in sentences:
        assert sentence in text, sentence
        text = text.replace(sentence, " ")
    # No other number may stand here. BM25 is a name, and question 49 is an example twice.
    assert not re.search(r"\d", text.replace("BM25", "").replace("Question 49 again.", "", 1))


def test_the_shared_words_of_the_examples_are_those_of_the_two_texts():
    text = " ".join(LOSES.split())
    shared = {}
    for number in (47, 49):
        question, document = example(number)
        in_document = set(words(f"{document['title']} {document['text']}"))
        shared[number] = [w for w in dict.fromkeys(words(question)) if w in in_document]
    assert sorted(shared[49]) == sorted(["for", "and", "to", "is", "a"])
    assert 'They share only "for", "and", "to", "is" and "a".' in text
    assert {"house", "build", "loan", "interest"} <= set(shared[47])
    assert 'both texts say "house", "build", "loan" and "interest".' in text


def test_where_each_method_loses_makes_no_claim():
    assert not re.search(r"\b(better|worse|best|worst|beats?|wins?|stronger|weaker)\b", LOSES)


@pytest.mark.parametrize("name", ["README.md", "docs/testing.md"])
def test_no_command_has_a_comment_behind_it(name):
    """In a terminal on a Mac, zsh takes "# the tests" for three more arguments, and it fails."""
    text = (FOLDERS.root / name).read_text(encoding="utf-8")
    blocks = re.findall(r"^```\n(.*?)^```$", text, flags=re.S | re.M)
    assert len(blocks) == text.count("```") // 2 > 0
    assert [line for block in blocks for line in block.splitlines() if "#" in line] == []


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
