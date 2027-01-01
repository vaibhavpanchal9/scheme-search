"""The analysis of the test (log entry 35), on made-up results worked out by hand."""

import made_up
import pytest

from schemesearch import analysis, guard
from schemesearch.folders import Folders

ALL = ("title", "bm25", "meaning", "hybrid")


def question(number, *places, lang="en", text="who helps me"):
    return {
        "id": f"q{number:03}",
        "question": text,
        "lang": lang,
        "right": ["a", "b"],
        "methods": {method: {"place": p} for method, p in zip(ALL, places, strict=True)},
    }


RESULT = {
    "by_question": [
        question(31, None, 1, 5, 6),
        question(32, None, None, 5, 1),  # place 5 is in the top 5, and place 6 is not
        question(33, None, None, None, None, lang="hinglish"),
        question(34, 10, None, None, None),  # the titles alone find it: not missed by every method
        question(35, None, 6, 10, 5),
    ]
}


def numbers(questions):
    return [int(q["id"][1:]) for q in questions]


def test_missed_by_every_method_means_all_four_and_the_whole_top_10():
    assert numbers(analysis.missed(RESULT)) == [33]


@pytest.mark.parametrize(
    ("first", "second", "groups"),
    [
        ("meaning", "bm25", [[31], [32], [], [33, 34, 35]]),
        ("hybrid", "bm25", [[], [32, 35], [31], [33, 34]]),
        ("hybrid", "meaning", [[32], [35], [31], [33, 34]]),
    ],
)
def test_the_four_groups_of_each_pair(first, second, groups):
    found = analysis.split(RESULT, first, second)
    assert list(found) == ["both", "only the first", "only the second", "none"]
    assert [numbers(questions) for questions in found.values()] == groups


def test_a_line_names_the_question_the_scheme_and_both_places():
    asked = question(42, None, 7, None, 2, lang="hinglish", text="kya *main* a|b_c <i> sakta hoon")
    same, other = {"a": "Boat Loan", "b": "Boat Loan"}, {"a": "Boat Loan", "b": "Loans [2]"}
    assert analysis.line(asked, same, ("meaning", "bm25")) == (
        r'- **42** (Hinglish): "kya \*main\* a\|b\_c \<i\> sakta hoon" Right scheme: *Boat Loan*. '
        "Meaning search: not in the top 10. BM25: place 7."
    )
    assert r"*Boat Loan / Loans \[2\]*." in analysis.line(asked, other)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return analysis.make(made_up.scored(tmp_path_factory.mktemp("scored")))


def test_the_whole_file_on_the_made_up_project(made):
    # The places by hand stand at the top of test_evaluate.py.
    headings = [line for line in made.split("\n") if line.startswith("#")]
    assert headings == [
        "# Where the methods differ on the test",
        "## By language and by source",
        "## Missed by every method",
        "## Found by one method and not by the other, in the top 5",
        "### Meaning search and BM25",
        "### Hybrid search and BM25",
        "### Hybrid search and Meaning search",
    ]
    mrr, recall = made.split("**In the first 5 (Recall@5)**")
    row = "| All questions | 3 | 0.333 (0.000 to 1.000) | 0.666 (0.000 to 1.000) | "
    assert row + "0.833 (0.500 to 1.000) | 1.000 (1.000 to 1.000) |" in mrr
    assert row + "1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) |" in recall
    for start in ("| English | 2 |", "| Hinglish | 1 |", "| Only Wikipedia's documents | 2 |"):
        assert start in mrr and start in recall
    assert "| Only official pages | 2 |" in mrr
    assert "0 of 3 questions: no search has a right document in the top 10." in made
    pair = made.split("### Meaning search and BM25")[1].split("###")[0]
    assert "| Both | Only Meaning search | Only BM25 | None of the two |" in pair
    assert "| 2 | 1 | 0 | 0 |" in pair
    assert 'Only Meaning search:\n\n- **3** (Hinglish): "bade log raat ko' in pair
    assert "Only BM25:" not in pair
    assert "| 3 | 0 | 0 | 0 |" in made.split("### Hybrid search and Meaning search")[1]


def test_a_group_without_a_question_says_so():
    group = {"questions": 0}
    empty = {
        **group,
        "by_language": {"en": group, "hinglish": group},
        "by_source_alone": {"wikipedia": group, "official": group},
    }
    assert analysis.table(empty, "mrr@10")[3] == "| English | 0 " + "| no question " * 4 + "|"


def test_no_claim_is_made(made):
    assert "**No claim is made from this file.**" in made
    for word in ("better", "worse", "best", "cannot tell", "wins", "beats"):
        assert word not in made.lower()


def test_the_saved_file_is_what_the_script_writes():
    folders = Folders()
    path = folders.results / analysis.FILE
    if (folders.results / "test.json").exists():
        assert path.read_text(encoding="utf-8") == analysis.make(folders)
    else:
        assert not path.exists()
        with pytest.raises(guard.NotAllowed):
            analysis.make(folders)
