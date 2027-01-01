"""BM25 against an example worked by hand, and against a slow second version of the formula."""

import math
import random

import pytest

from schemesearch.bm25 import BM25, title_search
from schemesearch.text import words

# Three passages with 4, 2 and 6 words, so the average length is 4.
TEXTS = [
    ("doc-a", "Pension for old farmers"),
    ("doc-a", "Farmers, farmers"),
    ("doc-b", "Loan for farmers and for women"),
]

# By hand, with N = 3 passages:
#   pension is in 1 passage:  idf = ln(1 + 2.5 / 1.5) = ln(8/3) = 0.980829
#   for is in 2:              idf = ln(1 + 1.5 / 2.5) = ln(8/5) = 0.470004
#   farmers is in 3:          idf = ln(1 + 0.5 / 3.5) = ln(8/7) = 0.133531
#   k1 * (1 - b + b * length / 4) is 1.2 for 4 words, 0.75 for 2 words, 1.65 for 6 words.
#
# The question is "pension for farmers".
#   Passage 0: each word once, so each counts idf * 2.2 / (1 + 1.2) = idf.
#              0.980829 + 0.470004 + 0.133531                          = 1.584364
#   Passage 1: farmers twice: 0.133531 * 4.4 / (2 + 0.75)              = 0.213650
#   Passage 2: for twice:     0.470004 * 4.4 / (2 + 1.65)              = 0.566580
#              farmers once:  0.133531 * 2.2 / (1 + 1.65)              = 0.110856
#                                                                  sum = 0.677436
BY_HAND = {0: 1.584364, 1: 0.213650, 2: 0.677436}


def test_idf_by_hand():
    index = BM25(TEXTS)
    assert index.idf("pension") == pytest.approx(0.980829, abs=1e-6)
    assert index.idf("for") == pytest.approx(0.470004, abs=1e-6)
    assert index.idf("farmers") == pytest.approx(0.133531, abs=1e-6)


def test_scores_by_hand():
    assert BM25(TEXTS).scores("pension for farmers") == pytest.approx(BY_HAND, abs=1e-6)


def test_a_word_that_comes_twice_in_the_question_counts_once():
    index = BM25(TEXTS)
    assert index.scores("Farmers! Pension for farmers, farmers") == pytest.approx(
        index.scores("farmers pension for")
    )


def test_a_document_gets_the_score_of_its_best_passage_and_not_the_sum():
    ranking = BM25(TEXTS).rank("pension for farmers")
    assert [(hit.doc_id, hit.passage) for hit in ranking] == [("doc-a", 0), ("doc-b", 2)]
    assert [hit.score for hit in ranking] == pytest.approx([1.584364, 0.677436], abs=1e-6)


def test_a_document_that_shares_no_word_is_not_ranked():
    index = BM25(TEXTS)
    assert [hit.doc_id for hit in index.rank("a loan")] == ["doc-b"]
    assert index.rank("umbrella") == [] and index.rank("") == []


def test_ties_go_by_doc_id_and_not_by_the_order_of_the_file():
    index = BM25([("doc-c", "Rice"), ("doc-a", "Rice"), ("doc-b", "Rice")])
    assert [hit.doc_id for hit in index.rank("rice")] == ["doc-a", "doc-b", "doc-c"]


def test_title_search_reads_nothing_but_the_titles():
    index = title_search(
        [
            {"doc_id": "1", "title": "Farmer Pension", "text": "umbrella"},
            {"doc_id": "2", "title": "Umbrella Help", "text": "pension"},
        ]
    )
    assert [hit.doc_id for hit in index.rank("umbrella")] == ["2"]


def slow_bm25(texts, question, number):
    """The formula once more, word by word from the log entry, without any index."""
    passages = [words(text) for _, text in texts]
    mine, average = passages[number], sum(map(len, passages)) / len(passages)
    score = 0
    for word in set(words(question)):
        n = sum(word in p for p in passages)
        tf = mine.count(word)
        idf = math.log(1 + (len(passages) - n + 0.5) / (n + 0.5))
        score += idf * tf * (1.2 + 1) / (tf + 1.2 * (1 - 0.75 + 0.75 * len(mine) / average))
    return score


def test_it_agrees_with_the_slow_version_on_random_texts():
    dice = random.Random(7)
    vocabulary = [f"w{n}" for n in range(30)]
    texts = [
        (f"d{n % 20:02}", " ".join(dice.choices(vocabulary, k=dice.randint(1, 40))))
        for n in range(60)
    ]
    index = BM25(texts)
    for _ in range(20):
        question = " ".join(dice.choices(vocabulary, k=5))
        slow = {n: slow_bm25(texts, question, n) for n in range(60)}
        assert index.scores(question) == pytest.approx({n: s for n, s in slow.items() if s > 0})


def test_a_true_tie_goes_by_doc_id_although_the_sums_differ_in_the_last_digit():
    # "one" and "four" are equally rare, and "a" and "b" are equally long. So both score the same.
    rest = ["four two five one", "two three five four", "two one five three", "three one", "four"]
    rest += ["two three four five", "one"]
    texts = [("a", "two three four"), ("b", "one two three")]
    search = BM25([*texts, *((f"z{n}", text) for n, text in enumerate(rest))])
    assert search.idf("one") == search.idf("four")
    hits = search.rank("one two three four")
    assert [hit.doc_id for hit in hits][:2] == ["a", "b"]
    assert hits[0].score == hits[1].score
