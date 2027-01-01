"""Fetch the Wikipedia articles of SPEC.md section 4.1, slowly, and keep every raw answer.

    python -m schemesearch.fetch_wikipedia list     which pages are in the category
    python -m schemesearch.fetch_wikipedia texts    the text of each page, one request for each

It asks one address only: the API of the English Wikipedia. The one other file that uses the network
is embed.py, which downloads the model once. Every answer is saved in cache/wikipedia/ as it came.
What is in the cache is never asked for again, so a stopped run goes on where it stopped, and a
change to the cleaning (corpus.py) needs no second fetch.
"""

import argparse
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from schemesearch import __version__

API = "https://en.wikipedia.org/w/api.php"
CATEGORY = "Category:Government schemes in India"
USER_AGENT = (
    f"scheme-search/{__version__} (https://github.com/vaibhavpanchal9) "
    f"Python-urllib/{sys.version_info.major}.{sys.version_info.minor}"
)

PAUSE = (
    1.0  # seconds of rest after every answer, so there is never more than one request per second
)
TRIES = 5  # how often one address is asked before the script gives up
BUSY_WAIT = 60  # seconds to wait after the first "too many requests"; 120 after the second, ...
UNREADABLE_WAIT = 600  # the wait if the server names a time that is not a plain number of seconds
CEILING = 400  # the script stops before it makes more requests than this in one run

ARTICLE, SUBCATEGORY = 0, 14  # Wikipedia's numbers for these two kinds of page

CACHE = Path(__file__).resolve().parent.parent / "cache" / "wikipedia"


class FetchError(Exception):
    """Something is wrong, and asking again at once would not be polite or would not help."""


def http_get(url):
    """One request. Returns the status, the headers and the body, also for an error status."""
    headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"}
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as answer:
            status, headers, body = answer.status, answer.headers, answer.read()
    except urllib.error.HTTPError as error:
        status, headers, body = error.code, error.headers, error.read()
    except OSError as error:
        raise FetchError(f"no answer from the server: {error}") from error
    if headers.get("Content-Encoding") == "gzip":
        body = gzip.decompress(body)
    return status, headers, body


def seconds_to_wait(retry_after, attempt):
    """The wait after "too many requests": what the server says, and never less than ours."""
    ours = BUSY_WAIT * attempt
    if not retry_after:
        return ours
    if retry_after.strip().isdigit():
        return max(ours, int(retry_after))
    return max(ours, UNREADABLE_WAIT)


class Fetcher:
    """Asks the API one question at a time and keeps the answers in a folder."""

    def __init__(self, folder=CACHE, get=http_get, sleep=time.sleep, ceiling=CEILING):
        self.folder = Path(folder)
        self.get = get
        self.sleep = sleep
        self.ceiling = ceiling
        self.requests = 0
        self.log = read_log(self.folder)

    def answer(self, name, params):
        """The answer to one question: from the cache if it is there, from Wikipedia if not."""
        url = address(params)
        if not self.is_cached(name, url):
            body = self.ask(url)
            self.keep(name, url, body)
        return json.loads((self.folder / name).read_bytes())

    def is_cached(self, name, url):
        line = self.log.get(name)
        path = self.folder / name
        return (
            line is not None
            and line["url"] == url
            and path.exists()
            and sha256(path.read_bytes()) == line["sha256"]
        )

    def ask(self, url):
        for attempt in range(1, TRIES + 1):
            if self.requests >= self.ceiling:
                raise FetchError(f"stopped at the ceiling of {self.ceiling} requests")
            self.requests += 1
            status, headers, body = self.get(url)
            self.sleep(PAUSE)
            if status == 200:
                # The API also reports its own errors with status 200.
                error = json.loads(body).get("error")
                if error is None:
                    return body
                busy = error.get("code") in ("maxlag", "ratelimited")
                reason = f"{error.get('code')}: {error.get('info')}"
            else:
                busy = status in (429, 503)
                reason = f"HTTP status {status}"
            if not busy:
                raise FetchError(f"{reason} for {url}")
            wait = seconds_to_wait(headers.get("Retry-After"), attempt)
            print(f"  the server is busy ({reason}). Waiting {wait} seconds.", flush=True)
            self.sleep(wait)
        raise FetchError(f"the server was busy {TRIES} times in a row. Try again later.")

    def keep(self, name, url, body):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / name).write_bytes(body)
        line = {
            "file": name,
            "url": url,
            "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "sha256": sha256(body),
        }
        # The line is written after the file. Without its line a file does not count as fetched.
        with (self.folder / "requests.jsonl").open("a", encoding="utf-8") as log:
            log.write(json.dumps(line) + "\n")
        self.log[name] = line


