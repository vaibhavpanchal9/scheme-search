"""Rules about what may never be in the repository (docs/decisions.md, 2027-01-01 (4) and (6))."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Folders that stay on the Mac: the saved official pages, personal notes, Wikipedia's raw answers,
# and what Python finds for the check of the browser's search.
NEVER_IN_GIT = ("official_raw/", "private/", "cache/", "web/check/")


def test_gitignore_keeps_private_files_secrets_and_caches_out():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    for entry in (*NEVER_IN_GIT, ".env", ".env.*", ".venv/"):
        assert entry in ignored, f"{entry} must stay in .gitignore"


@pytest.mark.parametrize("folder", NEVER_IN_GIT)
def test_git_tracks_no_file_in_these_folders(folder):
    # check=True: if git itself fails, the test must fail and not pass on an empty answer.
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--", folder],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert tracked.strip() == "", f"a file of {folder} is in git"
