"""A small made-up project in a folder of its own: four documents, three schemes, three questions.

The vectors are chosen by hand. The first number means rain, the second boats, the third learning.
"""

import functools
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from schemesearch import dense, evaluate, guard
from schemesearch.chunk import cut
from schemesearch.corpus import load
from schemesearch.embed import SETTINGS, for_passage, for_question, name_of
from schemesearch.folders import Folders
from schemesearch.questions import QUESTION_COLUMNS

DOCUMENTS = {
    "wiki.jsonl": [
        ("wiki-1", "wikipedia", "Umbrella Help", "Free umbrellas for postmen."),
        ("wiki-2", "wikipedia", "Boat Loan", "Money for a boat. Fishers pay it back."),
    ],
    "official.jsonl": [
        ("official-1", "official", "Rain Gear", "Postmen get a coat and an umbrella."),
        ("official-2", "official", "Night School", "Adults learn to read after work."),
    ],
}
SCHEMES = [
    ("umbrella", "wiki-1"),
    ("umbrella", "official-1"),
    ("boat", "wiki-2"),
    ("school", "official-2"),
]
PASSAGE_VECTORS = [[1, 0, 0], [0, 1, 0], [0.8, 0.6, 0], [0, 0, 1]]
QUESTIONS = [
    ("q001", "who gives postmen free umbrellas", "en", "umbrella", ""),
    ("q002", "can a fisherman borrow for his boat", "en", "boat", "kept: boat"),
    ("q003", "bade log raat ko padhna seekh sakte hain", "hinglish", "school", "reworded"),
]
QUESTION_VECTORS = [[1, 0, 0], [0.6, 0.8, 0], [0, 0, 1]]


def git(folders, *command):
    who = ["-c", "user.name=Nobody", "-c", "user.email=nobody@example.org"]
    subprocess.run(
        ["git", "-C", str(folders.root), *who, *command], check=True, capture_output=True
    )


def commit(folders, message="x"):
    git(folders, "add", "-A")
    git(folders, "commit", "-q", "-m", message)


def write_table(path, columns, rows):
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join("\t".join(row) + "\n" for row in [columns, *rows]), encoding="utf-8")


def project(root):
    """Documents, schemes and the order. No questions yet, and everything is committed."""
    folders = Folders(root)
    folders.data.mkdir()
    for name, rows in DOCUMENTS.items():
        keys = ("doc_id", "source", "title", "text")
        lines = [{**dict(zip(keys, r, strict=True)), "url": f"https://e.org/{r[0]}"} for r in rows]
        (folders.data / name).write_text("".join(json.dumps(line) + "\n" for line in lines))
    write_table(folders.schemes, ("scheme_id", "doc_id"), SCHEMES)
    folders.questions.mkdir()
    folders.order.write_text(
        "# The order\n\n"
        "1. `umbrella` Umbrella Help\n2. `boat` Boat Loan\n3. `school` Night School\n"
    )
    (folders.root / "docs").mkdir()
    (folders.root / "docs" / "decisions.md").write_text("# Decisions\n")
    git(folders, "init", "-q")
    commit(folders)
    return folders


def add_questions(folders, part):
    write_table(folders.part(part), QUESTION_COLUMNS, QUESTIONS)
    texts = [for_question(q[1]) for q in QUESTIONS]
    dense.save(f"questions_{part}", texts, QUESTION_VECTORS, {}, folders.artifacts)


def add_passage_vectors(folders):
    for limit, with_title in SETTINGS:
        texts = [for_passage(p) for p in cut(load(folders.data), limit, with_title)]
        dense.save(name_of(limit, with_title), texts, PASSAGE_VECTORS, {}, folders.artifacts)


def add_to_log(folders, text):
    with (folders.root / "docs" / "decisions.md").open("a") as file:
        file.write(text)


def entry(folders, sha=None, setting=None, heading="Before the test is scored"):
    sha = sha or guard.sha256(folders.part("test"))
    setting = setting or json.loads((folders.results / "dev_choice.json").read_text())["chosen"]
    return f"\n## 2: {heading}\n\n- test.tsv: `{sha}`\n- chosen setting: `{setting}`\n\n## 3: x\n"


def scored(root):
    """The project as it is after the test: dev and test are scored, by the rules."""
    shutil.copytree(Path(scored_once().name), root, dirs_exist_ok=True)
    return Folders(root)


@functools.cache
def scored_once():
    """Made one time for all tests. Each test gets a copy, and the folder goes when Python ends."""
    place = tempfile.TemporaryDirectory()
    folders = project(place.name)
    add_passage_vectors(folders)
    add_questions(folders, "dev")
    add_to_log(folders, f"\n## 1: dev.tsv {guard.sha256(folders.part('dev'))}\n")
    commit(folders)
    evaluate.score_dev(folders)
    add_questions(folders, "test")
    add_to_log(folders, entry(folders))
    commit(folders)
    evaluate.score_test(folders)
    commit(folders)
    return place
