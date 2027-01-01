"""Keyword search: BM25, written for this project (docs/decisions.md, 2027-01-01 (11), choice 3).

A passage scores high if it has many of the question's words, if those words are rare in the whole
collection, and if the passage is short. Three ideas, one formula:

    idf                  a rare word says more than a word that is everywhere
    tf                   a word that is there twice counts more, but not twice as much (K1)
    length / average     in a long passage a word is there more easily, so it counts less (B)
"""

from collections import Counter
from math import log

from schemesearch.ranking import rank
from schemesearch.text import words

K1 = 1.2
B = 0.75
DECIMALS = 6  # so that equal scores are equal on every computer (log entry 18)


class BM25:
    def __init__(self, texts):
        """texts: pairs of a doc_id and a passage. Passage n is the n-th pair."""
        self.doc_ids = []
        self.lengths = []
        self.found_in = {}  # for each word: the passages that have it, and how often
        for number, (doc_id, text) in enumerate(texts):
            counts = Counter(words(text))
            self.doc_ids.append(doc_id)
            self.lengths.append(counts.total())
            for word, tf in counts.items():
                self.found_in.setdefault(word, []).append((number, tf))
        self.average = sum(self.lengths) / len(self.lengths)

    def idf(self, word):
        n = len(self.found_in.get(word, ()))
        return log(1 + (len(self.lengths) - n + 0.5) / (n + 0.5))

    def scores(self, question):
        """The score of every passage that shares a word with the question."""
        scores = {}
        for word in dict.fromkeys(words(question)):  # each different word once, in their order
            idf = self.idf(word)
            for number, tf in self.found_in.get(word, ()):
                slowed = K1 * (1 - B + B * self.lengths[number] / self.average)
                gain = idf * tf * (K1 + 1) / (tf + slowed)
                scores[number] = scores.get(number, 0.0) + gain
        return {number: round(score, DECIMALS) for number, score in scores.items()}

    def rank(self, question):
        return rank(self.doc_ids, self.scores(question))


def passage_search(passages):
    return BM25((p.doc_id, p.searched) for p in passages)


def title_search(documents):
    """The simple baseline: the same formula, and all it may read are the titles."""
    return BM25((d["doc_id"], d["title"]) for d in documents)
