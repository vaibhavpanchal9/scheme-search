"""The measures, on four questions worked by hand."""

import pytest

from schemesearch.metrics import averages, by_question, place


def test_the_place_of_the_first_right_document():
    ranking = [f"d{n}" for n in range(1, 13)]  # d1 to d12
    assert place(ranking, {"d1"}) == 1
    assert place(ranking, {"d7", "d3"}) == 3  # two right documents: the first one counts
    assert place(ranking, {"d10"}) == 10
    assert place(ranking, {"d11"}) is None  # outside the top 10
    assert place([], {"d1"}) is None


def test_averages_by_hand():
    # Four questions: found at place 1, at place 3, not found, at place 7.
    # Recall@1 = 1/4. Recall@5 = 2/4. Recall@10 = 3/4. MRR = (1 + 1/3 + 0 + 1/7) / 4 = 31/84.
    assert averages([1, 3, None, 7]) == pytest.approx(
        {"recall@1": 0.25, "recall@5": 0.5, "recall@10": 0.75, "mrr@10": 31 / 84}
    )


def test_the_edges_of_recall():
    values = by_question([5, 6, 10])
    assert values["recall@5"] == [1, 0, 0]
    assert values["recall@10"] == [1, 1, 1]
