"""Turn the saved official pages into data/official.jsonl (docs/decisions.md, 2027-01-01 (23)).

    python -m schemesearch.official

It reads official_raw/, which is not in git, and writes data/official.jsonl. It adds the pages to
data/manifest.json and data/ATTRIBUTION.md, so it runs after schemesearch.corpus. It never uses the
network.
"""

import json
import re
import sys
from pathlib import Path

from schemesearch import corpus
from schemesearch.fetch_wikipedia import sha256
from schemesearch.parse_official import FILE_NAME, RAW, parse, problems, read_mhtml

SITE = "https://www.myscheme.gov.in"
POLICY = f"{SITE}/copyright-policy"
FIELDS = ("doc_id", "source", "title", "url", "saved_on", "text")
# The names of the ways to apply stand first in this part of a page, each on a line of its own.
WAY_TO_APPLY = re.compile(r"(Online|Offline)\b.{0,20}")


def ways_to_apply(document):
    """The ways that the page offers. Only the steps of one of them are in the saved file."""
    ways = []
    for line in document["parts"].get("application-process", "").split("\n")[1:]:
        if not WAY_TO_APPLY.fullmatch(line):
            break
        ways.append(line)
    return ways


def read_all(folder=RAW):
    """Every saved page with the facts about its file. Stops if one of them cannot be used."""
    pages = []
    for path in sorted(Path(folder).glob("*.mhtml")):
        data = path.read_bytes()
        name = FILE_NAME.fullmatch(path.name)
        document = parse(data)
        wrong = problems(document) + ([] if name else ["the name is not as agreed"])
        if document["unknown"]:
            wrong.append(f"unknown parts: {', '.join(document['unknown'])}")
        if wrong:
            raise ValueError(f"{path.name}: {'; '.join(wrong)}")
        file = {
            "file": path.name,
            "category": name.group(1),
            "number": int(name.group(2)),
            "url": document["url"],
            "saved_at": read_mhtml(data)[1].isoformat(),
            "sha256": sha256(data),
        }
        pages.append((file, document))
    return sorted(pages, key=lambda page: (page[0]["category"], page[0]["number"]))


def build(pages):
    """One document for each address. Returns the documents and the part of the manifest."""
    by_address = {}
    for file, document in pages:
        by_address.setdefault(document["url"], []).append((file["saved_at"], document))
    documents = []
    for url, savings in by_address.items():
        if len({(d["title"], d["text"]) for _, d in savings}) > 1:
            raise ValueError(f"{url} was saved more than once, with different texts")
        _, first = min(savings, key=lambda saving: saving[0])
        documents.append(
            {
                **first,
                "doc_id": f"official-{url.rsplit('/', 1)[-1]}",
                "source": "official",
                "times_saved": len(savings),
            }
        )
    documents.sort(key=lambda d: (d["title"].casefold(), d["doc_id"]))
    times = sorted(file["saved_at"] for file, _ in pages)
    manifest = {
        "site": SITE,
        "copyright_policy": POLICY,
        "saved_from": times[0],
        "saved_to": times[-1],
        "pages_saved": len(pages),
        "schemes": len(documents),
        "documents": [
            {
                "doc_id": d["doc_id"],
                "title": d["title"],
                "url": d["url"],
                "saved_on": d["saved_on"],
                "times_saved": d["times_saved"],
                "ways_to_apply": ways_to_apply(d),
                "characters": len(d["text"]),
                "sha256": sha256(d["text"].encode("utf-8")),
            }
            for d in documents
        ],
        "pages": [file for file, _ in pages],
    }
    return documents, manifest


def attribution(manifest):
    """The part of ATTRIBUTION.md about the official pages."""
    days = sorted({d["saved_on"] for d in manifest["documents"]})
    when = days[0] if len(days) == 1 else f"{days[0]} to {days[-1]}"
    half = sum(len(d["ways_to_apply"]) > 1 for d in manifest["documents"])
    rows = []
    for d in manifest["documents"]:
        title = d["title"].replace("|", "\\|")
        rows.append(f"| [{title}](<{d['url']}>) | {d['saved_on']} |\n")
    return f"""
## The official pages

`data/official.jsonl` holds the text of {manifest["schemes"]} pages of [myScheme]({SITE}/), the site
of the Government of India about its schemes. The source of these texts is myScheme, and not this
project.

**The site's copyright policy.** It allows to reproduce the material free of charge, if this is done
accurately and not in a misleading way, and if the source is named:
[{POLICY.removeprefix("https://")}]({POLICY}). The MIT licence of this repository is for the code
only.

**How they were saved.** By hand, in a browser, on {when}. The pages may have changed since
then. The site is the place to look before anyone applies for a scheme. This project is not
connected to it.

**What was changed.** Nothing was reworded. The site's menus, its list of links and its small
windows are left out. On {half} pages that offer two ways to apply, "Online" and "Offline", only the
steps of the way that was open are there.

| Page | Saved on |
|---|---|
""" + "".join(rows)


def write(documents, manifest, folder=corpus.DATA):
    folder = Path(folder)
    lines = [{key: d[key] for key in FIELDS} for d in documents]
    body = "".join(json.dumps(line, ensure_ascii=False) + "\n" for line in lines).encode("utf-8")
    (folder / "official.jsonl").write_bytes(body)
    path = folder / "manifest.json"
    wikipedia = json.loads(path.read_text(encoding="utf-8"))["wikipedia"]
    file = {"path": "data/official.jsonl", "bytes": len(body), "sha256": sha256(body)}
    whole = {"wikipedia": wikipedia, "official": {"file": file, **manifest}}
    path.write_text(json.dumps(whole, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    text = corpus.attribution(wikipedia) + attribution(manifest)
    (folder / "ATTRIBUTION.md").write_text(text, encoding="utf-8")


def main():
    try:
        documents, manifest = build(read_all())
    except ValueError as error:
        sys.exit(f"Nothing written: {error}")
    write(documents, manifest)
    print(f"{manifest['pages_saved']:5}  pages saved")
    print(f"{manifest['schemes']:5}  different schemes")
    two = [d for d in manifest["documents"] if len(d["ways_to_apply"]) > 1]
    print(f"{len(two):5}  offer a second way to apply, whose steps are missing")
    print(f"{(corpus.DATA / 'official.jsonl').stat().st_size:,} bytes in data/official.jsonl")


if __name__ == "__main__":
    main()
