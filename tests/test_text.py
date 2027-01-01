"""How a text becomes words. The browser's search must give the same words."""

import pytest

from schemesearch.text import words


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Pension for OLD farmers", ["pension", "for", "old", "farmers"]),
        ("Pradhān Mantrī Yojanā, café", ["pradhan", "mantri", "yojana", "cafe"]),
        ("₹6,000 (US$84) in 2018-19", ["6000", "us", "84", "in", "2018", "19"]),
        ("the farmer's e-NAM", ["the", "farmer", "s", "e", "nam"]),
        ("योजना ABC कौशल", ["abc"]),
        ("  \n\t ", []),
    ],
)
def test_words(text, expected):
    assert words(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("6,000", ["6000"]),
        ("1,00,000", ["100000"]),
        ("1,00,00,000", ["10000000"]),
        ("12,345,678", ["12345678"]),
        ("3,50,000-4,00,000", ["350000", "400000"]),
        ("1,234.5", ["1234", "5"]),
        # Lists stay lists.
        ("17,18", ["17", "18"]),
        ("2019,2020", ["2019", "2020"]),
        ("08,08", ["08", "08"]),
        ("6, 000", ["6", "000"]),
        ("1,0000", ["1", "0000"]),
        ("a,000", ["a", "000"]),
    ],
)
def test_a_comma_inside_a_number_is_dropped_and_a_comma_in_a_list_is_not(text, expected):
    assert words(text) == expected


def test_a_question_without_the_comma_finds_the_number_with_it():
    assert words("6000 rupees") == words("6,000 rupees")


def test_only_the_digits_0_to_9_count_as_in_javascript():
    assert words("1,2\u09660") == ["1", "2", "0"]  # the middle digit is a Hindi zero


def test_one_letter_with_an_accent_or_a_letter_and_an_accent_give_the_same_word():
    assert words("Yojan\u0101") == words("Yojana\u0304") == ["yojana"]
