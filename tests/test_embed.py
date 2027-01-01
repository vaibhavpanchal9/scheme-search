"""What goes into the model and what is pinned, tested with a made-up model."""

import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from schemesearch import dense, embed
from schemesearch.chunk import Passage, cut

ROOT = Path(embed.__file__).resolve().parent.parent


class MadeUpModel:
    """Takes the texts as the real model does, and remembers what it was given."""

    def encode(self, texts, **options):
        self.texts, self.options = texts, options
        return np.ones((len(texts), 1))


def test_the_prefixes_and_the_title_after_the_prefix():
    document = {"doc_id": "d", "title": "Old Age Pension", "text": "Money every month."}
    (with_title,), (without,) = cut([document], 150, True), cut([document], 150, False)
    assert embed.for_question("who pays?") == "query: who pays?"
    assert embed.for_passage(with_title) == "passage: Old Age Pension\nMoney every month."
    assert embed.for_passage(without) == "passage: Money every month."


def test_a_text_without_its_prefix_never_reaches_the_model():
    with pytest.raises(ValueError, match="1 texts have no prefix"):
        embed.embed(MadeUpModel(), ["query: a", "b"])


def test_the_model_is_asked_for_vectors_of_length_1():
    model = MadeUpModel()
    embed.embed(model, ["query: a", "passage: b"])
    assert model.texts == ["query: a", "passage: b"]
    assert model.options["normalize_embeddings"] is True


def test_the_four_settings_have_names_of_their_own():
    assert [embed.name_of(*setting) for setting in embed.SETTINGS] == [
        "passages_150",
        "passages_150_title",
        "passages_300",
        "passages_300_title",
    ]


def test_the_vectors_of_all_four_settings_are_saved_with_their_texts(tmp_path, monkeypatch):
    monkeypatch.setattr(embed, "made_with", lambda: {"model": "made-up"})
    documents = [{"doc_id": "d", "title": "Title", "text": "One two. " * 100}]  # 200 words
    embed.save_passage_vectors(MadeUpModel(), documents, tmp_path)
    saved = dense.read_list(tmp_path)
    assert {name: entry["rows"] for name, entry in saved.items()} == {
        "passages_150": 2,
        "passages_150_title": 2,
        "passages_300": 1,
        "passages_300_title": 1,
    }
    with_title = [embed.for_passage(p) for p in cut(documents, 150, True)]
    assert len(dense.load("passages_150_title", with_title, tmp_path)) == 2
    with pytest.raises(ValueError, match="other texts"):
        dense.load("passages_150", with_title, tmp_path)


def test_counting_what_is_too_long():
    texts = ["a" * 512, "a" * 513, "a" * 600, "a"]  # here one letter is one token
    assert embed.count_too_long(texts, len) == (2, 600)


def test_the_lengths_are_counted_with_prefix_and_title():
    documents = [{"doc_id": "d", "title": "T" * 10, "text": "one two"}]
    rows = embed.lengths(documents, len)
    assert rows[0] == ("passages_150", 1, 0, len("passage: one two"))
    assert rows[1] == ("passages_150_title", 1, 0, len("passage: " + "T" * 10 + "\none two"))


def test_the_revision_is_pinned_and_the_same_in_the_log():
    assert re.fullmatch(r"[0-9a-f]{40}", embed.REVISION)
    log = (ROOT / "docs" / "decisions.md").read_text(encoding="utf-8")
    assert embed.REVISION in log and embed.MODEL in log


def test_the_code_loads_without_the_packages_of_the_model():
    """CI does not install them. Here they are hidden, so that the test says the same on the Mac."""
    hidden = ("torch", "transformers", "sentence_transformers", "huggingface_hub", "tokenizers")
    code = (
        f"import sys; sys.modules.update(dict.fromkeys({hidden!r}))\n"
        "import schemesearch.embed, schemesearch.dense, schemesearch.cli"
    )
    subprocess.run([sys.executable, "-c", code], cwd=ROOT, check=True)
    assert "torch" not in (ROOT / "requirements.txt").read_text()
    assert "torch" not in (ROOT / "requirements-dev.txt").read_text()


def test_a_passage_is_read_by_the_model_as_it_is_searched():
    assert embed.for_passage(Passage("d", "shown", "searched")) == "passage: searched"
