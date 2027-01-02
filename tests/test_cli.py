"""The command line search, on two made-up documents."""

import json

import pytest

from schemesearch import cli
from schemesearch.chunk import SETTINGS, name_of
from schemesearch.cli import main
from schemesearch.folders import Folders


@pytest.fixture
def folder(tmp_path):
    def line(number, source, title, text):
        document = {"doc_id": f"{source}-{number}", "source": source, "title": title, "text": text}
        return json.dumps({**document, "url": f"https://example.org/{number}"}) + "\n"

    (tmp_path / "wiki.jsonl").write_text(
        line(1, "wikipedia", "Umbrella Help", "It gives umbrellas.\nFarmers get two.")
    )
    (tmp_path / "official.jsonl").write_text(
        line(2, "official", "Farmer Pension", "Money every month. " + "More words here. " * 60)
    )
    return tmp_path


def test_it_searches_both_sources_and_shows_title_source_link_and_passage(folder, capsys):
    main(["money for farmers"], folder)
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("1. ") and out[3].startswith("2. ")
    assert {out[0][3:16], out[3][3:16]} == {"Umbrella Help", "Farmer Pensio"}
    assert "https://example.org/1" in "".join(out) and "https://example.org/2" in "".join(out)
    assert any(line.endswith("...") for line in out)  # the long passage is shown in part


def test_title_search_top_and_added_title(folder, capsys):
    main(["pension", "--method", "title"], folder)
    assert capsys.readouterr().out.startswith("1. Farmer Pension  (official, score ")
    main(["pension", "--no-with-title"], folder)
    assert capsys.readouterr().out == "No document shares a word with this question.\n"
    for added in (["pension"], ["pension", "--with-title"]):
        main(added, folder)
        assert capsys.readouterr().out.startswith("1. Farmer Pension")
    main(["money for farmers", "--top", "1"], folder)
    assert "2. " not in capsys.readouterr().out


def test_the_default_is_the_chosen_setting_and_the_others_can_be_asked_for(folder, monkeypatch):
    used = []
    monkeypatch.setattr(
        cli, "search", lambda documents, question, method, *setting: used.append(setting) or []
    )
    main(["a question"], folder)
    choice = json.loads((Folders().results / "dev_choice.json").read_text(encoding="utf-8"))
    assert [name_of(*setting) for setting in used] == [choice["chosen"]]

    used.clear()
    for words, with_title in SETTINGS:
        title = "--with-title" if with_title else "--no-with-title"
        main(["a question", "--words", str(words), title], folder)
    assert used == SETTINGS
