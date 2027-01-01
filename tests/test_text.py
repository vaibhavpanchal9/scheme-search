"""How a text becomes words. The browser's search must give the same words."""

import pytest

from schemesearch.text import words


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Pension for OLD farmers", ["pension", "for", "old", "farmers"]),
        ("Pradhān Mantrī Yojanā, café", ["pradhan", "mantri", "yojana", "cafe"]),
        ("₹6,000 (US$84) in 2018-19", ["6", "000", "us", "84", "in", "2018", "19"]),
        ("the farmer's e-NAM", ["the", "farmer", "s", "e", "nam"]),
        ("योजना ABC कौशल", ["abc"]),
        ("  \n\t ", []),
    ],
)
def test_words(text, expected):
    assert words(text) == expected


def test_one_letter_with_an_accent_or_a_letter_and_an_accent_give_the_same_word():
    assert words("Yojan\u0101") == words("Yojana\u0304") == ["yojana"]
