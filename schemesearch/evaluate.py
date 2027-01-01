"""Score the four methods on the questions (SPEC.md section 7, docs/decisions.md 2027-01-01 (17)).

    python -m schemesearch.evaluate dev      all four settings on dev, and the choice of one
    python -m schemesearch.evaluate test     once, with the chosen setting, if the guard allows it
    python -m schemesearch.evaluate check    compute every result file again and compare

"check" writes nothing.

Everything comes from files: the documents, the questions and the saved vectors. No model is needed.
"""

import argparse
import json
import sys
from decimal import ROUND_CEILING, ROUND_DOWN, ROUND_FLOOR, Decimal

from schemesearch import dense, guard
from schemesearch.bm25 import passage_search, title_search
from schemesearch.bootstrap import DRAWS, SEED, interval, interval_of_difference
from schemesearch.chunk import cut
from schemesearch.corpus import load
from schemesearch.embed import SETTINGS, for_passage, for_question, name_of
from schemesearch.folders import Folders
from schemesearch.hybrid import fuse
from schemesearch.metrics import TOP, by_question, place
from schemesearch.questions import LANGUAGES, read_questions, read_schemes

METHODS = {
    "title": "Title-only search",
    "bm25": "BM25",
    "meaning": "Meaning search",
    "hybrid": "Hybrid search",
}
PAIRS = (("meaning", "bm25"), ("hybrid", "bm25"), ("hybrid", "meaning"))
MAIN = "mrr@10"
SOURCES = ("wikipedia", "official")
DECIMALS = 6


# --- Searching ------------------------------------------------------------------------------------


def search_all(documents, passages, vectors, questions, question_vectors):
    """For each method one ranking per question: pairs of a doc_id and its score, best first."""
    titles, keywords = title_search(documents), passage_search(passages)
    meaning = dense.Dense([p.doc_id for p in passages], vectors)
    rankings = {method: [] for method in METHODS}
    for question, vector in zip(questions, question_vectors, strict=True):
        found = {
            "title": titles.rank(question["question"]),
            "bm25": keywords.rank(question["question"]),
            "meaning": meaning.rank(vector),
        }
        found = {
            method: [(hit.doc_id, hit.score) for hit in hits] for method, hits in found.items()
        }
        found["hybrid"] = fuse(*([doc_id for doc_id, _ in found[m]] for m in ("bm25", "meaning")))
        for method in METHODS:
            rankings[method].append(found[method])
    return rankings


def places(rankings, right):
    """For each method the place of the first right document of every question."""
    return {
        method: [
            place([doc_id for doc_id, _ in ranking], mine)
            for ranking, mine in zip(rankings[method], right, strict=True)
        ]
        for method in METHODS
    }


# --- Numbers with their ranges --------------------------------------------------------------------


def rounded(*numbers):
    return [round(float(number), DECIMALS) for number in numbers]


def with_range(values):
    """The average of one value per question, and the low and the high end of its range."""
    return rounded(sum(values) / len(values), *interval(values))


def averages(found):
    return {
        method: {name: with_range(values) for name, values in by_question(found[method]).items()}
        for method in METHODS
    }


def differences(found):
    """For the three pairs: first minus second, question by question, for every measure."""
    rows = []
    for first, second in PAIRS:
        a, b = by_question(found[first]), by_question(found[second])
        measures = {}
        for name in a:
            gaps = [x - y for x, y in zip(a[name], b[name], strict=True)]
            measures[name] = rounded(
                sum(gaps) / len(gaps), *interval_of_difference(a[name], b[name])
            )
        rows.append({"first": first, "second": second, "difference": measures})
    return rows


def claim(row):
    """The only sentence that the README and the page may say about a pair."""
    _, low, high = row["difference"][MAIN]
    first, second = METHODS[row["first"]], METHODS[row["second"]]
    if low > 0:
        return f"{first} is better than {second}."
    if high < 0:
        return f"{second} is better than {first}."
    return f"{first} and {second}: this test cannot tell them apart."


# --- One result -----------------------------------------------------------------------------------


