"""Both searches together: reciprocal rank fusion (docs/decisions.md, 2027-01-01 (11), choice 5).

The scores of two methods cannot be added: they have different scales. Their places can. Each
ranking gives a document 1 / (60 + place). So a document that both methods put high comes first.
"""

K = 60


def fuse(*rankings):
    """Each ranking is a list of doc_ids, best first. Returns pairs of a doc_id and its points."""
    points = {}
    for ranking in rankings:
        for place, doc_id in enumerate(ranking, start=1):
            points[doc_id] = points.get(doc_id, 0.0) + 1 / (K + place)
    return sorted(points.items(), key=lambda pair: (-pair[1], pair[0]))
