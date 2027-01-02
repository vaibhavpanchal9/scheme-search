# scheme-search: rules for Claude Code

**What this is.** A test of three ways to search Indian government scheme documents: keyword search
(BM25), meaning search (embeddings), and both together. The measuring is the product.

**The plan is `SPEC.md`.** Read it before any work. Deadline: Sunday 3 January 2027, 23:59 Indian time.
The folder `private/` holds the author's timetable and notes. It is not in git, and it is not the
plan: where the two differ, `SPEC.md` wins. Nothing from it goes into a file or a commit message.

## The rules (SPEC.md, section 9)

1. **Ask before** any install, any download, any push, and anything that deletes. Commits inside a
   stage are allowed by the message that starts the stage.
2. **Never open myscheme.gov.in.** No script, no browser tool, no fetch. Its terms of use forbid
   bots. Vaibhav saves those pages by hand into `official_raw/`. Reading the saved files is fine.
3. **No secret is needed** for the core. If Tier 2 needs a token, it lives only in the host's
   settings or in GitHub's secrets. Never read, print or commit a `.env` file.
4. **Rules before results.** A decision goes into `docs/decisions.md` and is committed before the
   thing it decides. An old entry is never rewritten. A correction is a new entry.
5. **Numbers only from files.** Every number in the README and on the page comes from `results/`,
   written by a script. A test holds them to the files.
6. **No search runs on the test questions** (`questions/test.tsv`) before the log entry of SPEC.md
   section 7, and they are scored once. Before that entry only the wording check of SPEC.md section 5
   reads them. It compares words and runs no search.
7. **Fast and small.** One stage at a time. Stop at its "done when". Reports of at most 15 lines.
   Plain searches, no background readers.
8. **Simple language** in every document. Short sentences.
9. **Nothing is claimed that is not built.** What is missing is named in the README.

One more step, for stage 7: Vaibhav sees a picture of the live page before it goes online.

## How to run things

The virtual environment is `.venv`, with Python 3.12, the same version as CI.

```
.venv/bin/python -m pytest -q              # the tests
.venv/bin/python -m ruff check .           # lint: mistakes, unused names, import order
.venv/bin/python -m ruff format --check .  # the layout of the code
```

CI (`.github/workflows/ci.yml`) runs these three on every push to main, and `evaluate check`.
A second job does the same for `web/`, and checks the browser's search against Python.

```
.venv/bin/python -m schemesearch.fetch_wikipedia list    # ask first: which pages are in the category
.venv/bin/python -m schemesearch.fetch_wikipedia texts   # ask first: one request for each article
.venv/bin/python -m schemesearch.corpus                  # cache/ -> data/, no network
```

```
.venv/bin/python -m schemesearch.cli "a question"        # search, with BM25 or the titles alone
```

The test was scored on 2 January 2027, once (log entry 40). **It is never scored again**, and the guard
refuses it. A search on the test questions after that is a look "after the test" and gets its own file.

```
.venv/bin/python -m pip install -r requirements-model.txt   # ask first: only to make vectors
.venv/bin/python -m schemesearch.embed download             # ask first: the model, once
.venv/bin/python -m schemesearch.embed lengths              # after the freeze: what is too long
.venv/bin/python -m schemesearch.embed passages             # after the freeze: the vectors
.venv/bin/python -m schemesearch.embed dev                  # after the freeze of dev.tsv
.venv/bin/python -m schemesearch.embed test                 # done. The guard refuses it now.
```

```
.venv/bin/python -m schemesearch.write_questions            # Vaibhav writes the questions. No search.
.venv/bin/python -m schemesearch.write_questions check      # the wording of all saved questions
.venv/bin/python -m schemesearch.evaluate dev               # after the freeze of dev.tsv
.venv/bin/python -m schemesearch.evaluate test              # done, ONCE. The guard refuses it now.
.venv/bin/python -m schemesearch.evaluate check             # compute results/ again, writes nothing
```

```
npm --prefix web ci                                         # ask first: the packages of web/
.venv/bin/python -m schemesearch.web_index check            # the index, and what Python finds
npm --prefix web run check                                  # lint, types, tests, as Python, build
npm --prefix web run dev                                    # the page here, with made-up data
npm --prefix web run look                                   # pictures and checks in Chrome
.venv/bin/python tests/made_up_page.py                      # make web/made-up/ again
.venv/bin/python -m schemesearch.web_index build <setting>  # the page's index, after dev has chosen
```

After the test, in this order. Each one stops if `results/test.json` is not the real result (log entry 36).

