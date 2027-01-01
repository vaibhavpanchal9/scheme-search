"""The tool for writing the questions, on the made-up project, with typed answers."""

import subprocess
import sys

import made_up
import pytest

from schemesearch.questions import QUESTION_COLUMNS
from schemesearch.write_questions import Stop, Writer, check

QUESTION = "Your question: "
GOOD = "i deliver letters in the wet season, who pays for my coat"


class Screen:
    """Types the answers, and remembers what was visible at each one."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.visible = ""
        self.seen = []  # pairs: what was asked, and what stood on the screen

    def clear(self):
        self.visible = ""

    def show(self, text=""):
        self.visible += text + "\n"

    def ask(self, prompt):
        self.seen.append((prompt, self.visible))
        return self.answers.pop(0)


@pytest.fixture
def folders(tmp_path):
    return made_up.project(tmp_path)


def run(folders, *answers):
    screen = Screen(*answers)
    end = Writer(folders, screen).run()
    assert screen.answers == [], "the tool stopped before all answers were typed"
    return end, screen


def rows(folders, name):
    path = folders.questions / f"{name}.tsv"
    return path.read_text().split("\n")[1:-1] if path.exists() else []


def test_three_questions_from_the_first_look_to_the_file(folders):
    end, screen = run(
        folders,
        *["", "do postmen get a coat and shoes", "k", GOOD, ""],  # a copy: "k" does not keep it
        *["", "can a fisherman borrow for his boat", "k"],  # an ordinary word of the title stays
        *["", "bade log raat ko padhna seekh sakte hain", ""],
    )
    assert end == "The list is at its end, with 3 questions."
    assert rows(folders, "dev") == [
        f"q001\t{GOOD}\ten\tumbrella\treworded",
        "q002\tcan a fisherman borrow for his boat\ten\tboat\tkept: boat",
        "q003\tbade log raat ko padhna seekh sakte hain\thinglish\tschool\t",
    ]
    assert rows(folders, "test") == []
    remark = [visible for prompt, visible in screen.seen if prompt == QUESTION][1]
    assert 'Copied from the document: "postmen get a coat and"' in remark


def test_title_link_and_text_are_hidden_whenever_a_question_is_typed(folders):
    _, screen = run(folders, "", "?", "", GOOD, "?", "", "", "s", "x", "s", "x")
    typed = [visible for prompt, visible in screen.seen if prompt == QUESTION]
    looked = [visible for prompt, visible in screen.seen if prompt == "> "]
    secrets = ("Umbrella Help", "Rain Gear", "https://", "Postmen get a coat", "Free umbrellas")
    assert len(typed) == 4
    assert not any(secret in visible for visible in typed for secret in secrets)
    for visible in looked[:3]:  # the first look and the two looks again
        assert "Umbrella Help" in visible and "https://e.org/wiki-1" in visible
    assert GOOD in typed[3]  # the version typed before the second look is still there


def test_the_official_text_comes_first_and_m_shows_more(folders):
    with pytest.raises(Stop):
        run(folders, "m", "q")
    screen = Screen("m", "q")
    with pytest.raises(Stop):
        Writer(folders, screen).run()
    first, second = (visible for _, visible in screen.seen)
    assert "Postmen get a coat" in first and "Free umbrellas" not in first
    assert "m = more text" in first and "m = more text" not in second
    assert "Postmen get a coat" in second and "Free umbrellas" in second


def test_a_skip_needs_a_reason_and_is_remembered(folders):
    screen = Screen("s", "", "s", "two schemes in one", "q")
    with pytest.raises(Stop):
        Writer(folders, screen).run()
    assert rows(folders, "skipped") == ["umbrella\ttwo schemes in one"]
    assert "Boat Loan" in screen.seen[-1][1]
    again = Screen("q")
    with pytest.raises(Stop):
        Writer(folders, again).run()
    # The next scheme, and still question 1: a skip takes no number.
    assert "Boat Loan" in again.seen[0][1] and "Question 1 of 100" in again.seen[0][1]


def test_stopping_loses_no_saved_question_and_saves_no_open_one(folders):
    with pytest.raises(Stop):
        run(folders, "", GOOD, "", "", "can a fisherman get money", "q")
    assert rows(folders, "dev") == [f"q001\t{GOOD}\ten\tumbrella\t"]
    end, _ = run(folders, "", "can a fisherman get money", "", "s", "x")
    assert end == "The list is at its end, with 2 questions."
    assert [row[:4] for row in rows(folders, "dev")] == ["q001", "q002"]


@pytest.mark.parametrize(
    "answer",
    [
        "who pays",
        "नाव के लिए पैसा कौन देता है",
        "who pays me for the नाव please",
        "k",
        "does help mean that postmen get a coat",  # a word of the title, and a copy
    ],
)
@pytest.mark.parametrize("then", ["", "k"])
def test_what_is_short_copied_or_in_hindi_letters_is_not_saved(folders, answer, then):
    with pytest.raises(Stop):
        run(folders, "", answer, then, "q")
    assert rows(folders, "dev") == []


def many_schemes(folders, written):
    """40 schemes with the same document, and the first questions written already."""
    ids = [f"s{n:02}" for n in range(1, 41)]
    made_up.write_table(folders.schemes, ("scheme_id", "doc_id"), [(i, "wiki-1") for i in ids])
    folders.order.write_text("".join(f"{n}. `{i}` x\n" for n, i in enumerate(ids, start=1)))
    # Each with a text of its own, because no two questions may be the same (log entry 31).
    lines = [(f"q{n:03}", f"{GOOD} {n}", "en", f"s{n:02}", "") for n in range(1, written + 1)]
    made_up.write_table(folders.part("dev"), QUESTION_COLUMNS, lines)


def test_after_30_dev_questions_it_stops_and_then_goes_on_in_the_test_file(folders):
    many_schemes(folders, 29)
    end, screen = run(folders, "", GOOD, "")
    assert "The 30 dev questions are written" in end
    assert "HINGLISH" in screen.seen[0][1]  # number 30 is a third one
    assert rows(folders, "dev")[-1] == f"q030\t{GOOD}\thinglish\ts30\t"
    with pytest.raises(Stop):
        run(folders, "", f"{GOOD} too", "", "q")
    assert len(rows(folders, "dev")) == 30
    assert rows(folders, "test") == [f"q031\t{GOOD} too\ten\ts31\t"]


def test_a_deleted_line_is_asked_for_again_with_its_number_and_scheme(folders):
    many_schemes(folders, 5)
    path = folders.part("dev")
    path.write_text("".join(x for x in path.open() if not x.startswith("q003")))
    with pytest.raises(Stop):
        run(folders, "", GOOD, "", "q")
    assert rows(folders, "dev")[-1] == f"q003\t{GOOD}\thinglish\ts03\t"


def test_the_second_check_names_what_is_still_flagged(folders, capsys):
    made_up.write_table(folders.part("dev"), QUESTION_COLUMNS, made_up.QUESTIONS)
    assert check(Writer(folders, Screen())) == 0
    out = capsys.readouterr().out
    assert "3 questions, 2 were flagged while writing: 1 reworded, 1 kept a word" in out
    made_up.write_table(
        folders.part("test"), QUESTION_COLUMNS, [("q031", "a loan for my net", "en", "boat", "")]
    )
    assert check(Writer(folders, Screen())) == 1
    assert "in the title: ['loan']" in capsys.readouterr().out


@pytest.mark.parametrize("then", ["", "k"])
def test_a_text_that_another_question_has_is_not_saved(folders, then):
    many_schemes(folders, 30)  # question 31 goes into the other file, and it is refused there too
    screen = Screen("", f"{GOOD.upper()}, 7?", then, f"{GOOD} 77", "", "q")
    with pytest.raises(Stop):
        Writer(folders, screen).run()
    typed = [visible for prompt, visible in screen.seen if prompt == QUESTION]
    assert "Question 7 has the same text already." in typed[1] and "Return = save" not in typed[1]
    assert "Question 7 has" in typed[2] and "Question 7 has" not in typed[3]
    assert rows(folders, "test") == [f"q031\t{GOOD} 77\ten\ts31\t"]


def test_a_deleted_question_may_come_back_with_its_old_text(folders):
    many_schemes(folders, 5)
    path = folders.part("dev")
    path.write_text("".join(x for x in path.open() if not x.startswith("q003")))
    with pytest.raises(Stop):
        run(folders, "", f"{GOOD} 3", "", "q")
    assert rows(folders, "dev")[-1].startswith(f"q003\t{GOOD} 3\t")


def test_the_second_check_finds_the_same_text_in_both_files(folders, capsys):
    made_up.write_table(folders.part("dev"), QUESTION_COLUMNS, made_up.QUESTIONS)
    first, second = made_up.QUESTIONS[:2]
    doubles = [("q031", first[1].upper() + "?", "en", first[3], first[4])]
    made_up.write_table(folders.part("test"), QUESTION_COLUMNS, doubles)
    assert check(Writer(folders, Screen())) == 1
    out = capsys.readouterr().out
    assert f"the same text as {first[0]}" in out and "1 questions are still flagged" in out
    assert f"{second[0]}:" not in out


def test_an_unknown_scheme_in_the_order_stops_the_tool(folders):
    folders.order.write_text("1. `ship` x\n")
    with pytest.raises(ValueError, match="ship"):
        Writer(folders, Screen())


def test_the_tool_does_not_even_load_a_search():
    code = "import sys, schemesearch.write_questions; print(*sys.modules)"
    loaded = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    ).stdout.split()
    assert "schemesearch.questions" in loaded
    searches = ("bm25", "dense", "hybrid", "ranking", "embed", "evaluate", "cli")
    assert not [name for name in searches if f"schemesearch.{name}" in loaded]
