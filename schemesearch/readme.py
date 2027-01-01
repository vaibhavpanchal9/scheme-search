"""Put the numbers of the test into the README (docs/decisions.md, 2027-01-01 (36)).

python -m schemesearch.readme    results/test.json -> README.md, between the two markers
"""

import sys

from schemesearch import guard
from schemesearch.evaluate import METHODS, cell
from schemesearch.folders import Folders

START = "<!-- results: written by schemesearch/readme.py, not by hand -->"
END = "<!-- end of results -->"
WAITING = "*Comes after the test.*"
MEASURES = {
    "mrr@10": "MRR@10",
    "recall@1": "At place 1",
    "recall@5": "In the first 5",
    "recall@10": "In the first 10",
}


def block(result):
    """The part "What was found": the three claims word for word, and the table."""
    setting = result["setting"]
    title = "with the title added" if setting["with_title"] else "without the title"
    lines = [
        f"{result['questions']} test questions, {result['documents']} documents. The texts were "
        f"cut into passages of at most {setting['words']} words, {title}.",
        "",
        *(f"- **{row['claim']}**" for row in result["differences"]),
        "",
        f"| Method | {' | '.join(MEASURES.values())} |",
        "|---" * (len(MEASURES) + 1) + "|",
    ]
    for method, name in METHODS.items():
        cells = [cell(result["methods"][method][measure]) for measure in MEASURES]
        lines.append(f"| {' | '.join([name, *cells])} |")
    return "\n".join(
        [
            *lines,
            "",
            "MRR@10 is the main number. The others say how often the right scheme stood there.",
            "In brackets: the 95% range. Only the three sentences above are claims.",
            "",
            "More: [all tables](results/test_tables.md), "
            "[where the methods differ](results/test_analysis.md),",
            "and [every question with its top 10](results/test.json).",
        ]
    )


def expected(folders):
    """What must stand between the markers now."""
    if not (folders.results / "test.json").exists():
        return WAITING
    return block(guard.real_result(folders))


def parts(readme):
    """The README before, between and after the markers. They stand under "What was found"."""
    section = readme.partition("\n## What was found\n")[2].partition("\n## ")[0]
    for marker in (START, END):
        if readme.count(marker) != 1 or marker not in section:
            raise ValueError(f"the README needs this line once, in 'What was found': {marker}")
    before, _, rest = readme.partition(START)
    between, found, after = rest.partition(END)
    if not found:
        raise ValueError("the two markers stand in the wrong order")
    return before, between.strip("\n"), after


def fill(readme, content):
    before, _, after = parts(readme)
    return f"{before}{START}\n\n{content}\n\n{END}{after}"


def main():
    folders = Folders()
    path = folders.root / "README.md"
    try:
        content = expected(folders)
    except guard.NotAllowed as rule:
        sys.exit(f"Nothing was written: {rule}")
    path.write_text(fill(path.read_text(encoding="utf-8"), content), encoding="utf-8")
    print("README.md: what was found" if content != WAITING else "README.md: still waiting")


if __name__ == "__main__":
    main()
