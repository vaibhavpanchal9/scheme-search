"""The index file for the browser, and the lists for the check against Python."""

import json

import made_up
import pytest

from schemesearch import web_index as web
from schemesearch.bm25 import passage_search
from schemesearch.chunk import cut
from schemesearch.text import words

DOCUMENTS = [
    {"doc_id": "b", "title": "Boat Loan", "url": "https://e.org/b", "source": "wikipedia"},
    {"doc_id": "a", "title": "Café Help", "url": "https://e.org/a", "source": "official"},
]
DOCUMENTS[0]["text"] = "Money for a boat. A boat costs Rs. 6,000."
DOCUMENTS[1]["text"] = "Free coffee."


# The same examples stand in web/src/search/words.test.ts.
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("The farmer's boat, 2nd Edition!", ["the", "farmer", "s", "boat", "2nd", "edition"]),
        ("Café São Tomé", ["cafe", "sao", "tome"]),
        ("Rs. 6,000 or ₹1,00,000", ["rs", "6000", "or", "100000"]),
        ("17,18 and 2019,2020", ["17", "18", "and", "2019", "2020"]),
        ("नाव boat ६", ["boat"]),
        ("", []),
    ],
)
def test_the_examples_of_the_word_rule_that_typescript_has_too(text, expected):
    assert words(text) == expected


def test_the_index_by_hand():
    index = web.build(DOCUMENTS, 150, False)
    assert index["setting"] == "passages_150"
    assert (index["k1"], index["b"], index["average_length"]) == (1.2, 0.75, 5.5)
    assert index["documents"][1] == {
        "doc_id": "a",
        "title": "Café Help",
        "url": "https://e.org/a",
        "source": "official",
    }
    assert index["passages"] == {
        "document": [0, 1],
        "length": [9, 2],
        "text": ["Money for a boat. A boat costs Rs. 6,000.", "Free coffee."],
    }
    assert index["words"]["boat"] == [0, 2]
    assert index["words"]["6000"] == [0, 1]
    # ln(1 + (2 - 1 + 0.5) / (1 + 0.5)) = ln 2. Every word here stands in one passage.
    assert index["idf"] == {"1": pytest.approx(0.693147, abs=1e-6)}


def test_an_added_title_is_searched_and_not_shown():
    index = web.build(DOCUMENTS, 300, True)
    assert index["setting"] == "passages_300_title"
    assert index["words"]["boat"] == [0, 3]
    assert index["words"]["cafe"] == [1, 1]
    assert index["passages"]["length"] == [11, 4]
    assert index["passages"]["text"][1] == "Free coffee."


def test_every_word_finds_its_idf_and_no_number_is_lost_in_the_file():
    documents = [{**DOCUMENTS[0], "doc_id": f"d{n}", "text": "one " * n + "two"} for n in (0, 1, 3)]
    index = json.loads(json.dumps(web.build(documents, 150, False)))
    search = passage_search(cut(documents, 150, False))
    assert set(index["words"]) == {"one", "two"}
    for word, found in index["words"].items():
        assert index["idf"][str(len(found) // 2)] == search.idf(word)
    assert index["average_length"] == search.average == 7 / 3  # every digit of it


def test_a_doc_id_that_two_languages_may_order_differently_is_refused():
    with pytest.raises(ValueError, match="é"):
        web.build([{**DOCUMENTS[0], "doc_id": "é"}], 150, False)


def test_300_lists_of_words_as_they_stand_in_the_text():
    lists = web.random_lists(DOCUMENTS)
    assert len(lists) == 300 and lists == web.random_lists(DOCUMENTS)
    lengths = {len(question.split(" ")) for question in lists}
    assert lengths == set(range(1, 13))
    drawn = {word for question in lists for word in question.split(" ")}
    assert drawn == set("Boat Loan Money for a boat. A boat costs Rs. 6,000. Café Help".split()) | {
        "Free",
        "coffee.",
    }


def test_half_of_the_lists_give_rare_words_the_same_chance():
    often = [{**DOCUMENTS[0], "title": "rare", "text": "often " * 5000}]
    lists = web.random_lists(often)
    with_rare = [sum("rare" in question for question in lists[start::2]) for start in (0, 1)]
    assert with_rare[0] < 10 and with_rare[1] > 75  # of 150 each


def test_what_python_finds_holds_document_score_and_passage():
    found = web.expected(DOCUMENTS, 150, False, ["boat", "nothing"])
    (hit,), nothing = found
    score = passage_search(cut(DOCUMENTS, 150, False)).rank("boat")[0].score
    assert hit == ["b", score, 0] and nothing == []


def test_the_page_needs_a_named_setting(tmp_path, capsys):
    with pytest.raises(SystemExit):
        web.main(["build"], DOCUMENTS, tmp_path)
    web.main(["build", "passages_300"], DOCUMENTS, tmp_path)
    index = json.loads((tmp_path / "public" / "index.json").read_text(encoding="utf-8"))
    assert index["setting"] == "passages_300"
    assert "index.json: " in capsys.readouterr().out


def test_the_check_uses_the_test_questions_only_after_the_test(tmp_path):
    folders = made_up.project(tmp_path)
    made_up.add_questions(folders, "dev")
    folders.part("test").write_text("not even opened")
    dev = [question for _, question, *_ in made_up.QUESTIONS]
    assert web.scored_questions(folders) == dev
    made_up.add_questions(folders, "test")
    assert web.scored_questions(folders) == dev
    folders.results.mkdir()
    (folders.results / "test.json").write_text("{}")
    assert web.scored_questions(folders) == dev + dev

    web.main(["check"], DOCUMENTS, tmp_path / "web", folders)
    saved = (tmp_path / "web" / "check" / "passages_150.expected.json").read_text(encoding="utf-8")
    expected = json.loads(saved)
    assert expected["questions"] == 6 and expected["lists"][300:] == dev + dev
    assert len(expected["found"]) == 306


def test_the_check_files_cover_all_four_settings_and_nothing_found_is_printed(tmp_path, capsys):
    web.main(["check"], DOCUMENTS, tmp_path)
    names = ["passages_150", "passages_150_title", "passages_300", "passages_300_title"]
    assert sorted(p.name for p in (tmp_path / "check").iterdir()) == sorted(
        f"{name}.{kind}.json" for name in names for kind in ("index", "expected")
    )
    out = capsys.readouterr().out
    assert not any(word in out.lower() for word in ("boat", "coffee", "caf"))
