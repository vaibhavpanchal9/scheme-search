"""The guard: dev only after its freeze, the test once and only after the log entry."""

import made_up
import pytest
from made_up import entry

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


# --- A result that may be shown (log entry 36) ----------------------------------------------------


def not_real(folders, why):
    with pytest.raises(guard.NotAllowed, match=why):
        guard.real_result(folders)


def test_the_result_of_the_rules_may_be_shown(tmp_path):
    assert guard.real_result(made_up.scored(tmp_path))["part"] == "test"


def test_before_the_test_there_is_nothing_to_show(folders):
    made_up.add_to_log(folders, entry(folders))
    made_up.commit(folders)
    not_real(folders, "the test questions are not scored")


@pytest.mark.parametrize(
    ("old", "new", "why"),
    [
        ('"part": "test"', '"made_up": true,\n "part": "test"', "is made up"),
        ('"part": "test"', '"part": "dev"', "is not a result of test"),
        ("questions/test.tsv", "questions/other.tsv", "is not a result of test"),
        ('"name": "passages_150"', '"name": "passages_300"', "another setting than passages_150"),
    ],
)
def test_a_changed_result_is_refused(tmp_path, old, new, why):
    folders = made_up.scored(tmp_path)
    path = folders.results / "test.json"
    assert path.read_text().count(old) == 1
    path.write_text(path.read_text().replace(old, new))
    not_real(folders, why)


@pytest.mark.parametrize(
    "name", ["data/wiki.jsonl", "questions/test.tsv", "artifacts/questions_test.npy"]
)
def test_a_result_that_was_made_from_other_files_is_refused(tmp_path, name):
    folders = made_up.scored(tmp_path)
    with (folders.root / name).open("ab") as file:
        file.write(b"\n")
    not_real(folders, f"made from another {name}")
    (folders.root / name).unlink()
    not_real(folders, f"made from another {name}")


def test_a_result_without_the_committed_rules_is_refused(tmp_path):
    folders = made_up.scored(tmp_path)
    log = folders.root / "docs" / "decisions.md"
    log.write_text(log.read_text().replace("Before the test is scored", "Something"))
    assert guard.real_result(folders)  # what counts is the last commit
    made_up.commit(folders)
    not_real(folders, "no entry")
