"""Where the methods differ on the test, fixed before the test (docs/decisions.md, 2027-01-01 (35)).

    python -m schemesearch.analysis    results/test.json -> results/test_analysis.md

No claim is made here. The only claims are the three in results/test.json.
"""

import re
import sys

from schemesearch import guard
from schemesearch.corpus import load
from schemesearch.evaluate import METHODS, PAIRS, cell
from schemesearch.folders import Folders

FILE = "test_analysis.md"
FIRST = 5  # "found" in the third part means: a right document in the top 5
LANGUAGES = {"en": "English", "hinglish": "Hinglish"}
SOURCES = {"wikipedia": "Only Wikipedia's documents", "official": "Only official pages"}
MEASURES = {"mrr@10": "MRR@10", "recall@5": "In the first 5 (Recall@5)"}


def groups(result):
    """The rows of the two tables: a name, and the numbers of this group."""
    return [
        ("All questions", result),
        *((name, result["by_language"][key]) for key, name in LANGUAGES.items()),
        *((name, result["by_source_alone"][key]) for key, name in SOURCES.items()),
    ]


def table(result, measure):
    lines = [f"| Group | Questions | {' | '.join(METHODS.values())} |", "|---" * 6 + "|"]
    for name, group in groups(result):
        numbers = group.get("methods")  # a group without a question has none
        cells = [cell(numbers[m][measure]) if numbers else "no question" for m in METHODS]
        lines.append(f"| {' | '.join([name, str(group['questions']), *cells])} |")
    return lines


def missed(result):
    """The questions where no method has a right document in the top 10."""
    return [
        q
        for q in result["by_question"]
        if all(q["methods"][method]["place"] is None for method in METHODS)
    ]


def split(result, first, second):
    """All questions in four groups, by who has a right document in the top 5."""
    found = {"both": [], "only the first": [], "only the second": [], "none": []}
    for q in result["by_question"]:
        a, b = (is_found(q["methods"][method]["place"]) for method in (first, second))
        group = "both" if a and b else "only the first" if a else "only the second" if b else "none"
        found[group].append(q)
    return found


def is_found(place):
    return place is not None and place <= FIRST


def plain(text):
    """A question may hold a sign that Markdown would read as its own."""
    return re.sub(r"([\\`*_\[\]<>|#~])", r"\\\1", text)


def line(question, titles, methods=()):
    right = " / ".join(dict.fromkeys(titles[doc_id] for doc_id in question["right"]))
    places = (f" {METHODS[m]}: {where(question['methods'][m]['place'])}." for m in methods)
    return (
        f"- **{int(question['id'][1:])}** ({LANGUAGES[question['lang']]}): "
        f'"{plain(question["question"])}" Right scheme: *{plain(right)}*.{"".join(places)}'
    )


def where(place):
    return "not in the top 10" if place is None else f"place {place}"


def text(result, titles):
    lines = [
        "# Where the methods differ on the test",
        "",
        "Written by `schemesearch/analysis.py` from `test.json`. What stands here was fixed before "
        "the test ([log entry 35](../docs/decisions.md)).",
        "",
        "**No claim is made from this file.** The groups are small, and there are many of them. So "
        "some will look interesting by chance. The only claims are the three in the README.",
        "",
        "## By language and by source",
        "",
        "In brackets: the 95% range. In the last two rows the collection holds only the documents "
        "of that source, and only the questions count that have a right document there.",
    ]
    for measure, name in MEASURES.items():
        lines += ["", f"**{name}**", "", *table(result, measure)]

    nobody = missed(result)
    lines += ["", "## Missed by every method", ""]
    lines.append(
        f"{len(nobody)} of {result['questions']} questions: no search has a right document in the "
        "top 10."
    )
    lines += ["", *(line(q, titles) for q in nobody)] if nobody else []

    lines += ["", f"## Found by one method and not by the other, in the top {FIRST}"]
    for first, second in PAIRS:
        found = split(result, first, second)
        one, other = METHODS[first], METHODS[second]
        lines += [
            "",
            f"### {one} and {other}",
            "",
            f"| Both | Only {one} | Only {other} | None of the two |",
            "|---|---|---|---|",
            f"| {' | '.join(str(len(questions)) for questions in found.values())} |",
        ]
        for name, group in ((one, "only the first"), (other, "only the second")):
            if found[group]:
                lines += ["", f"Only {name}:", ""]
                lines += [line(q, titles, (first, second)) for q in found[group]]
    return "\n".join(lines) + "\n"


def make(folders):
    """What the file must hold. Stops if the result is not the real one."""
    result = guard.real_result(folders)
    return text(result, {d["doc_id"]: d["title"] for d in load(folders.data)})


def main():
    folders = Folders()
    try:
        content = make(folders)
    except guard.NotAllowed as rule:
        sys.exit(f"Nothing was written: {rule}")
    (folders.results / FILE).write_text(content, encoding="utf-8")
    print(f"results/{FILE}")


if __name__ == "__main__":
    main()
