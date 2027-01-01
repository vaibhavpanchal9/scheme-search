"""How good a ranking is (SPEC.md section 7).

Everything starts from one number for each question: the place of the first right document in the
top 10, or None if there is none. MRR@10 is the main number.
"""

TOP = 10


def place(ranking, right):
    """The place of the first right document, counted from 1. Several documents may be right."""
    for number, doc_id in enumerate(ranking[:TOP], start=1):
        if doc_id in right:
            return number
    return None


def by_question(places):
    """For each measure one value per question. The bootstrap draws from these values."""
    values = {f"recall@{k}": [float(p is not None and p <= k) for p in places] for k in (1, 5, 10)}
    values["mrr@10"] = [0.0 if p is None else 1 / p for p in places]
    return values


def averages(places):
    """Recall@k: the share of questions with a right one in the top k. MRR: average 1 / place."""
    return {name: sum(values) / len(values) for name, values in by_question(places).items()}
