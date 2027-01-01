"""Read the official pages that were saved by hand (SPEC.md section 4.2).

    python -m schemesearch.parse_official     check every file in official_raw/

This file only opens files on this computer. It never asks the official site for anything: the
site's terms forbid that to programs.

Chrome's "Webpage, Single File" (.mhtml) is built like an e-mail with attachments. So Python's own
e-mail reader opens it. Inside is the page as it stood on the screen, with its address and the time
of saving.
"""

import email
import email.policy
import re
import sys
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path

from schemesearch.text import tidy

RAW = Path(__file__).resolve().parent.parent / "official_raw"
INDIA = timezone(timedelta(hours=5, minutes=30))

# category_position_short-name.mhtml, for example agriculture_1_pm-kisan.mhtml. The category and the
# position must be there. The short name is only for the eye: capitals and other signs do no harm.
FILE_NAME = re.compile(r"([A-Za-z0-9-]+)_([1-9][0-9]?)_(.+)\.mhtml")
ADDRESS = re.compile(r"https://www\.myscheme\.gov\.in/schemes/[\w-]+")

# The page gives each part of a scheme its own id. These are the parts we keep, in this order.
SECTIONS = (
    "details",
    "benefits",
    "eligibility",
    "exclusions",
    "application-process",
    "documents-required",
    "faqs",
)
# Parts that say nothing about the scheme: a list of links, "Was this helpful?", and the frame of
# the page with its small windows such as "You need to sign in". An id that is in neither list is
# reported, so that a part we have not seen yet is not lost in silence.
NOT_KEPT = ("sources", "feedback", "__next", "scrollDiv", "mobile-view-container")

IGNORED_TAGS = {"script", "style", "noscript", "template", "svg", "button"}
TAGS_WITHOUT_END = {"area", "base", "br", "col", "hr", "img", "input", "link", "meta", "source"}
# These stand inside a line. Every other tag starts a new line.
INLINE_TAGS = {"a", "abbr", "b", "code", "em", "i", "mark", "small", "span", "strong", "sub", "sup"}


class SchemePage(HTMLParser):
    """Walks through the page and collects the text of each part we keep."""

    def __init__(self):
        super().__init__()
        self.open_tags = []  # for each open tag: its name, the part it is in, its nearest id
        self.texts = {}  # the pieces of text of each part
        self.with_heading = set()  # the parts whose own heading has come
        self.unknown = set()  # ids of parts that have a heading and that we do not know

    def handle_starttag(self, tag, attrs):
        own_id = dict(attrs).get("id")
        _, part, nearest_id = self.open_tags[-1] if self.open_tags else (None, None, None)
        if own_id:
            nearest_id = own_id
            if own_id in SECTIONS:
                part = own_id
        # The first h1 is the site's logo and has no text. The title is the first h1 with text. The
        # page repeats it further down, for phones.
        if tag == "h1" and not self.text_of("title"):
            part = "title"
        if tag == "h3" and nearest_id not in (*SECTIONS, *NOT_KEPT, None):
            self.unknown.add(nearest_id)
        # A part has one heading. On some pages the site puts its small windows into a part, such as
        # "You need to sign in": their headings come later, and they hold all the text of a window.
        if tag == "h3" and part in SECTIONS:
            if part in self.with_heading:
                part = None
            else:
                self.with_heading.add(part)
        if part and tag not in INLINE_TAGS:
            self.texts.setdefault(part, []).append(" " if tag in ("td", "th") else "\n")
        if tag not in TAGS_WITHOUT_END:
            self.open_tags.append((tag, part, nearest_id))

    def handle_endtag(self, tag):
        if tag not in [name for name, _, _ in self.open_tags]:
            return
        while True:
            name, part, _ = self.open_tags.pop()
            if part and name not in INLINE_TAGS:
                self.texts.setdefault(part, []).append(" " if name in ("td", "th") else "\n")
            if name == tag:
                return

    def handle_data(self, data):
        if not self.open_tags or any(name in IGNORED_TAGS for name, _, _ in self.open_tags):
            return
        part = self.open_tags[-1][1]
        if part:
            self.texts.setdefault(part, []).append(re.sub(r"\s+", " ", data))

    def text_of(self, part):
        lines = tidy("".join(self.texts.get(part, []))).split("\n")
        return "\n".join(line for line in lines if line)


def read_mhtml(data):
    """The address, the time of saving and the page itself, from the bytes of a saved file."""
    message = email.message_from_bytes(data, policy=email.policy.default)
    address = str(message["Snapshot-Content-Location"] or "").strip()
    pages = [part for part in message.walk() if part.get_content_type() == "text/html"]
    # The chat window and other small windows are pages of their own in the file.
    own = [part for part in pages if str(part["Content-Location"]).strip() == address]
    if not address or not own:
        raise ValueError("this is not a page saved by Chrome as 'Webpage, Single File'")
    saved = parsedate_to_datetime(str(message["Date"])).astimezone(INDIA)
    return address, saved, own[0].get_payload(decode=True).decode("utf-8")


def parse(data):
    """One saved page as a document. The words are the page's own: nothing is reworded."""
    address, saved, html = read_mhtml(data)
    page = SchemePage()
    page.feed(html)
    page.close()
    parts = {part: page.text_of(part) for part in SECTIONS if page.text_of(part)}
    return {
        "title": page.text_of("title"),
        "url": address,
        "saved_on": saved.date().isoformat(),
        "parts": parts,
        "unknown": sorted(page.unknown),
        "text": "\n\n".join(parts.values()),
    }


def problems(document):
    """What is wrong with a page that was read. An empty list means that it can be used."""
    found = []
    if not ADDRESS.fullmatch(document["url"]):
        found.append(f"the address is not that of a scheme: {document['url']}")
    if not document["title"]:
        found.append("no title")
    for part in ("details", "benefits", "eligibility"):
        # The heading alone is one line. A part that was saved before it had loaded has no second.
        if "\n" not in document["parts"].get(part, ""):
            found.append(f"the part '{part}' is missing or empty")
    return found


def check(folder=RAW):
    """Read every saved page and report. Returns the number of pages with a problem."""
    bad, seen = 0, {}
    files = sorted(p for p in Path(folder).iterdir() if not p.name.startswith("."))
    for path in files:
        notes = []
        if not FILE_NAME.fullmatch(path.name):
            notes.append("the name is not category_position_short-name.mhtml")
        if path.suffix != ".mhtml":
            print(f"NOT READ  {path.name}: only .mhtml files are read")
            bad += 1
            continue
        try:
            document = parse(path.read_bytes())
        except ValueError as error:
            print(f"PROBLEM   {path.name}: {error}")
            bad += 1
            continue
        notes += problems(document)
        bad += bool(notes)
        print(f"{'PROBLEM ' if notes else 'ok      '}  {path.name}")
        print(f"          {document['title']}  (saved on {document['saved_on']})")
        print("          " + ", ".join(f"{k} {len(v)}" for k, v in document["parts"].items()))
        for note in notes:
            print(f"          -> {note}")
        if document["unknown"]:
            print(f"          parts not read: {', '.join(document['unknown'])}")
        if document["url"] in seen:
            print(f"          the same scheme as {seen[document['url']]}: it counts once")
        seen.setdefault(document["url"], path.name)
    print(f"{len(files)} files, {len(seen)} different schemes, {bad} with a problem")
    return bad


if __name__ == "__main__":
    sys.exit(1 if check() else 0)
