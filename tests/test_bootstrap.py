"""The bootstrap, with a few draws worked by hand and with the real 10,000."""

import numpy as np
import pytest

from schemesearch import bootstrap as bs


def test_five_draws_by_hand():
    # Two questions with the values 0 and 1. The five draws have the averages 0, 1/2, 1/2, 1, 1.
    # 2.5% of the way from the first to the last of five values is step 0.1: 0 + 0.1 * 1/2 = 0.05.
    # 97.5% is step 3.9, between the fourth and the fifth value, and both are 1.
    rows = [[0, 0], [0, 1], [1, 0], [1, 1], [1, 1]]
    assert bs.interval([0, 1], rows) == pytest.approx((0.05, 1.0))


def test_the_draws_are_10000_rows_with_replacement_and_always_the_same():
    rows = bs.draws(70)
    assert rows.shape == (10_000, 70)
    assert rows.min() == 0 and rows.max() == 69
    assert any(len(set(row)) < 70 for row in rows[:5])  # some question comes twice
    bs.draws.cache_clear()  # draws() remembers its rows. Now it has to draw them again.
    assert np.array_equal(rows, bs.draws(70))


def test_the_range_of_a_share_is_as_wide_as_the_textbook_says():
    # 50 of 100 questions right: the standard error is 0.05, so the range is about 0.40 to 0.60.
    low, high = bs.interval([0, 1] * 50)
    assert low == pytest.approx(0.40, abs=0.011) and high == pytest.approx(0.60, abs=0.011)


def test_values_that_are_all_the_same_have_no_range():
    assert bs.interval([0.25] * 30) == (0.25, 0.25)


def test_a_difference_uses_the_same_draws_for_both_methods():
    # Method a is better by exactly 0.1 on every question. With draws of their own for each method
    # the range would be wide. With the same draws it is exactly 0.1.
    b = list(np.linspace(0, 0.9, 30))
    assert bs.interval_of_difference([x + 0.1 for x in b], b) == pytest.approx((0.1, 0.1))


def test_two_methods_that_are_equally_good_have_a_range_that_includes_0():
    a, b = [1, 1 / 3, 0, 1 / 7] * 10, [1 / 3, 1, 1 / 7, 0] * 10
    low, high = bs.interval_of_difference(a, b)
    assert low < 0 < high
    assert bs.interval_of_difference(a, a) == (0, 0)


def test_lists_of_different_length_or_without_questions_are_refused():
    with pytest.raises(ValueError, match="same questions"):
        bs.interval_of_difference([1, 0], [1])
    with pytest.raises(ValueError, match="one value"):
        bs.interval([])
