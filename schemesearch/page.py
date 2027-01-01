"""The files of the real page, and the last check (docs/decisions.md, 2027-01-01 (36)).

    python -m schemesearch.page write    results/ and data/ -> web/public/
    python -m schemesearch.page check    after "npm run build": does web/dist/ hold these files?

Both stop if the test is not scored, or if its result is not the real one. The page with invented
data never comes this way: it is built from web/made-up/.
"""

import argparse
import sys

from schemesearch import guard, web_index
from schemesearch.chunk import SETTINGS, name_of
from schemesearch.corpus import load
from schemesearch.folders import Folders


def files(folders):
    """The three files that the page reads: their names, and every byte of them."""
    result = guard.real_result(folders)
    name = result["setting"]["name"]
    dev = folders.results / f"dev_{name}.json"
    guard.must_be_real(folders, dev, "dev")
    setting = next(s for s in SETTINGS if name_of(*s) == name)
    return {
        "index.json": web_index.as_bytes(web_index.build(load(folders.data), *setting)),
        "test.json": (folders.results / "test.json").read_bytes(),
        "dev.json": dev.read_bytes(),
    }


def write(folders):
    public = folders.root / "web" / "public"
    content = files(folders)
    public.mkdir(parents=True, exist_ok=True)
    for name, data in content.items():
        (public / name).write_bytes(data)
        print(f"web/public/{name}: {len(data):,} bytes")


def problems(folders):
    """What is wrong with the built page. An empty list: it may go online."""
    dist, wanted = folders.root / "web" / "dist", files(folders)
    if not (dist / "index.html").exists():
        return ["web/dist/ has no index.html: build the page first"]
    there = {path.relative_to(dist).as_posix() for path in dist.rglob("*.json")}
    wrong = [f"{name} should not be there" for name in sorted(there - set(wanted))]
    for name, data in wanted.items():
        if name not in there:
            wrong.append(f"{name} is missing")
        elif (dist / name).read_bytes() != data:
            wrong.append(f"{name} is not the real one")
    return wrong


def main():
    parser = argparse.ArgumentParser(description="The real page: its files, and the last check.")
    parser.add_argument("step", choices=["write", "check"])
    step, folders = parser.parse_args().step, Folders()
    try:
        if step == "write":
            write(folders)
        elif wrong := problems(folders):
            sys.exit("The page may not go online:\n" + "\n".join(wrong))
        else:
            print("web/dist/ holds the real files. It may go online.")
    except guard.NotAllowed as rule:
        sys.exit(f"The page may not go online: {rule}")


if __name__ == "__main__":
    main()
