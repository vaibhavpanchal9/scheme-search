"""The question files and the check of the wording, on made-up documents."""

import pytest

from schemesearch.questions import (
    QUESTION_COLUMNS,
    SKIPPED_COLUMNS,
    add_row,
    copied,
    from_title,
    note,
    read_order,
    read_questions,
    read_rows,
    still_flagged,
)

COAT = {"title": "Rain Gear", "text": "Postmen get a coat and an umbrella. It costs Rs. 6,000."}
HELP = {"title": "Help for the Umbrella", "text": "Free umbrellas. Is it for the poor?"}


def test_four_words_in_a_row_are_a_copy_and_three_are_not():
    assert copied("do postmen get a hat", [COAT]) == []
    assert copied("do postmen get a coat", [COAT]) == ["postmen get a coat"]
    assert copied("do POSTMEN get a coat, and shoes?", [COAT]) == ["postmen get a coat and"]


def test_two_copied_pieces_are_named_one_by_one():
    question = "postmen get a coat but who says it costs rs 6000"
    assert copied(question, [COAT]) == ["postmen get a coat", "it costs rs 6000"]


def test_the_copy_check_reads_every_document_and_the_titles():
    assert copied("we want help for the umbrella", [COAT, HELP]) == ["help for the umbrella"]


def test_four_small_words_in_a_row_are_not_a_copy():
    assert copied("is it for the old", [HELP]) == []
    assert copied("it for the poor", [HELP]) == ["it for the poor"]


def test_words_of_any_title_are_flagged_once_and_small_words_never():
    assert from_title("rain for the gear in the rain, any help?", [COAT, HELP]) == [
        "rain",
        "gear",
        "help",
    ]
    assert from_title("who pays for the coat", [COAT, HELP]) == []


def test_the_note_and_the_second_check_of_a_saved_question():
    assert note([], False) == ""
    assert note([], True) == "reworded"
    assert note(["rain", "help"], True) == "reworded; kept: rain, help"
    row = {"question": "is there help in the rain", "note": "kept: rain"}
    assert still_flagged(row, [COAT, HELP]) == ([], ["help"])
    assert still_flagged({**row, "note": "kept: rain, help"}, [COAT, HELP]) == ([], [])


def test_rows_are_added_and_read_back(tmp_path):
    path = tmp_path / "new" / "skipped.tsv"
    assert read_rows(path, SKIPPED_COLUMNS) == []
    add_row(path, SKIPPED_COLUMNS, {"scheme_id": "a", "reason": "not clear"})
    path.write_text(path.read_text().rstrip("\n"))  # as some editors leave a file
    add_row(path, SKIPPED_COLUMNS, {"scheme_id": "b", "reason": "too wide"})
    assert path.read_text() == "scheme_id\treason\na\tnot clear\nb\ttoo wide\n"
    with pytest.raises(ValueError, match="tab"):
        add_row(path, SKIPPED_COLUMNS, {"scheme_id": "c", "reason": "x\ty"})


@pytest.mark.parametrize(
    ("line", "why"),
    [
        ("1\twho pays\ten\tboat\t", "looks like q001"),
        ("q001\twho pays\ten\tboat\t\nq001\twho pays\ten\tboat\t", "twice"),
        ("q001\t?\ten\tboat\t", "empty"),
        ("q001\twho pays\thindi\tboat\t", "unknown language"),
        ("q001\twho pays\ten\tship\t", "unknown scheme"),
        ("q001\twho pays\ten\tboat", "4 columns"),
    ],
)
def test_a_wrong_line_in_a_question_file_stops_everything(tmp_path, line, why):
    path = tmp_path / "dev.tsv"
    path.write_text("\t".join(QUESTION_COLUMNS) + "\n" + line + "\n")
    with pytest.raises(ValueError, match=why):
        read_questions(path, {"boat": ["wiki-2"]})


def test_the_order_is_read_from_the_numbered_lines_only(tmp_path):
    path = tmp_path / "order.md"
    path.write_text("# Order of `schemes`\n\nSeed 1.\n\n1. `b` Title `x`\n2. `a` Title\n")
    assert read_order(path) == ["b", "a"]
