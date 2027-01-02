"""The real page: its files, the last check, and the workflow that publishes it (log entry 36).

And what the page says without a result file, with its typeface (log entry 41).
"""

import json
import re
import shutil

import made_up
import pytest

from schemesearch import guard, page, web_index
from schemesearch.corpus import load
from schemesearch.folders import Folders

ROOT = Folders().root
NAMES = ["dev.json", "index.json", "test.json"]


@pytest.fixture
def folders(tmp_path):
    """The made-up project after the test, with a built page."""
    folders = made_up.scored(tmp_path)
    page.write(folders)
    shutil.copytree(folders.root / "web" / "public", folders.root / "web" / "dist")
    (folders.root / "web" / "dist" / "index.html").write_text("<html>")
    return folders


def test_the_three_files_are_those_of_the_results_and_the_chosen_setting(folders):
    public = folders.root / "web" / "public"
    assert sorted(path.name for path in public.iterdir()) == NAMES
    assert (public / "test.json").read_bytes() == (folders.results / "test.json").read_bytes()
    dev = (folders.results / "dev_passages_150.json").read_bytes()
    assert (public / "dev.json").read_bytes() == dev
    index = web_index.build(load(folders.data), 150, False)
    assert json.loads((public / "index.json").read_text()) == json.loads(json.dumps(index))
    assert page.problems(folders) == []


def test_the_index_and_the_dev_file_follow_the_chosen_setting(folders, monkeypatch):
    result = {"setting": {"name": "passages_300_title"}}
    monkeypatch.setattr(guard, "real_result", lambda _: result)
    files = page.files(folders)
    assert json.loads(files["index.json"])["setting"] == "passages_300_title"
    assert json.loads(files["dev.json"])["setting"]["name"] == "passages_300_title"


@pytest.mark.parametrize("name", NAMES)
def test_a_built_page_with_another_file_is_refused(folders, name):
    path = folders.root / "web" / "dist" / name
    made_up_file = (ROOT / "web" / "made-up" / name).read_bytes()
    for other in (made_up_file, path.read_bytes() + b"\n"):
        path.write_bytes(other)
        assert page.problems(folders) == [f"{name} is not the real one"]
    path.unlink()
    assert page.problems(folders) == [f"{name} is missing"]


def test_a_built_page_with_one_file_more_or_without_its_html_is_refused(folders):
    dist = folders.root / "web" / "dist"
    (dist / "assets").mkdir()
    (dist / "assets" / "old.json").write_text("{}")
    assert page.problems(folders) == ["assets/old.json should not be there"]
    (dist / "index.html").unlink()
    assert "no index.html" in page.problems(folders)[0]


def test_an_invented_dev_file_is_refused(folders):
    path = folders.results / "dev_passages_150.json"
    path.write_text(path.read_text().replace("{", '{"made_up": true,', 1))
    with pytest.raises(guard.NotAllowed, match="dev_passages_150.json is made up"):
        page.files(folders)


def test_the_made_up_files_of_the_page_can_never_be_the_result(folders):
    path = folders.results / "test.json"
    invented = json.loads((ROOT / "web" / "made-up" / "test.json").read_text(encoding="utf-8"))
    path.write_text(json.dumps(invented))
    with pytest.raises(guard.NotAllowed, match="is made up"):
        page.files(folders)
    del invented["made_up"]  # without its mark it is still made from other files
    path.write_text(json.dumps(invented))
    with pytest.raises(guard.NotAllowed, match="made from another"):
        page.files(folders)


def test_before_the_test_nothing_is_written_and_nothing_may_go_online(tmp_path):
    folders = made_up.project(tmp_path)
    for step in (page.write, page.problems):
        with pytest.raises(guard.NotAllowed, match="not scored"):
            step(folders)
    assert not (folders.root / "web").exists()


# --- What the page says without a result file -------------------------------------------------


def test_the_date_of_the_exam_and_how_often_it_ran_are_those_of_the_log():
    log = (ROOT / "docs" / "decisions.md").read_text(encoding="utf-8")
    runs = re.findall(r"^## (\S+) \(\d+\): the test was scored", log, flags=re.M)
    facts = (ROOT / "web" / "src" / "data" / "exam.ts").read_text(encoding="utf-8")
    assert re.findall(r'^export const EXAM_DAY = "(.*)";$', facts, flags=re.M) == [runs[0]]
    assert re.findall(r"^export const TIMES_RUN = (\d+);$", facts, flags=re.M) == [str(len(runs))]


def test_the_only_typeface_is_archivo_with_its_licence():
    fonts = ROOT / "web" / "src" / "fonts"
    assert sorted(path.name for path in fonts.iterdir()) == ["OFL.txt", "archivo.woff2"]
    licence = (fonts / "OFL.txt").read_text(encoding="utf-8")
    assert "Archivo" in licence.splitlines()[0]
    assert "SIL OPEN FONT LICENSE" in licence


# --- The workflow ---------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def jobs():
    """The jobs of page.yml, without the comments. No package for YAML is needed for this."""
    text = (ROOT / ".github" / "workflows" / "page.yml").read_text(encoding="utf-8")
    text = re.sub(r"^ *#.*\n", "", text, flags=re.M)
    head, body = text.split("\njobs:\n")
    found = dict(re.findall(r"^  (\w+):\n((?:    .*\n|\n)+)", body, flags=re.M))
    return {"head": head, **found}


def test_the_page_goes_online_only_by_hand_and_from_main(jobs):
    trigger = jobs["head"].split("\non:\n")[1].split("\n\n")[0]
    assert trigger.split() == ["workflow_dispatch:"]
    assert "if: github.ref == 'refs/heads/main'" in jobs["real"]


def test_nothing_is_deployed_before_every_check(jobs):
    assert list(jobs) == ["head", "real", "checks", "build", "deploy"]
    assert (
        "needs: real\n" in jobs["checks"] and "uses: ./.github/workflows/ci.yml" in jobs["checks"]
    )
    assert "needs: [real, checks]\n" in jobs["build"]
    assert "needs: build\n" in jobs["deploy"]
    steps = [
        "schemesearch.page write",
        "npm --prefix web run build\n",
        "schemesearch.page check",
        "actions/upload-pages-artifact",
    ]
    places = [jobs["build"].index(step) for step in steps]
    assert places == sorted(places)
    assert "schemesearch.page write" in jobs["real"]
    assert not re.search("made-up|continue-on-error|always\\(|failure\\(", "".join(jobs.values()))


def test_only_the_deploy_may_write_anything(jobs):
    assert "permissions:\n  contents: read\n" in jobs["head"]
    writes = {name for name, text in jobs.items() if ": write" in text}
    assert writes == {"deploy"}
    assert "secrets" not in "".join(jobs.values())