```
.venv/bin/python -m schemesearch.analysis                   # results/test_analysis.md, log entry 35
.venv/bin/python -m schemesearch.readme                     # the numbers into the README
.venv/bin/python -m schemesearch.page write                 # the real files of the page, web/public/
npm --prefix web run build                                  # the real page, web/dist/
.venv/bin/python -m schemesearch.page check                 # is the built page the real one?
npm --prefix web run look                                   # pictures, for Vaibhav to see first
gh workflow run page.yml                                    # ask first: this puts the page online
```

`guard.py` refuses `dev` and `test` if the rules of log entry 17 are not met. Never go around it.

Only `fetch_wikipedia.py` and `embed.py download` may use the network. A test holds that. No test may
need the model.

Checks that put faults into the code run with the network blocked.

```
.venv/bin/python -m schemesearch.parse_official          # check the saved pages, no network
.venv/bin/python -m schemesearch.official                # official_raw/ -> data/, after corpus
.venv/bin/python -m schemesearch.schemes                 # the pairs and the shuffled order
```

## Where things are

- `schemesearch/`: the code.
- `tests/`: the tests.
- `data/`: the frozen documents, with manifest and attribution.
- `official_raw/`: the official pages, as Vaibhav saved them. **Not in git.** The manifest keeps the
  sha256 of each. No test may need them: the parser is tested on a small made-up page.
- `cache/`: the raw answers of Wikipedia's API, and the model for meaning search. **Not in git.**
- `artifacts/`: the saved vectors, with their sha256 (from stage 3).
- `questions/`: the guide, and from stage 1b the order, the skips and the questions.
- `web/`: the page. Its only typeface is Archivo, in `web/src/fonts/` with its licence. `web/made-up/` holds
  invented files in the real format, for the first version and the tests. `web/browser/pictures/` holds the
  pictures, **not in git**. `web/check/` is **not in git**, and nobody opens it: it holds what a search finds
  in the real documents.
- `results/`: written by `evaluate.py` only, never by hand.
- `private/`: the author's own notes. **Not in git.**
- `docs/decisions.md`: the log of decisions.

## What is done, and what waits

- Stage 0 (setup): done on 1 January 2027, the first push was green.
- Stage 1 (the Wikipedia articles, the pilot pages): done on 1 January 2027. The counts are in
  `data/manifest.json`. All three pilot pages can be read.
- Stage 1b (the official pages, the pairs, the passages, the freeze): done on 1 January 2027, log
  entries (22) to (28). 282 documents, 281 schemes. **They are frozen: nothing in `data/` and no line of
  `questions/order.md` changes any more.** A test compares them with entry (28).
- Stage 2 (words, passages, BM25, title-only search, hybrid, metrics, bootstrap, command line): the
  code is done on 1 January 2027. The choices are in the log entries (11) and (12).
- The 30 dev questions are frozen, and dev is scored, since 1 January 2027: log entries (31) to (34).
  **`questions/dev.tsv` does not change any more.**
- The 70 test questions are frozen since 2 January 2027, log entries (37) and (38). **`questions/test.tsv`
  does not change any more.** Entry (38) is the one of SPEC.md section 7.
- The test was scored on 2 January 2027, log entry (40). **`results/test*` and `artifacts/` do not change any
  more.** If a mistake is found, part 6 of entry (38) says what happens. The three claims and the numbers
  are in the README. Nothing else is claimed.
- Stage 3 (meaning search): the vectors of all passages are in `artifacts/` since 1 January 2027, log
  entries (13) and (29). Those of the questions too, (34) and (40).
- The tool for writing the questions, the scoring and its guard: the code is done on 1 January 2027,
  log entries (16) to (18). Tested on made-up data only.
- Stage 4, first part: the keyword search in the browser and its check against Python are done on
  1 January 2027, log entry (19).
- Stage 7: the page is an answer sheet since 2 January 2027, log entry (41), which changes (20) and (30).
  It reads three files: `index.json`, `test.json` and `dev.json`. The two facts that stand in none of them
  are in `web/src/data/exam.ts`, and a test compares them with the log. The way
  of the real files, the last check and the workflow `page.yml`: log entry (36).
- Stage 6: "Where each method loses" is in the README since 2 January 2027. `test_readme.py` computes its
  numbers, places and shared words again.
- **The page is online** since 2 January 2027, log entries (42) and (43):
  https://vaibhavpanchal9.github.io/scheme-search/
  A push does not change it. Only the workflow `page.yml` does, started by hand, with a yes.
- After the test: the analysis and the README's numbers are written from the result, log entries (35), (36).
- Tier 2, the live hybrid search: the answer is no, log entry (44).
- The last step of the plan is the tag v1.0 (SPEC.md, sections 11 and 14).
