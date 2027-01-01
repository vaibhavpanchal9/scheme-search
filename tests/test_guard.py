"""The guard: dev only after its freeze, the test once and only after the log entry."""

import json

import made_up
import pytest

from schemesearch import embed, guard
from schemesearch import evaluate as ev


@pytest.fixture
def folders(tmp_path):
    """Dev is scored and committed, the test questions are written, and the log says nothing yet."""
    folders = made_up.project(tmp_path)
    made_up.add_passage_vectors(folders)
    made_up.add_questions(folders, "dev")
    made_up.add_to_log(folders, f"\n## 1: dev.tsv {guard.sha256(folders.part('dev'))}\n")
    made_up.commit(folders)
    ev.score_dev(folders)
    made_up.add_questions(folders, "test")
    made_up.commit(folders)
    return folders


def entry(folders, sha=None, setting=None, heading="Before the test is scored"):
    sha = sha or guard.sha256(folders.part("test"))
    setting = setting or json.loads((folders.results / "dev_choice.json").read_text())["chosen"]
    return f"\n## 2: {heading}\n\n- test.tsv: `{sha}`\n- chosen setting: `{setting}`\n\n## 3: x\n"


def refused(folders, why):
    with pytest.raises(guard.NotAllowed, match=why):
        ev.score_test(folders)
    assert not (folders.results / "test.json").exists()


def test_dev_needs_its_sha256_in_the_committed_log(tmp_path):
    folders = made_up.project(tmp_path)
    with pytest.raises(guard.NotAllowed, match="no dev questions"):
        ev.score_dev(folders)
    made_up.add_passage_vectors(folders)
    made_up.add_questions(folders, "dev")
    made_up.add_to_log(folders, guard.sha256(folders.part("dev")))
    with pytest.raises(guard.NotAllowed, match="freeze it first"):  # written, not committed
        ev.score_dev(folders)
    made_up.commit(folders)
    ev.score_dev(folders)
    assert sorted(p.name for p in folders.results.iterdir()) == [
        "dev_choice.json",
        "dev_passages_150.json",
        "dev_passages_150_title.json",
        "dev_passages_300.json",
        "dev_passages_300_title.json",
        "dev_tables.md",
    ]
    with folders.part("dev").open("a") as file:  # a change after the freeze
        file.write("q004\tone more question here\ten\tboat\t\n")
    with pytest.raises(guard.NotAllowed, match="freeze it first"):
        ev.score_dev(folders)


def test_no_entry_or_an_entry_that_is_not_committed(folders):
    refused(folders, "no entry")
    made_up.add_to_log(folders, entry(folders))
    refused(folders, "no entry")
    made_up.git(folders, "add", "-A")  # ready for a commit is not a commit
    refused(folders, "no entry")


def test_without_the_entry_the_test_questions_are_not_even_opened(folders, monkeypatch):
    def opened(path):
        raise AssertionError(f"{path.name} was opened")

    monkeypatch.setattr(guard, "sha256", opened)
    refused(folders, "no entry")


def test_an_entry_about_something_else_does_not_count(folders):
    made_up.add_to_log(folders, entry(folders, heading="Something else"))
    made_up.commit(folders)
    refused(folders, "no entry")


def test_the_entry_must_name_this_test_file(folders):
    made_up.add_to_log(folders, entry(folders, sha="0" * 64))
    made_up.commit(folders)
    refused(folders, "does not name the sha256")


def test_a_question_changed_after_the_entry(folders):
    made_up.add_to_log(folders, entry(folders))
    made_up.commit(folders)
    path = folders.part("test")
    path.write_text(path.read_text().replace("borrow", "lend"))
    refused(folders, "does not name the sha256")


def test_the_entry_must_name_the_setting_that_dev_has_chosen(folders):
    made_up.add_to_log(folders, entry(folders, setting="passages_300_title"))
    made_up.commit(folders)
    refused(folders, "dev has chosen passages_150")


def test_the_entry_must_name_a_setting(folders):
    made_up.add_to_log(folders, entry(folders).replace("chosen setting", "setting"))
    made_up.commit(folders)
    refused(folders, "does not name the chosen setting")


def test_the_test_is_scored_once_and_deleting_the_file_does_not_open_it_again(folders):
    made_up.add_to_log(folders, entry(folders))
    made_up.commit(folders)
    ev.score_test(folders)
    saved = (folders.results / "test.json").read_bytes()
    with pytest.raises(guard.NotAllowed, match="test.json exists"):
        ev.score_test(folders)
    assert (folders.results / "test.json").read_bytes() == saved
    made_up.commit(folders)
    (folders.results / "test.json").unlink()
    refused(folders, "earlier commit")


def test_the_check_repeats_every_number_and_finds_a_changed_one(folders, capsys):
    made_up.add_to_log(folders, entry(folders))
    made_up.commit(folders)
    ev.score_test(folders)
    before = {p.name: p.read_bytes() for p in folders.results.iterdir()}
    assert ev.check(folders) == []
    assert {p.name: p.read_bytes() for p in folders.results.iterdir()} == before
    path = folders.results / "test.json"
    path.write_text(path.read_text().replace("0.833333", "0.933333", 1))
    assert ev.check(folders) == ["test.json"]
    assert "DIFFERENT  results/test.json" in capsys.readouterr().out


class MadeUpModel:
    def encode(self, texts, **options):
        return made_up.QUESTION_VECTORS


def test_the_vectors_of_the_test_questions_wait_for_the_same_guard(folders, monkeypatch):
    def too_early():
        raise AssertionError("the model was loaded before the guard said yes")

    with pytest.raises(guard.NotAllowed, match="no entry"):
        embed.save_question_vectors("test", folders, too_early)
    monkeypatch.setattr(embed, "made_with", dict)
    made_up.add_to_log(folders, entry(folders))
    made_up.commit(folders)
    embed.save_question_vectors("test", folders, MadeUpModel)
    embed.save_question_vectors("dev", folders, MadeUpModel)
