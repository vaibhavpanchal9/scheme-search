"""The saved vectors in artifacts/ belong to the frozen passages. No model is needed for this."""

import numpy as np
import pytest

from schemesearch import corpus, dense, embed
from schemesearch.chunk import SETTINGS, cut, name_of
from schemesearch.folders import Folders
from schemesearch.questions import read_questions, read_schemes


@pytest.mark.parametrize(("limit", "with_title"), SETTINGS)
def test_the_vectors_are_unchanged_and_made_from_the_frozen_passages(limit, with_title):
    passages = cut(corpus.load(), limit, with_title)
    # load() compares the sha256 of the file and of the texts, and stops if one is different.
    vectors = dense.load(name_of(limit, with_title), [embed.for_passage(p) for p in passages])
    assert vectors.shape == (len(passages), 384) and vectors.dtype == np.float32
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)


def test_the_vectors_of_the_dev_questions_are_made_from_the_frozen_questions():
    folders = Folders()
    questions = read_questions(folders.part("dev"), read_schemes(folders.schemes))
    texts = [embed.for_question(q["question"]) for q in questions]
    vectors = dense.load("questions_dev", texts)
    assert vectors.shape == (30, 384) and vectors.dtype == np.float32
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)


def test_all_vectors_come_from_the_pinned_model():
    entries = dense.read_list(dense.ARTIFACTS)
    assert {name_of(*setting) for setting in SETTINGS} <= set(entries)
    made = {(e["model"], e["revision"], e["torch"], e["transformers"]) for e in entries.values()}
    assert made == {(embed.MODEL, embed.REVISION, "2.16.0", "5.27.1")}
