"""The scoring, on the made-up project. Every place below is worked out by hand.

Question 1, "who gives postmen free umbrellas", scheme umbrella (wiki-1 or official-1):
    title: no title has one of these words ("umbrellas" is not "umbrella").           not found
    BM25: wiki-1 has postmen, free, umbrellas. official-1 has postmen only.           place 1
    meaning: wiki-1 scores 1.0, official-1 scores 0.8.                                place 1
Question 2, "can a fisherman borrow for his boat", scheme boat (wiki-2):
    title: Boat Loan.                                                                 place 1
    BM25: wiki-2 has a, for, boat. wiki-1 has for, official-1 has a. Both words are
          equally rare, and wiki-1 is shorter: wiki-2, wiki-1, official-1.            place 1
    meaning: official-1 0.96, wiki-2 0.8, wiki-1 0.6, official-2 0.                   place 2
    hybrid: wiki-2 gets 1/61 + 1/62, official-1 gets 1/63 + 1/61.                     place 1
Question 3, in Hinglish, scheme school (official-2): only meaning search finds it, at place 1.
    Hybrid gets its points from meaning search alone: place 1.
"""

import json

import made_up
import pytest

from schemesearch import evaluate as ev
from schemesearch.embed import SETTINGS


@pytest.fixture(scope="module")
def folders(tmp_path_factory):
    folders = made_up.project(tmp_path_factory.mktemp("project"))
    made_up.add_passage_vectors(folders)
    made_up.add_questions(folders, "dev")
    made_up.add_questions(folders, "test")
    return folders


@pytest.fixture(scope="module")
def dev(folders):
    return ev.evaluate(folders, "dev", SETTINGS[0])


def values(methods, measure="mrr@10"):
    return {method: numbers[measure][0] for method, numbers in methods.items()}


def test_places_by_hand(dev):
    places = {m: [q["methods"][m]["place"] for q in dev["by_question"]] for m in ev.METHODS}
    assert places == {
        "title": [None, 1, None],
        "bm25": [1, 1, None],
        "meaning": [1, 2, 1],
        "hybrid": [1, 1, 1],
    }


def test_the_top_holds_documents_with_scores_best_first(dev):
    second = dev["by_question"][1]
    assert second["methods"]["meaning"]["top"] == [
        ["official-1", 0.96],
        ["wiki-2", 0.8],
        ["wiki-1", 0.6],
        ["official-2", 0.0],
    ]
    assert [i for i, _ in second["methods"]["bm25"]["top"]] == ["wiki-2", "wiki-1", "official-1"]
    assert second["right"] == ["wiki-2"]
    assert dev["by_question"][0]["right"] == ["official-1", "wiki-1"]


def test_averages_by_hand(dev):
    # Title 1/3. BM25 2/3. Meaning (1 + 1/2 + 1) / 3 = 5/6. Hybrid 1.
    assert values(dev["methods"]) == {
        "title": 0.333333,
        "bm25": 0.666667,
        "meaning": 0.833333,
        "hybrid": 1.0,
    }
    assert values(dev["methods"], "recall@1")["meaning"] == 0.666667
    assert dev["methods"]["hybrid"]["mrr@10"] == [1.0, 1.0, 1.0]


def test_the_three_differences_by_hand_and_no_claim_on_dev(dev):
    # Meaning minus BM25: (0 - 1/2 + 1) / 3. Hybrid minus BM25: 1/3. Hybrid minus meaning: 1/2 / 3.
    found = {(r["first"], r["second"]): r["difference"]["mrr@10"] for r in dev["differences"]}
    assert {pair: numbers[0] for pair, numbers in found.items()} == {
        ("meaning", "bm25"): 0.166667,
        ("hybrid", "bm25"): 0.333333,
        ("hybrid", "meaning"): 0.166667,
    }
    assert found[("hybrid", "bm25")][1:] == [0.0, 1.0]
    assert not any("claim" in row for row in dev["differences"])


def test_one_source_alone_is_a_collection_of_its_own(dev):
    wikipedia, official = dev["by_source_alone"]["wikipedia"], dev["by_source_alone"]["official"]
    assert wikipedia["questions"] == 2 and official["questions"] == 2
    # Without official-1, meaning search finds the boat at place 1 and not at place 2.
    assert values(wikipedia["methods"])["meaning"] == 1.0
    # Questions 1 and 3 on the official pages: BM25 finds official-1 by "postmen", and misses 3.
    assert values(official["methods"])["bm25"] == 0.5
    # Meaning search still has the right vector for each official page, and finds both.
    assert values(official["methods"])["meaning"] == 1.0


