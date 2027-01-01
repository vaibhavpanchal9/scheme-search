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
