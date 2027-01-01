"""From scored passages to ranked documents (docs/decisions.md, 2027-01-01 (11), choice 4)."""

from typing import NamedTuple


class Hit(NamedTuple):
    doc_id: str
    score: float
    passage: int  # the number of its best passage


def rank(doc_ids, scores):
    """Rank documents by their best passage. Ties go by doc_id.

    doc_ids[n] is the document of passage n. scores holds the score of each passage that has one:
    a document without a scored passage is not ranked.
    """
    best = {}
    for number in sorted(scores):
        doc_id = doc_ids[number]
        if doc_id not in best or scores[number] > best[doc_id].score:
            best[doc_id] = Hit(doc_id, scores[number], number)
    return sorted(best.values(), key=lambda hit: (-hit.score, hit.doc_id))