def test_one_source_alone_gets_nothing_from_the_other_source(folders, monkeypatch):
    calls = []
    search_all = ev.search_all

    def remember(documents, passages, vectors, questions, question_vectors):
        ids = {d["doc_id"] for d in documents}, {p.doc_id for p in passages}
        calls.append((*ids, [q["id"] for q in questions]))
        return search_all(documents, passages, vectors, questions, question_vectors)

    monkeypatch.setattr(ev, "search_all", remember)
    ev.evaluate(folders, "dev", SETTINGS[0])
    wikipedia, official = {"wiki-1", "wiki-2"}, {"official-1", "official-2"}
    assert calls == [
        (wikipedia | official, wikipedia | official, ["q001", "q002", "q003"]),
        (wikipedia, wikipedia, ["q001", "q002"]),
        (official, official, ["q001", "q003"]),
    ]


def test_the_file_holds_only_the_top_of_each_ranking(folders, monkeypatch):
    assert ev.TOP == 10
    monkeypatch.setattr(ev, "TOP", 2)
    result = ev.evaluate(folders, "dev", SETTINGS[0])
    assert len(result["by_question"][1]["methods"]["meaning"]["top"]) == 2


def test_languages_and_the_source_of_the_first_right_document(dev):
    assert dev["by_language"]["en"]["questions"] == 2
    assert values(dev["by_language"]["hinglish"]["methods"])["bm25"] == 0.0
    shares = dev["first_right_document_is"]
    assert {k: v[0] for k, v in shares["bm25"].items()} == {
        "wikipedia": 0.666667,
        "official": 0.0,
        "not in the top 10": 0.333333,
    }
    assert shares["meaning"]["official"][0] == 0.333333


def test_only_the_three_differences_carry_a_claim_and_only_on_the_test(folders):
    result = ev.evaluate(folders, "test", SETTINGS[0])
    assert [(row["first"], row["second"]) for row in result["differences"]] == list(ev.PAIRS)
    # Three questions are far too few: every range includes 0.
    assert all("cannot tell them apart" in row["claim"] for row in result["differences"])
    assert json.dumps(result).count('"claim"') == 3


@pytest.mark.parametrize(
    ("low", "high", "sentence"),
    [
        (0.01, 0.2, "Hybrid search is better than BM25."),
        (-0.2, -0.01, "BM25 is better than Hybrid search."),
        (-0.1, 0.2, "Hybrid search and BM25: this test cannot tell them apart."),
        (0.0, 0.2, "Hybrid search and BM25: this test cannot tell them apart."),
        (-0.2, 0.0, "Hybrid search and BM25: this test cannot tell them apart."),
    ],
)
def test_the_claim_rule(low, high, sentence):
    row = {"first": "hybrid", "second": "bm25", "difference": {"mrr@10": [0.05, low, high]}}
    assert ev.claim(row) == sentence


def result_of(words, with_title, bm25, meaning):
    name = ev.name_of(words, with_title)
    return {
        "setting": {"name": name, "words": words, "with_title": with_title},
        "methods": {"bm25": {"mrr@10": [bm25]}, "meaning": {"mrr@10": [meaning]}},
    }


def test_the_choice_is_the_highest_average_then_shorter_then_without_title():
    a, b = result_of(150, True, 0.5, 0.5), result_of(300, False, 0.3, 0.8)
    assert ev.choose([a, b])["chosen"] == "passages_300"
    c = result_of(300, False, 0.4, 0.6)
    assert ev.choose([c, a])["chosen"] == "passages_150_title"
    d = result_of(150, False, 0.6, 0.4)
    assert ev.choose([c, a, d])["chosen"] == "passages_150"


def test_tables_cut_a_value_off_and_only_widen_a_range():
    assert ev.cell([0.6669, 0.4009, 0.8001]) == "0.666 (0.400 to 0.801)"
    assert ev.cell([-0.0456, -0.1231, 0.0]) == "-0.045 (-0.124 to 0.000)"
    assert ev.three(-0.0004) == "0.000"


def test_the_tables_show_claims_for_the_test_and_none_for_dev(folders, dev):
    assert "Claim" not in ev.tables(dev) and "better" not in ev.tables(dev)
    table = ev.tables(ev.evaluate(folders, "test", SETTINGS[0]))
    assert "| Hybrid search minus BM25 | 0.333 (0.000 to 1.000) |" in table
    assert "| Meaning search | 0.666 (" in table
