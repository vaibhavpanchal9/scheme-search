"""Reciprocal rank fusion, worked by hand."""

import pytest

from schemesearch.hybrid import fuse


def test_points_by_hand():
    # a: 1/61 + 1/62 = 0.032522    c: 1/63 + 1/61 = 0.032266
    # b: 1/62        = 0.016129    d: 1/63        = 0.015873
    fused = fuse(["a", "b", "c"], ["c", "a", "d"])
    assert [doc_id for doc_id, _ in fused] == ["a", "c", "b", "d"]
    assert [points for _, points in fused] == pytest.approx(
        [0.032522, 0.032266, 0.016129, 0.015873], abs=1e-6
    )


def test_ties_go_by_doc_id():
    assert [doc_id for doc_id, _ in fuse(["b", "a"], ["a", "b"])] == ["a", "b"]


def test_a_document_that_only_one_method_ranks_gets_nothing_from_the_other():
    assert fuse([], ["x"]) == [("x", 1 / 61)]


def test_a_true_tie_from_different_places_goes_by_doc_id():
    # 1/63 + 1/140 and 1/84 + 1/90 are both exactly 29/1260. As floats they differ.
    assert 1 / 63 + 1 / 140 != 1 / 84 + 1 / 90
    for first, second in (("a", "b"), ("b", "a")):
        one, two = [f"x{n}" for n in range(80)], [f"y{n}" for n in range(80)]
        one[2], two[79] = first, first
        one[23], two[29] = second, second
        order = [doc_id for doc_id, _ in fuse(one, two)]
        assert order.index("a") + 1 == order.index("b")
