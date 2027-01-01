"""Cutting documents into passages, with small limits so that it can be checked by eye."""

import pytest

from schemesearch.chunk import cut, passages, sentences
from schemesearch.corpus import load
from schemesearch.text import words


def test_a_sentence_ends_at_a_line_end_or_before_a_space_and_a_capital_letter():
    text = "Aim\nIt pays Rs. 6,000 a year. Who can apply? Farmers! See pmkisan.gov.in for more."
    assert sentences(text) == [
        "Aim\n",
        "It pays Rs. 6,000 a year. ",
        "Who can apply? ",
        "Farmers! ",
        "See pmkisan.gov.in for more.",
    ]


def test_sentences_are_joined_as_long_as_they_fit():
    text = "One two three. Four five. Six seven eight. Nine."
    assert passages(text, 5) == ["One two three. Four five.", "Six seven eight. Nine."]
    assert passages(text, 4) == ["One two three.", "Four five.", "Six seven eight. Nine."]
    assert passages(text, 9) == [text]


def test_a_sentence_longer_than_the_limit_is_cut_at_the_limit():
    text = "Start here. One two three four five six seven. End."
    assert passages(text, 3) == ["Start here.", "One two three", "four five six", "seven. End."]


def test_the_cut_inside_a_long_sentence_falls_on_a_space():
    # "2018-19" is two words for the search. Only one of them would still fit.
    assert passages("it began in 2018-19 and ended", 4) == ["it began in", "2018-19 and ended"]


def test_a_number_with_commas_is_one_word_of_the_limit():
    assert passages("it pays 1,00,000 rupees now", 3) == ["it pays 1,00,000", "rupees now"]


def test_an_added_title_is_searched_and_does_not_count_for_the_limit():
    document = {"doc_id": "d", "title": "Old Age Pension", "text": "One two. Three four."}
    assert [(p.text, p.searched) for p in cut([document], 2, with_title=True)] == [
        ("One two.", "Old Age Pension\nOne two."),
        ("Three four.", "Old Age Pension\nThree four."),
    ]
    assert [p.searched for p in cut([document], 2, with_title=False)] == ["One two.", "Three four."]


@pytest.mark.parametrize("limit", [150, 300])
def test_on_the_real_documents_nothing_is_lost_and_no_passage_is_too_long(limit):
    for document in load():
        found = passages(document["text"], limit)
        assert "".join("".join(found).split()) == "".join(document["text"].split())
        assert all(0 < len(words(p)) <= limit for p in found), document["title"]
