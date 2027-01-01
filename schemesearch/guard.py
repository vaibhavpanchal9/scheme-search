"""What must be true before questions are scored (docs/decisions.md, 2027-01-01 (17)).

Dev: the sha256 of dev.tsv stands in the committed log. So the questions were frozen first.
Test: the rules of SPEC.md section 7 stand in the committed log, for exactly this test.tsv and this
setting, and the test was never scored before.
"""

import hashlib
import json
import re
import subprocess

HEADING = "before the test is scored"
SETTING = re.compile(r"chosen setting: `(\w+)`")


class NotAllowed(Exception):
    """A rule of the log is not met. Nothing was scored."""


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(folders, *command):
    return subprocess.run(
        ["git", "-C", str(folders.root), *command],
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def committed_log(folders):
    """The log as it is in the last commit. What is only in the file on the disk does not count."""
    answer = git(folders, "show", "HEAD:./docs/decisions.md")
    if answer.returncode:
        raise NotAllowed("docs/decisions.md is not committed")
    return answer.stdout


def allow_dev(folders):
    path = folders.part("dev")
    if not path.exists():
        raise NotAllowed("there are no dev questions yet")
    if sha256(path) not in committed_log(folders):
        raise NotAllowed("the sha256 of dev.tsv is not in the committed log: freeze it first")


def allow_test(folders):
    """Returns the name of the setting, or stops. Without the entry test.tsv is not even opened."""
    log = committed_log(folders)
    result = folders.results / "test.json"
    if result.exists():
        raise NotAllowed("the test was scored already: results/test.json exists")
    history = git(folders, "log", "--all", "--format=%h", "--", "results/test.json")
    if history.returncode or history.stdout.strip():
        raise NotAllowed("the test was scored already: an earlier commit has results/test.json")

    entries = re.split(r"^## ", log, flags=re.MULTILINE)
    entries = [entry for entry in entries if HEADING in entry.split("\n")[0].lower()]
    if not entries:
        raise NotAllowed(f"the committed log has no entry '{HEADING}' (SPEC.md section 7)")
    entry = entries[-1]  # a correction is a newer entry

    if not folders.part("test").exists():
        raise NotAllowed("there are no test questions yet")
    if sha256(folders.part("test")) not in entry:
        raise NotAllowed("the entry does not name the sha256 of test.tsv as it is now")
    setting = SETTING.search(entry)
    if not setting:
        raise NotAllowed("the entry does not name the chosen setting")
    choice = folders.results / "dev_choice.json"
    if not choice.exists():
        raise NotAllowed("results/dev_choice.json does not exist: score dev first")
    chosen = json.loads(choice.read_text(encoding="utf-8"))["chosen"]
    if setting.group(1) != chosen:
        raise NotAllowed(f"the entry names {setting.group(1)}, and dev has chosen {chosen}")
    return chosen
