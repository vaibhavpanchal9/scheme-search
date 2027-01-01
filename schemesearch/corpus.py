"""Turn the raw answers in the cache into the frozen documents in data/.

    python -m schemesearch.corpus

It reads cache/wikipedia/ and writes data/wiki.jsonl, data/manifest.json and data/ATTRIBUTION.md.
It never uses the network. The same cache always gives the same three files. The official pages come
after it: run schemesearch.official, which adds them to the manifest and to the attribution.
"""

import json
import re
import sys
from pathlib import Path

from schemesearch.fetch_wikipedia import (
    CACHE,
    CATEGORY,
    Fetcher,
    FetchError,
    left_out_by_name,
    listing,
    sha256,
    text_question,
)
from schemesearch.text import tidy

DATA = Path(__file__).resolve().parent.parent / "data"
MIN_CHARACTERS = 500
LICENCE = "CC BY-SA 4.0"
LICENCE_LINK = "https://creativecommons.org/licenses/by-sa/4.0/"

# Sections that say nothing about the scheme itself. "See also" is a list of other schemes' names:
# left in, it would make an article match a search for a different scheme.
DROPPED_SECTIONS = {
    "see also",
    "references",
    "notes",
    "footnotes",
    "citations",
    "sources",
    "bibliography",
    "further reading",
    "external links",
    "notes and references",
    "references and notes",
    # These three are lists of sources too. Each stands in one article only (log entry 10).
    "additional reading",
    "further consideration",
    "published works",
}

HEADING = re.compile(r"^(={2,6})\s*(.*?)\s*\1\s*$")
FOOTNOTE_MARK = re.compile(r"\[\d+\]")  # [1]: Wikipedia's plain text leaves a few of them in


# --- Cleaning -------------------------------------------------------------------------------------


def sections(text):
    """Cut a text at its headings. Returns [level, heading, lines]; the opening has level 1."""
    parts = [[1, "", []]]
    for line in text.split("\n"):
        heading = HEADING.match(line.strip())
        if heading:
            parts.append([len(heading.group(1)), heading.group(2), []])
        elif line.strip():
            parts[-1][2].append(line.strip())
    return parts


def clean(extract):
    """Wikipedia's plain text without the sections above, without empty headings and odd spaces."""
    kept, dropped_level = [], None
    for level, heading, lines in sections(tidy(FOOTNOTE_MARK.sub("", extract))):
        if dropped_level is not None and level > dropped_level:
            continue  # a part of a dropped section
        dropped_level = level if heading.lower() in DROPPED_SECTIONS else None
        if dropped_level is None:
            kept.append([level, heading, lines])

    # A heading stays only if it has text, or if the next heading that stays is one of its own
    # sub-headings. So we go from the end to the start. Headings lose their text when it was a
    # table: Wikipedia's plain text leaves tables out.
    blocks, next_level = [], 0
    for level, heading, lines in reversed(kept):
        if lines or next_level > level:
            blocks.append("\n".join([heading, *lines] if heading else lines))
            next_level = level
    return "\n\n".join(block for block in reversed(blocks) if block)


# --- Building -------------------------------------------------------------------------------------


def no_network(url):
    raise FetchError(f"not in the cache: {url}. Run schemesearch.fetch_wikipedia first.")


def read_page(fetcher, article):
    """One article from its raw answer, cleaned. Stops if the answer is not what was asked for."""
    name, params = text_question(article["pageid"])
    (page,) = fetcher.answer(name, params)["query"]["pages"]
    (revision,) = page["revisions"]
    if page["pageid"] != article["pageid"] or revision["revid"] != page["lastrevid"]:
        raise ValueError(f"{name}: the text and the revision id do not belong together")
    return {
        "doc_id": f"wiki-{page['pageid']}",
        "title": page["title"],
        "url": page["canonicalurl"],
        "revision_id": revision["revid"],
        "revision_date": revision["timestamp"],
        "fetched_at": fetcher.log[name]["fetched_at"],
        "redirect": bool(page.get("redirect", False)),
        "categories": article["categories"],
        "text": clean(page.get("extract", "")),
    }