def read_log(folder):
    """The newest line for each file in the cache."""
    path = Path(folder) / "requests.jsonl"
    if not path.exists():
        return {}
    lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    return {line["file"]: line for line in lines}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def address(params):
    # maxlag: if Wikipedia's own servers are behind with their work, it says so and we wait.
    everywhere = {"action": "query", "format": "json", "formatversion": "2", "maxlag": "5"}
    return API + "?" + urllib.parse.urlencode({**everywhere, **params})


# --- Step 1: which pages are in the category ------------------------------------------------------


def members(fetcher, category, label, namespaces):
    """All pages in one category. An answer holds up to 500, and "continue" asks for the rest."""
    found, more, part = {}, {}, 1
    while True:
        params = {
            "generator": "categorymembers",
            "gcmtitle": category,
            "gcmnamespace": namespaces,
            "gcmlimit": "500",
            "prop": "info",  # says for each page whether it is a redirect
            **more,
        }
        answer = fetcher.answer(f"category_{label}_{part}.json", params)
        for page in answer.get("query", {}).get("pages", []):
            found.setdefault(page["pageid"], {}).update(page)
        more = answer.get("continue")
        if not more:
            return sorted(found.values(), key=lambda page: page["pageid"])
        part += 1


def listing(fetcher):
    """The category, its subcategories one level down, and every article in any of them."""
    main = members(fetcher, CATEGORY, "main", f"{ARTICLE}|{SUBCATEGORY}")
    categories = [{"title": CATEGORY, "pages": [p for p in main if p["ns"] == ARTICLE]}]
    for sub in main:
        if sub["ns"] == SUBCATEGORY:
            pages = members(fetcher, sub["title"], sub["pageid"], str(ARTICLE))
            categories.append({"title": sub["title"], "pages": pages})
    articles = {}
    for category in categories:
        for page in category["pages"]:
            entry = articles.setdefault(
                page["pageid"],
                {
                    "pageid": page["pageid"],
                    "title": page["title"],
                    "redirect": bool(page.get("redirect", False)),
                    "categories": [],
                },
            )
            entry["categories"].append(category["title"])
    return categories, sorted(articles.values(), key=lambda a: a["pageid"])


def left_out_by_name(article):
    """The two rules that need no text. Returns the name of the rule, or None."""
    if article["redirect"]:
        return "redirect"
    if article["title"].startswith("List of"):
        return "list_of"
    return None


# --- Step 2: the texts ----------------------------------------------------------------------------


def text_question(pageid):
    """Text, revision id and link of one page, in one request. Whole texts come one by one."""
    return f"page_{pageid}.json", {
        "pageids": str(pageid),
        "prop": "extracts|revisions|info",
        "explaintext": "1",
        "exsectionformat": "wiki",
        "exlimit": "1",
        "rvprop": "ids|timestamp",
        "inprop": "url",
    }


def fetch_texts(fetcher, articles):
    questions = [text_question(a["pageid"]) for a in articles if left_out_by_name(a) is None]
    missing = [q for q in questions if not fetcher.is_cached(q[0], address(q[1]))]
    print(f"{len(questions)} texts are needed, {len(missing)} of them are not in the cache yet.")
    if fetcher.requests + len(missing) > fetcher.ceiling:
        raise FetchError(f"that is over the ceiling of {fetcher.ceiling} requests: nothing fetched")
    for number, (name, params) in enumerate(missing, start=1):
        fetcher.answer(name, params)
        if number % 25 == 0 or number == len(missing):
            print(f"  {number} of {len(missing)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Fetch the Wikipedia articles, slowly.")
    parser.add_argument("step", choices=["list", "texts"])
    parser.add_argument("--ceiling", type=int, default=CEILING, help="most requests in this run")
    args = parser.parse_args()
    fetcher = Fetcher(ceiling=args.ceiling)
    try:
        categories, articles = listing(fetcher)
        if args.step == "list":
            for category in categories:
                print(f"{len(category['pages']):4}  {category['title']}")
            rules = [left_out_by_name(a) for a in articles]
            print(f"{len(articles):4}  different pages in all")
            print(f"{rules.count('redirect'):4}  of them are redirects")
            print(f"{rules.count('list_of'):4}  of them start with 'List of'")
            print(f"{rules.count(None):4}  texts to fetch, one request for each")
        else:
            fetch_texts(fetcher, articles)
    except FetchError as error:
        sys.exit(f"Stopped after {fetcher.requests} requests: {error}")
    print(f"Requests made in this run: {fetcher.requests}")


if __name__ == "__main__":
    main()
