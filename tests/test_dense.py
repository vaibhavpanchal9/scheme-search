"""Meaning search on small made-up vectors. No test here needs the model."""

import numpy as np
import pytest

from schemesearch import dense

# Four passages of three documents, as arrows of length 1 in a plane.
DOC_IDS = ["doc-a", "doc-a", "doc-b", "doc-c"]
VECTORS = [[1, 0], [0, 1], [0.6, 0.8], [-1, 0]]


def test_scores_by_hand():
    # The question points to (0.8, 0.6).
    #   passage 0: 0.8 * 1               = 0.8
    #   passage 1: 0.6 * 1               = 0.6
    #   passage 2: 0.8 * 0.6 + 0.6 * 0.8 = 0.96
    #   passage 3: 0.8 * -1              = -0.8
    scores = dense.Dense(DOC_IDS, VECTORS).scores([0.8, 0.6])
    assert scores == {0: 0.8, 1: 0.6, 2: 0.96, 3: -0.8}


def test_every_document_is_ranked_by_its_best_passage():
    ranking = dense.Dense(DOC_IDS, VECTORS).rank([0.8, 0.6])
    assert [(hit.doc_id, hit.score, hit.passage) for hit in ranking] == [
        ("doc-b", 0.96, 2),
        ("doc-a", 0.8, 0),
        ("doc-c", -0.8, 3),
    ]


def test_scores_that_are_the_same_in_6_decimals_are_a_tie_and_go_by_doc_id():
    # doc-b is better by 0.0000001. That is less than two computers may differ by.
    near = dense.Dense(["doc-b", "doc-a"], [[0.5000001, 0], [0.5, 0]])
    assert [hit.doc_id for hit in near.rank([1, 0])] == ["doc-a", "doc-b"]
    # A difference that is seen in 6 decimals counts.
    far = dense.Dense(["doc-b", "doc-a"], [[0.500002, 0], [0.5, 0]])
    assert [hit.doc_id for hit in far.rank([1, 0])] == ["doc-b", "doc-a"]


def test_scores_are_computed_with_64_bit_numbers():
    # In 32 bits, 1 + 0.00000001 is 1, and the small part would be lost before it is made large.
    vectors = np.array([[1, 1, 1e-8]], dtype=np.float32)
    assert dense.Dense(["d"], vectors).scores([1, -1, 1e5])[0] == pytest.approx(0.001)
    assert dense.Dense(["d"], vectors).vectors.dtype == np.float64


def test_the_number_of_passages_and_vectors_must_be_the_same():
    with pytest.raises(ValueError, match="4 passages and 3 vectors"):
        dense.Dense(DOC_IDS, VECTORS[:3])


TEXTS = ["passage: one", "passage: two"]
MADE_WITH = {"model": "made-up", "revision": "1"}


def test_saved_vectors_come_back_as_they_were(tmp_path):
    dense.save("small", TEXTS, [[1, 0], [0.6, 0.8]], MADE_WITH, tmp_path)
    vectors = dense.load("small", TEXTS, tmp_path)
    assert vectors.dtype == np.float32
    assert vectors.tolist() == np.float32([[1, 0], [0.6, 0.8]]).tolist()
    entry = dense.read_list(tmp_path)["small"]
    assert entry["rows"] == 2 and entry["numbers_per_row"] == 2 and entry["model"] == "made-up"


def test_a_second_setting_is_added_to_the_list_and_the_first_one_stays(tmp_path):
    dense.save("small", TEXTS, [[1, 0], [0, 1]], MADE_WITH, tmp_path)
    dense.save("large", TEXTS[:1], [[0, 1]], MADE_WITH, tmp_path)
    assert list(dense.read_list(tmp_path)) == ["large", "small"]
    assert len(dense.load("small", TEXTS, tmp_path)) == 2


def test_vectors_of_other_texts_are_refused(tmp_path):
    dense.save("small", TEXTS, [[1, 0], [0, 1]], MADE_WITH, tmp_path)
    for other in (TEXTS[::-1], ["passage: one", "passage: two!"], TEXTS[:1]):
        with pytest.raises(ValueError, match="other texts"):
            dense.load("small", other, tmp_path)


def test_a_changed_file_and_an_unknown_name_are_refused(tmp_path):
    dense.save("small", TEXTS, [[1, 0], [0, 1]], MADE_WITH, tmp_path)
    np.save(tmp_path / "small.npy", np.float32([[0, 1], [1, 0]]))
    with pytest.raises(ValueError, match="not the file that was saved"):
        dense.load("small", TEXTS, tmp_path)
    with pytest.raises(ValueError, match="no saved vectors"):
        dense.load("large", TEXTS, tmp_path)


def test_only_vectors_of_length_1_and_one_for_each_text_are_saved(tmp_path):
    with pytest.raises(ValueError, match="length 1"):
        dense.save("small", TEXTS, [[1, 0], [1, 1]], MADE_WITH, tmp_path)
    with pytest.raises(ValueError, match="2 texts"):
        dense.save("small", TEXTS, [[1, 0]], MADE_WITH, tmp_path)
    assert list(tmp_path.iterdir()) == []