def build(folder=CACHE):
    """Apply the rules. Returns the documents that stay and the part of the manifest about them."""
    fetcher = Fetcher(folder, get=no_network)
    categories, articles = listing(fetcher)
    left_out = {"redirect": [], "list_of": [], "short": []}
    documents = []
    for article in articles:
        rule = left_out_by_name(article)
        if rule:
            left_out[rule].append({"title": article["title"]})
            continue
        document = read_page(fetcher, article)
        if document["redirect"]:  # it became a redirect after the list was fetched
            left_out["redirect"].append({"title": document["title"]})
        elif len(document["text"]) < MIN_CHARACTERS:
            left_out["short"].append(
                {"title": document["title"], "characters": len(document["text"])}
            )
        else:
            documents.append(document)
    documents.sort(key=lambda d: (d["title"].casefold(), d["doc_id"]))

    times = sorted(line["fetched_at"] for line in fetcher.log.values())
    manifest = {
        "category": CATEGORY,
        "categories": [{"title": c["title"], "pages": len(c["pages"])} for c in categories],
        "fetched_from": times[0],
        "fetched_to": times[-1],
        "licence": LICENCE,
        "minimum_characters": MIN_CHARACTERS,
        "pages_found": len(articles),
        "pages_left_out": {
            rule: {"count": len(pages), "pages": sorted(pages, key=lambda p: p["title"])}
            for rule, pages in left_out.items()
        },
        "pages_kept": len(documents),
        "documents": [
            {
                "doc_id": d["doc_id"],
                "title": d["title"],
                "url": d["url"],
                "revision_id": d["revision_id"],
                "revision_date": d["revision_date"],
                "fetched_at": d["fetched_at"],
                "characters": len(d["text"]),
                "sha256": sha256(d["text"].encode("utf-8")),
                "categories": d["categories"],
            }
            for d in documents
        ],
    }
    return documents, manifest


def as_jsonl(documents):
    lines = [
        {
            "doc_id": d["doc_id"],
            "source": "wikipedia",
            "title": d["title"],
            "url": d["url"],
            "revision_id": d["revision_id"],
            "text": d["text"],
        }
        for d in documents
    ]
    return "".join(json.dumps(line, ensure_ascii=False) + "\n" for line in lines)


def revision_link(revision_id):
    return f"https://en.wikipedia.org/w/index.php?oldid={revision_id}"


def attribution(manifest):
    """The file that names every article, as the licence of Wikipedia's texts asks."""
    rows = []
    for d in manifest["documents"]:
        title = d["title"].replace("|", "\\|")
        revision = f"[{d['revision_id']}]({revision_link(d['revision_id'])})"
        rows.append(f"| [{title}](<{d['url']}>) | {revision} |")
    return f"""# Where the texts come from

`data/wiki.jsonl` holds the text of {manifest["pages_kept"]} articles of the English Wikipedia.
They were written by the contributors of Wikipedia. The "View history" tab of an article names them.

**Licence.** The texts are under [{LICENCE}]({LICENCE_LINK}). `data/wiki.jsonl` is under the same
licence. The MIT licence of this repository is for the code only.

**What was changed.** The texts are Wikipedia's own plain text version, which has no tables, no info
boxes, no pictures and no footnotes. From it these things were removed: the sections "See also",
"References", "External links" and others of that kind, headings with no text under them, footnote
marks such as [1], and characters that show nothing. Special spaces became normal spaces. No word
was added or reworded.

**When.** Fetched on {manifest["fetched_to"][:10]} (UTC) from Wikipedia's API. The articles may have
changed since then. The link on each revision id opens the exact version that was used.

| Article | Revision id |
|---|---|
""" + "".join(row + "\n" for row in rows)


def write(documents, manifest, folder=DATA):
    """Write the three files. The manifest holds the sha256 of wiki.jsonl, so it is written last."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    body = as_jsonl(documents).encode("utf-8")
    (folder / "wiki.jsonl").write_bytes(body)
    (folder / "ATTRIBUTION.md").write_text(attribution(manifest), encoding="utf-8")
    file = {"path": "data/wiki.jsonl", "bytes": len(body), "sha256": sha256(body)}
    whole = {"wikipedia": {"file": file, **manifest}}
    text = json.dumps(whole, ensure_ascii=False, indent=1) + "\n"
    (folder / "manifest.json").write_text(text, encoding="utf-8")


def load(folder=DATA):
    """Both sources as one collection: Wikipedia, and the official pages once they are there."""
    documents = []
    for name in ("wiki.jsonl", "official.jsonl"):
        path = Path(folder) / name
        if path.exists():
            with path.open(encoding="utf-8") as file:
                documents += [json.loads(line) for line in file]
    return documents


def main():
    try:
        documents, manifest = build()
    except FetchError as error:
        sys.exit(f"Nothing written: {error}")
    write(documents, manifest)
    print(f"{manifest['pages_found']:5}  different pages found")
    for rule, pages in manifest["pages_left_out"].items():
        print(f"{pages['count']:5}  left out by the rule '{rule}'")
    print(f"{manifest['pages_kept']:5}  kept")
    print(f"{(DATA / 'wiki.jsonl').stat().st_size:,} bytes in data/wiki.jsonl")


if __name__ == "__main__":
    main()
