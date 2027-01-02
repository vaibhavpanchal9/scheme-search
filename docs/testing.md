# How this project is tested

```
.venv/bin/python -m pytest -q
.venv/bin/python -m schemesearch.evaluate check
npm --prefix web run check
```

The first command runs the Python tests. The second one computes every saved result again. The third one
checks the page: lint, types, tests, the same search as in Python, and a build.

No test needs the network, the model, the saved official pages or a secret.

## What the tests hold

| Part | What is held | Where |
|---|---|---|
| Fetching | At most one request per second. It waits when Wikipedia is busy, stops at a ceiling, and never asks twice for what it has. Only two files of the code may use the network. | `test_fetch_wikipedia.py` |
| Cleaning | Lists of sources go, and text stays. Every page that was found is kept or counted under one rule. | `test_corpus.py` |
| Official pages | Each part is read, and menus and small windows are not. A part with a new name is reported and not lost. One address counts once. The page for this test is made up. | `test_parse_official.py`, `test_official.py` |
| The frozen files | They have the sha256 that the manifest and the log name. Every document has its link and date, and none is there twice. | `test_data.py`, `test_official_data.py`, `test_schemes.py` |
| Words and passages | "6,000" and "6000" are one word. No text is lost when a document is cut, and no passage is too long. | `test_text.py`, `test_chunk.py` |
| The four methods | Small examples worked out by hand. Equal scores go by the id of the document. BM25 agrees with a second, slow version on random texts. | `test_bm25.py`, `test_dense.py`, `test_hybrid.py` |
| The vectors | The saved files are unchanged and were made from the frozen passages by the pinned model. | `test_vectors.py`, `test_embed.py` |
| The measuring | Averages and ranges, worked out by hand. The draws are the same each time. | `test_metrics.py`, `test_bootstrap.py` |
| The scoring | What may be claimed and what not. A value is cut off and never rounded up, and a range is only made wider. | `test_evaluate.py` |
| The guard | No scoring before the rules are committed, and none for a changed file or another setting. No second run, also if the result file was deleted. | `test_guard.py` |
| After the test | What the analysis counts, worked out by hand, and that it makes no claim. The README holds exactly the numbers of the result file, and every other number in it is on a list. In "Where each method loses" each number, place and shared word is computed again. Nothing goes online if the result is missing, invented or made from other files. The page names the date of the exam, and how often it ran, as the log does. | `test_analysis.py`, `test_readme.py`, `test_page.py`, `test_guard.py` |
| The questions | Copied words, words of the title and a text that is there twice are flagged. The text is hidden while a question is typed. The tool does not even load a search. | `test_questions.py`, `test_write_questions.py` |
| The repository | Saved pages, private notes, caches and secrets stay out of git. | `test_repository_rules.py` |
| The browser | The same word rule, scores and order as in Python. What the page shows: every bubble of the answer sheet, every count, number and range, and the right scheme of each question, as the file says. Only the claims of the result file say who is better. | `test_web_index.py`, `web/src/**/*.test.ts(x)` |

**The same search twice.** The page has its own keyword search, in TypeScript. CI draws 300 lists of random
words from the documents and sends them through Python and through TypeScript. The top 10 must be the same:
documents, order, scores to the last digit, and passages. This is done for all four settings. The 100
questions take the same way. It prints only how many are the same.

**CI** runs all of this on every push to main: lint, tests, the check of the results, the comparison of the
two searches, and a build of the page. A second workflow puts the page online. It starts only by hand, runs
all of this first, and compares the built page with the result files, byte for byte.

## How we know that the tests can fail

A test that never fails proves nothing. So Claude Code put faults into the code on purpose, one at a time
and always in a copy, and ran the tests. A test has to fail for each fault. Some examples:

| Fault | What has to notice it |
|---|---|
| The range uses 90% and not 95% | The ranges worked out by hand |
| "Better" is allowed when the range touches 0 | The rule for claims |
| The guard forgets to look into earlier commits | The test that deletes the result file and tries again |
| A copy of 4 words is only found at 5 | The check of the wording |
| The title is left out of what the model reads | The test of the prefixes |
| The browser rounds in another way than Python | A score that lies very close to the middle between two values |
| One word of a frozen document is another one | The sha256 in the manifest |

This was done for every part in the table above, except the rules of the repository.

**What it found.** Some faults went through at first, and then the tests were made stricter. Three of them:

- The draws for the ranges had lost their fixed seed. The test asked twice and got the same draws, because
  the function remembers its answer. Now the memory is cleared in between.
- The list of Wikipedia's pages no longer asked for its second part. The made-up server of the test
  answered anyway. Now the test looks at the address.
- A document could stand in two pairs. The test had a second mistake in the same example, and that one was
  noticed.

**What still goes through.** Two faults, and both are harmless. The browser can add up the words of a
question in another order, which changes only digits that are rounded away. And one count that a script
prints on the screen is not tested.

**Two rules for this check.** First the unchanged copy has to pass. Otherwise a broken copy looks like a good
test. And the network is blocked. One fault removes the lock that keeps the building of the documents away
from the network, and in the first round that copy sent requests to Wikipedia's API.

The scripts for this check are not in the repository. So nobody can repeat it with one command, and this
page gives no count.

## Checks that were made once, by hand or with a second program

- **The scoring** was written a second time as a separate program and compared on random made-up data. It
  found that equal scores could be ordered by the last digit of a sum
  ([entry 18](decisions.md#2027-01-01-18-equal-scores-must-be-equal-for-the-computer-too)). Later it was
  compared on the 30 dev questions and on the 70 test questions. On the test one top 10 was different at
  first, and the mistake was in the second program
  ([entry 40](decisions.md#2027-01-02-40-the-test-was-scored-once)).
- **The official pages** were read a second time in another way, and all parts were the same. Both readings
  had the same gap: on one page the site's own small windows stood in the text. A look for their words
  found it
  ([entry 25](decisions.md#2027-01-01-25-small-windows-inside-a-part-are-left-out)).
- **The vectors** of a sample of passages were computed a second time in another way
  ([entry 29](decisions.md#2027-01-01-29-the-vectors-of-the-passages-are-saved)). So were the vectors of all
  100 questions.
- **The page** is opened in Chrome by a script, `npm --prefix web run look`. It looks at 360, 820 and 1280
  pixels, with a mouse, with the keyboard alone, with a slow index, with "reduce motion" and in the high
  contrast mode, and it uses axe, a program that looks for barriers. It runs on one computer and not in CI,
  because it needs Chrome. The first version of its check of the high contrast mode passed while the search
  box could not be read. A picture showed it. Then the check was made stricter, and it failed until the page
  was right.
- **The lines of the answer sheet** jumped by up to one pixel at the edges of its cells. No check saw it, but
  Vaibhav did, in a picture. Now the same script also measures the lines in a picture, on four kinds of
  screens. It fails for the old sheet.

## What is not tested

- The model does not run in CI. CI works from the saved vectors.
- The saved official pages are not in the repository. So CI cannot read them again. It checks the texts that
  were made from them.
- No program checks the page on a real phone or in Safari. Vaibhav opened the live page in both, by hand, on
  2 January 2027, and it looked fine.
- The order of the steps that put the page online is tested as text only. They ran twice on 2 January 2027,
  and each time the live page was then opened in Chrome, at 360 and 1280 pixels
  ([entry 42](decisions.md#2027-01-02-42-the-page-is-online),
  [entry 43](decisions.md#2027-01-02-43-the-answer-sheet-is-straight-and-online-changes-entry-41)). No test
  looks at it after that.
- No test can say whether a question is a good one, or whether its scheme is the only right answer.