def evaluate(folders, part, setting):
    """Everything about one question file with one setting, as it is written to results/."""
    limit, with_title = setting
    name = name_of(limit, with_title)
    documents = load(folders.data)
    schemes = read_schemes(folders.schemes)
    questions = read_questions(folders.part(part), schemes)
    passages = cut(documents, limit, with_title)
    vectors = dense.load(name, [for_passage(p) for p in passages], folders.artifacts)
    question_vectors = dense.load(
        f"questions_{part}", [for_question(q["question"]) for q in questions], folders.artifacts
    )
    source = {d["doc_id"]: d["source"] for d in documents}
    right = [set(schemes[q["scheme_id"]]) for q in questions]

    rankings = search_all(documents, passages, vectors, questions, question_vectors)
    found = places(rankings, right)
    gaps = differences(found)
    if part == "test":
        for row in gaps:
            row["claim"] = claim(row)

    by_source = {}
    for wanted in SOURCES:
        kept = [n for n, p in enumerate(passages) if source[p.doc_id] == wanted]
        asked = [n for n, ids in enumerate(right) if any(source[i] == wanted for i in ids)]
        by_source[wanted] = {"questions": len(asked)}
        if asked:
            alone = search_all(
                [d for d in documents if d["source"] == wanted],
                [passages[n] for n in kept],
                vectors[kept],
                [questions[n] for n in asked],
                question_vectors[asked],
            )
            by_source[wanted]["methods"] = averages(places(alone, [right[n] for n in asked]))

    by_language = {}
    for language in LANGUAGES:
        asked = [n for n, q in enumerate(questions) if q["lang"] == language]
        by_language[language] = {"questions": len(asked)}
        if asked:
            chosen = {method: [found[method][n] for n in asked] for method in METHODS}
            by_language[language]["methods"] = averages(chosen)

    first_right = {}
    for method in METHODS:
        origin = [
            source[ranking[p - 1][0]] if p else "not in the top 10"
            for ranking, p in zip(rankings[method], found[method], strict=True)
        ]
        first_right[method] = {
            where: with_range([float(o == where) for o in origin])
            for where in (*SOURCES, "not in the top 10")
        }

    return {
        "part": part,
        "setting": {"name": name, "words": limit, "with_title": with_title},
        "made_from": made_from(folders, part, name),
        "bootstrap": {"draws": DRAWS, "seed": SEED},
        "each_number_is": ["value", "low end of the 95% range", "high end"],
        "questions": len(questions),
        "documents": len(documents),
        "passages": len(passages),
        "methods": averages(found),
        "differences": gaps,
        "by_source_alone": by_source,
        "by_language": by_language,
        "first_right_document_is": first_right,
        "by_question": [
            {
                **{key: q[key] for key in ("id", "question", "lang", "scheme_id")},
                "right": sorted(right[n]),
                "methods": {
                    method: {
                        "place": found[method][n],
                        "top": [[i, *rounded(score)] for i, score in rankings[method][n][:TOP]],
                    }
                    for method in METHODS
                },
            }
            for n, q in enumerate(questions)
        ],
    }


def made_from(folders, part, name):
    """The sha256 of every file that went in. Another file gives another result."""
    files = [
        folders.data / "wiki.jsonl",
        folders.data / "official.jsonl",
        folders.schemes,
        folders.part(part),
        folders.artifacts / f"{name}.npy",
        folders.artifacts / f"questions_{part}.npy",
    ]
    return {
        path.relative_to(folders.root).as_posix(): guard.sha256(path)
        for path in files
        if path.exists()
    }


def choose(results):
    """The setting with the highest average MRR@10 of BM25 and meaning search (entry 11, choice 7).

    On a tie the shorter passages, then no title.
    """
    rows = {}
    for result in results:
        bm25, meaning = (result["methods"][m][MAIN][0] for m in ("bm25", "meaning"))
        average = rounded((bm25 + meaning) / 2)[0]
        rows[result["setting"]["name"]] = {"bm25": bm25, "meaning": meaning, "average": average}

    def order(result):
        setting = result["setting"]
        return (-rows[setting["name"]]["average"], setting["words"], setting["with_title"])

    return {
        "rule": "the highest average MRR@10 of BM25 and meaning search on dev; "
        "on a tie the shorter passages, then no title",
        "mrr@10": rows,
        "chosen": min(results, key=order)["setting"]["name"],
    }


# --- Tables ---------------------------------------------------------------------------------------


def three(number, rounding=ROUND_DOWN):
    """Three decimals. A value is cut off and never rounded up."""
    cut_off = Decimal(str(number)).quantize(Decimal("0.001"), rounding)
    return str(abs(cut_off) if cut_off == 0 else cut_off)


def cell(numbers):
    """A value with its range. The range may only get wider."""
    value, low, high = numbers
    return f"{three(value)} ({three(low, ROUND_FLOOR)} to {three(high, ROUND_CEILING)})"


def method_table(methods):
    lines = [
        "| Method | Recall@1 | Recall@5 | Recall@10 | MRR@10 |",
        "|---|---|---|---|---|",
    ]
    for method, numbers in methods.items():
        cells = [cell(numbers[m]) for m in ("recall@1", "recall@5", "recall@10", MAIN)]
        lines.append(f"| {' | '.join([METHODS[method], *cells])} |")
    return lines


