"""The fetch script, tested with a made-up server. No test here uses the network."""

import json
import re
from pathlib import Path

import pytest

from schemesearch import fetch_wikipedia as fw

CODE = Path(fw.__file__).parent


class Server:
    """Gives the prepared answers one by one and writes down what happened, in order."""

    def __init__(self, *answers):
        self.answers = list(answers)
        self.events = []

    def get(self, url):
        self.events.append("request")
        status, headers, body = self.answers.pop(0)
        return status, headers, json.dumps(body).encode()

    def sleep(self, seconds):
        self.events.append(seconds)


def fetcher_for(server, folder, **options):
    return fw.Fetcher(folder, get=server.get, sleep=server.sleep, **options)


OK = (200, {}, {"query": {"pages": []}})


def test_it_rests_one_second_after_every_answer(tmp_path):
    server = Server(OK, OK)
    fetcher = fetcher_for(server, tmp_path)
    fetcher.answer("a.json", {"titles": "A"})
    fetcher.answer("b.json", {"titles": "B"})
    assert server.events == ["request", 1.0, "request", 1.0]


def test_the_user_agent_links_to_the_github_profile():
    assert "https://github.com/vaibhavpanchal9" in fw.USER_AGENT


def test_an_answer_in_the_cache_is_not_asked_for_again(tmp_path):
    fetcher_for(Server(OK), tmp_path).answer("a.json", {"titles": "A"})
    later = Server()  # a server with no answer: any request would fail
    fetcher = fetcher_for(later, tmp_path)
    assert fetcher.answer("a.json", {"titles": "A"}) == OK[2]
    assert later.events == [] and fetcher.requests == 0


def test_a_damaged_file_in_the_cache_is_fetched_again(tmp_path):
    fetcher_for(Server(OK), tmp_path).answer("a.json", {"titles": "A"})
    (tmp_path / "a.json").write_text("half a fi")
    server = Server(OK)
    fetcher_for(server, tmp_path).answer("a.json", {"titles": "A"})
    assert server.events == ["request", 1.0]


def test_after_a_429_it_waits_before_it_asks_again(tmp_path):
    server = Server((429, {}, {}), (429, {"Retry-After": "300"}, {}), OK)
    fetcher_for(server, tmp_path).answer("a.json", {"titles": "A"})
    assert server.events == ["request", 1.0, 60, "request", 1.0, 300, "request", 1.0]


def test_the_servers_own_error_inside_a_200_also_makes_it_wait(tmp_path):
    lagging = (200, {"Retry-After": "5"}, {"error": {"code": "maxlag", "info": "behind"}})
    server = Server(lagging, OK)
    fetcher_for(server, tmp_path).answer("a.json", {"titles": "A"})
    assert server.events == ["request", 1.0, 60, "request", 1.0]


@pytest.mark.parametrize(
    ("retry_after", "attempt", "seconds"),
    [(None, 1, 60), (None, 3, 180), ("5", 1, 60), ("900", 1, 900), ("Fri, 01 Jan 2027", 1, 600)],
)
def test_the_wait_is_what_the_server_says_and_never_less_than_ours(retry_after, attempt, seconds):
    assert fw.seconds_to_wait(retry_after, attempt) == seconds


def test_it_gives_up_when_the_server_stays_busy(tmp_path):
    server = Server(*[(429, {}, {})] * fw.TRIES)
    with pytest.raises(fw.FetchError, match="busy 5 times"):
        fetcher_for(server, tmp_path).answer("a.json", {"titles": "A"})
    assert list(tmp_path.iterdir()) == []


def test_any_other_error_stops_at_once(tmp_path):
    server = Server((403, {}, {}), OK)
    with pytest.raises(fw.FetchError, match="403"):
        fetcher_for(server, tmp_path).answer("a.json", {"titles": "A"})
    assert server.events == ["request", 1.0]


def test_it_never_makes_more_requests_than_the_ceiling(tmp_path):
    fetcher = fetcher_for(Server(OK, OK), tmp_path, ceiling=1)
    fetcher.answer("a.json", {"titles": "A"})
    with pytest.raises(fw.FetchError, match="ceiling of 1"):
        fetcher.answer("b.json", {"titles": "B"})


def page(pageid, title, ns=0, **more):
    return {"pageid": pageid, "title": title, "ns": ns, **more}


def test_the_listing_goes_one_level_down_follows_continue_and_counts_a_page_once(tmp_path):
    first = {
        "query": {"pages": [page(1, "Scheme A"), page(9, "Category:Missions", ns=14)]},
        "continue": {"gcmcontinue": "next", "continue": "-||"},
    }
    second = {"query": {"pages": [page(2, "Old name", redirect=True)]}}
    missions = {"query": {"pages": [page(1, "Scheme A"), page(3, "List of schemes")]}}
    server = Server((200, {}, first), (200, {}, second), (200, {}, missions))
    fetcher = fetcher_for(server, tmp_path)
    categories, articles = fw.listing(fetcher)

    assert "gcmcontinue=next" in fetcher.log["category_main_2.json"]["url"]
    assert [(c["title"], len(c["pages"])) for c in categories] == [
        (fw.CATEGORY, 2),
        ("Category:Missions", 2),
    ]
    assert [a["pageid"] for a in articles] == [1, 2, 3]
    assert articles[0]["categories"] == [fw.CATEGORY, "Category:Missions"]
    assert [fw.left_out_by_name(a) for a in articles] == [None, "redirect", "list_of"]


def test_no_text_is_fetched_if_all_of_them_would_be_over_the_ceiling(tmp_path):
    articles = [{"pageid": n, "title": f"Scheme {n}", "redirect": False} for n in range(3)]
    server = Server()
    with pytest.raises(fw.FetchError, match="nothing fetched"):
        fw.fetch_texts(fetcher_for(server, tmp_path, ceiling=2), articles)
    assert server.events == []


def test_text_and_revision_id_are_asked_for_in_one_request():
    _, params = fw.text_question(7)
    assert {"extracts", "revisions"} <= set(params["prop"].split("|"))
    assert "ids" in params["rvprop"]


def test_only_two_files_use_the_network_and_none_opens_the_official_site():
    """SPEC.md section 9, rule 2. embed.py downloads the model, and this script asks Wikipedia."""
    network = re.compile(
        r"urllib\.request|http\.client|import (requests|httpx|aiohttp|socket)|huggingface_hub"
    )
    texts = {p.name: p.read_text(encoding="utf-8") for p in CODE.glob("*.py")}
    assert sorted(n for n, t in texts.items() if network.search(t)) == [
        "embed.py",
        "fetch_wikipedia.py",
    ]
    assert not re.search(r"https?://|myscheme", texts["embed.py"])
    code = (CODE / "fetch_wikipedia.py").read_text(encoding="utf-8")
    assert set(re.findall(r"https?://([\w.]+)", code)) == {"en.wikipedia.org", "github.com"}
