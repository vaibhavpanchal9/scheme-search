"""How far a number could move with other questions (docs/decisions.md, 2027-01-01 (11), choice 6).

We have 70 test questions, not all the questions that people could ask. So we draw 70 from our own
70, with replacement: some come twice, some not at all. We do this 10,000 times and look at how much
the average moves. The range holds the middle 95% of these averages.
"""

from functools import lru_cache

import numpy as np

DRAWS = 10_000
SEED = 20270101
EDGES = (2.5, 97.5)


@lru_cache
def draws(questions):
    """10,000 rows of question numbers. The fixed seed gives every method the same rows."""
    rows = np.random.default_rng(SEED).integers(0, questions, size=(DRAWS, questions))
    rows.flags.writeable = False  # kept for the next method, so nobody may change it
    return rows


def interval(values, rows=None):
    """The 95% range of the average of these values, one value for each question."""
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or not len(values):
        raise ValueError("one value for each question is needed")
    means = values[draws(len(values)) if rows is None else np.asarray(rows)].mean(axis=1)
    # Without the rounding, a sum that should be 0 can end as 0.00000000000000001, and the claim
    # rule asks whether the range includes 0.
    low, high = np.percentile(means.round(12), EDGES)
    return float(low), float(high)


def interval_of_difference(a, b, rows=None):
    """The 95% range of "a minus b". Both lists hold the same questions in the same order."""
    if len(a) != len(b):
        raise ValueError("the two methods must have answered the same questions")
    return interval(np.subtract(a, b, dtype=float), rows)