def tables(result):
    """One result file as Markdown."""
    setting = result["setting"]
    title = "with the title" if setting["with_title"] else "without the title"
    lines = [
        f"## {result['part']}: passages of at most {setting['words']} words, {title}",
        "",
        f"{result['questions']} questions, {result['documents']} documents, {result['passages']} "
        "passages. In brackets: the 95% range.",
        "",
        *method_table(result["methods"]),
        "",
        "| Difference in MRR@10 | Value and range |" + (" Claim |" if is_test(result) else ""),
        "|---|---|" + ("---|" if is_test(result) else ""),
    ]
    for row in result["differences"]:
        pair = f"{METHODS[row['first']]} minus {METHODS[row['second']]}"
        end = f" {row['claim']} |" if is_test(result) else ""
        lines.append(f"| {pair} | {cell(row['difference'][MAIN])} |{end}")
    views = [(f"Only {name} documents", v) for name, v in result["by_source_alone"].items()]
    views += [(f"Language: {name}", v) for name, v in result["by_language"].items()]
    for heading, view in views:
        lines += ["", f"### {heading}: {view['questions']} questions", ""]
        lines += method_table(view["methods"]) if "methods" in view else ["No such question."]
    lines += ["", "### Where the first right document comes from", ""]
    lines += ["| Method | Wikipedia | Official page | Not in the top 10 |", "|---|---|---|---|"]
    for method, shares in result["first_right_document_is"].items():
        lines.append(f"| {' | '.join([METHODS[method], *map(cell, shares.values())])} |")
    return "\n".join(lines) + "\n"


def is_test(result):
    return result["part"] == "test"


def dev_tables(results, choice):
    lines = ["# Dev", "", "For choosing the settings. Nothing is claimed from dev.", ""]
    lines += ["| Setting | BM25 | Meaning search | Average MRR@10 |", "|---|---|---|---|"]
    for name, row in choice["mrr@10"].items():
        lines.append(f"| {' | '.join([name, *map(three, row.values())])} |")
    lines += ["", f"Chosen: `{choice['chosen']}`, by this rule: {choice['rule']}.", ""]
    return "\n".join(lines) + "\n" + "\n".join(map(tables, results))


# --- The three steps ------------------------------------------------------------------------------


def as_text(content):
    return json.dumps(content, ensure_ascii=False, indent=1) + "\n"


def dev_files(folders):
    """The files of dev: their names and what stands in them."""
    results = [evaluate(folders, "dev", setting) for setting in SETTINGS]
    choice = choose(results)
    files = {f"dev_{result['setting']['name']}.json": as_text(result) for result in results}
    return {
        **files,
        "dev_choice.json": as_text(choice),
        "dev_tables.md": dev_tables(results, choice),
    }


def test_files(folders, name):
    setting = next(s for s in SETTINGS if name_of(*s) == name)
    result = evaluate(folders, "test", setting)
    return {"test.json": as_text(result), "test_tables.md": "# Test\n\n" + tables(result)}


def write(folders, files, mode):
    folders.results.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        with (folders.results / name).open(mode, encoding="utf-8") as file:
            file.write(text)
        print(f"results/{name}")


def score_dev(folders):
    guard.allow_dev(folders)
    write(folders, dev_files(folders), "w")


def score_test(folders):
    """Once. The mode "x" refuses to write over a file."""
    name = guard.allow_test(folders)
    write(folders, test_files(folders, name), "x")


def check(folders):
    """Compute what is in results/ once more. Returns the names of the files that differ."""
    files = {}
    if (folders.results / "dev_choice.json").exists():
        files.update(dev_files(folders))
    if (folders.results / "test.json").exists():
        saved = json.loads((folders.results / "test.json").read_text(encoding="utf-8"))
        files.update(test_files(folders, saved["setting"]["name"]))
    if not files:
        print("There is no result yet.")
    different = []
    for name, text in files.items():
        path = folders.results / name
        same = path.exists() and path.read_text(encoding="utf-8") == text
        print(f"{'the same' if same else 'DIFFERENT'}  results/{name}")
        if not same:
            different.append(name)
    return different


def main():
    parser = argparse.ArgumentParser(description="Score the methods on the questions.")
    parser.add_argument("step", choices=["dev", "test", "check"])
    step, folders = parser.parse_args().step, Folders()
    try:
        if step == "check":
            sys.exit(1 if check(folders) else 0)
        score_dev(folders) if step == "dev" else score_test(folders)
    except guard.NotAllowed as rule:
        sys.exit(f"Nothing was scored: {rule}")


if __name__ == "__main__":
    main()
