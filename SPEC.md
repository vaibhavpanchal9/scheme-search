# scheme-search: the plan

**What this file is.** The plan of this project and its rules. It was written on Friday 1 January 2027, before the documents were collected and before any question was written.

This is the public version. The timetable by the hour and personal notes are left out. A later change to a rule is a new entry in `docs/decisions.md`.

**Deadline: Sunday 3 January 2027, 23:59 Indian time.**

---

## 0. At a glance

| | |
|---|---|
| The question | Which kind of search finds the right Indian government scheme for a plain question? |
| The documents | About 250 Wikipedia articles on schemes, and about 80 official myScheme pages, saved by hand |
| The questions | 100, written by Vaibhav Panchal in his own words, English and Hinglish, each with the scheme that answers it |
| The methods | Keyword search (BM25), meaning search (embeddings), and both together |
| The honesty | Rules written before results. The 70 test questions are scored once. Every number comes from a file. |
| The result | A public repository, a README with the results, and a live page with a search box |
| Cost | ₹0. No account and no key is needed for the core. |
| Who builds | Vaibhav Panchal, with Claude. Section 16 says who does what. |

---

## 1. What the project is, in plain words

A person wants help from the government and does not know the name of any scheme.
They ask in their own words: "my father is a small farmer, is there any yearly money for him?"

A search has to find the right scheme. There are three common ways to search:

- **Keyword search (BM25).** It counts shared words. It is fast and simple, and it fails when the person uses other words than the document.
- **Meaning search (embeddings).** A small language model turns every text into a list of numbers. Texts with a similar meaning get similar numbers. It can match "yearly money for a farmer" with "income support to landholding farmer families".
- **Both together (hybrid).** The two rankings are merged.

This project **measures** which one works best on these documents, with questions nobody tuned the search on.
It is an evaluation project: the measuring is the product. The live page lets anyone try it.

---

## 2. What it will prove

Each claim has a proof that a stranger can check.

| # | Claim | Proof |
|---|---|---|
| 1 | The documents are fixed and legal to use | A manifest with every source link, date and sha256. An attribution file. A test. |
| 2 | The questions were written before any search ran on them | Their sha256 is in the log, in a commit that is older than every result |
| 3 | The methods were compared fairly | One script scores all of them on the same questions and writes the result files |
| 4 | The numbers are not over-read | Every number has a range (bootstrap). A sentence "A is better than B" appears only when the rule allows it. |
| 5 | Nothing was tuned on the test | Settings are chosen on 30 other questions. The test is scored once, and a guard refuses a second run. |
| 6 | It says where each method loses | A table by language and by source, and the questions every method missed |
| 7 | It is real software | Tests, CI on every push, one command that reproduces every number in a minute |
| 8 | It is deployed | A live page, built and put online by CI, whose search gives the same ranking as the tested code |

---

## 3. What is in, and what is out

**In, by the deadline**

- Two sets of documents in one collection.
- 100 questions, written by Vaibhav. The floor is 60.
- Four methods: title-only keyword search (a simple baseline), BM25, meaning search, hybrid.
- The evaluation, with ranges and a written rule for every claim.
- Tests, CI, README, decisions log.
- A live page on GitHub Pages: a search box that runs in the browser, the 100 questions with what every method returned, and the results.

**In, only if Sunday noon says go (section 11, the gate)**

- Live hybrid search for any question, served by a small API.

**Out. The README will say so.**

- Answers written by a language model. This project finds documents. It does not write answers.
- A second, larger model that re-orders the top results (a reranker).
- Hindi in Devanagari script. Questions are in English or in Hinglish with Latin letters.
- Any copy of myScheme made by a program.
- Advice. The page is a search test, not an official source.

---

## 4. The documents

### 4.1 Wikipedia articles (about 250)

- **What:** the pages in Wikipedia's category "Government schemes in India" and in its subcategories, one level down. A copy of the category page, read on 1 January, showed 114 pages directly in the category, and subcategories such as "Health programmes in India" (26), "Indian missions" (21) and "Social security in India" (16). The script counts the real number.
- **How:** Wikipedia's own API only. A User-Agent with a link to the author's GitHub profile. At most one request per second.
- **Left out by rule, not by taste:** pages whose title starts with "List of", redirects, and pages with less than 500 characters of text. The manifest counts each.
- **Licence:** CC BY-SA 4.0. The repository keeps the text, with title, link and revision id for every article, in `data/ATTRIBUTION.md`. Our file of these texts is under the same licence.

### 4.2 Official myScheme pages (target 80, floor 40)

Two facts about myscheme.gov.in, read on 1 January 2027:

- Its **copyright policy** says its material may be reproduced free of charge, if it is reproduced accurately, not in a misleading way, and with the source named. (https://www.myscheme.gov.in/copyright-policy)
- Its **terms of use** forbid bots, scraper tools and other software from reading or copying its pages without written permission. (https://www.myscheme.gov.in/terms-of-use)

So the rules are:

1. **Vaibhav saves the pages by hand, in a browser.** No script, no browser tool of Claude Code and no fetch ever opens myscheme.gov.in.
2. **Which pages:** the first 5 schemes that the site shows in each of its categories. The file name holds the category and the position. If the site has no such list, `docs/official_candidates.md` is used, which Claude Code writes from the Wikipedia titles.
3. **A pilot first:** 3 pages are saved, and Claude Code checks that its parser can read them. Only then the rest is saved.
4. **In the repository:** the text as it stands on the page, the link, and the date the page was saved. Nothing is reworded. The saved pages themselves stay out of git.
5. **On the live page:** every official passage shows its link, the date it was saved, and the words "it may have changed".

This is a plain reading of the site's policies, not legal advice. If a doubt comes up later, the way back is simple: the official texts leave the repository, and only their links and hashes stay.

### 4.3 One collection

- Each document has a `source`: `wikipedia` or `official`.
- Documents about the same scheme are tied together in `data/schemes.tsv`. Claude Code proposes the pairs by title, and Vaibhav confirms them.
- A question's right answer is **any document of its scheme**.
- Documents are cut into passages. A document's score is the score of its best passage.
- Everything is frozen with sha256 before the first question is written.

---

## 5. The questions

**Vaibhav writes all of them.** Claude Code writes none, and runs no search on any of them before they are frozen.

| Rule | Why |
|---|---|
| Go down `questions/order.md`, a shuffled list of the schemes, from the top | So the list decides, not a taste for famous schemes |
| One question for each scheme. Skip a scheme if it takes more than one minute to say what it gives and to whom. Write the reason. | Keeps the set honest and fast to write |
| Ask as a person who does **not** know the scheme's name. No name, no short form. | A name makes keyword search trivial |
| The writer's own words. No 4 words in a row from the document. | Copied words favour keyword search |
| An ordinary word may stay, even if it is also in the title: "pension", "farmer", "loan". | People use these words. Banning them would favour meaning search. |
| Add one detail that sets the scheme apart: who, how much, or for what | Two schemes must not fit one question |
| Every third question in Hinglish, with Latin letters | To see which method copes with it |

- **The file:** `questions/dev.tsv` and `questions/test.tsv`, with the columns `id`, `question`, `lang`, `scheme_id`, `note`.
- **The split:** the first 30 are **dev**, for choosing settings. The next 70 are **test**.
- **The check:** a script flags questions that share 4 words in a row with their document or use a word of the title. **Before** the freeze, the writer rewords every copied run of words, every name and every short form. An ordinary word may stay. The log says how many questions were flagged, and how many kept a word of the title.
- **The freeze:** the sha256 of each file goes into the log. After that no question changes. A wrong question stays and is named in the README.

---

## 6. The search methods

| Method | What it does | Fixed in advance |
|---|---|---|
| Title only | BM25 on the titles alone | A floor: how far names alone get |
| BM25 | Keyword search on the passages. Written for this project in about 50 lines, without a search library. | k1 = 1.2, b = 0.75 |
| Meaning search | A small multilingual model on the CPU. First choice: `intfloat/multilingual-e5-small`. | The model card is read before the download: the licence, the size and how texts must be prefixed. The model is named in the log before any question is scored. |
| Hybrid | Reciprocal rank fusion of BM25 and meaning search | k = 60 |

**Only two settings may be chosen, and only on the 30 dev questions:** the passage length (150 or 300 words), and whether the title is added to each passage. Nothing else is tuned.

The vectors of all passages and all questions are saved in `artifacts/` with their sha256. So CI reproduces every number without downloading the model.

---

## 7. How it is measured

- **For each question:** the place of the first right document in the top 10.
- **The numbers:** Recall@1, Recall@5, Recall@10 (was a right document in the top 1, 5, 10?) and MRR@10 (the average of 1 divided by that place). **MRR@10 is the main number.**
- **The range:** a bootstrap over the questions, 10,000 draws with a fixed seed, gives a 95% range for every number and for every difference between two methods.
- **Three views:** both sources together (the main table), Wikipedia alone, official pages alone. And two breakdowns: English against Hinglish, and by source of the first right document.

**Rules before results.** This log entry is committed before the test is scored:

1. The methods and the settings, chosen on dev, with their file hashes.
2. The claim rule: the README and the page say "A is better than B" only if the 95% range of their difference in MRR@10 on the test does not include 0. Otherwise they say "this test cannot tell them apart".
3. If the live page can run every method (Tier 2, section 8), its default is the best method **on dev**. The static page runs keyword search only, and it says so. The test only reports how each method did.
4. The test is scored **once**. The script refuses a second run. A later experiment gets its own file and the label "after the test".

**What 70 questions cannot show.** Small differences. The README says this in plain words, with the ranges.

---

## 8. The live page, and what "deployed" means

**Tier 1, by the deadline.** A static page on GitHub Pages, built and put online by CI.

- **A search box.** Keyword search runs in the visitor's browser, on a small index file. No server, no waiting.
- **The test, open to read.** Pick any of the 100 questions and see the top 5 of every method, with a mark at the right scheme.
- **The results.** The table with ranges, and what the numbers say, in the words the claim rule allows.
- **The sources.** Every result links to its Wikipedia article or its official page, with licence and date. One line says that this is a search test and not an official source.
- **The proof:** a test in CI runs all 100 questions through the browser's search code and through the Python code. The top 10 must be the same. Until the test is scored, this check uses the 30 dev questions only.

**Tier 2, only after the gate on Sunday 12:00.** A small API that runs hybrid search for any question. The page then offers all methods live, and shows "waking" while a free host starts. The host is chosen and its free limits are checked on Sunday, before any line is written. Render's free size is probably too small for this model.

Tier 1 alone is a deployed, working project. Tier 2 is extra.

---

## 9. Rules for the work

These are the rules for Claude Code. They are also in `CLAUDE.md`.

1. **Ask before** any install, any download, any push, and anything that deletes. Commits inside a stage are allowed by the message that starts the stage.
2. **Never open myscheme.gov.in:** no script, no browser tool, no fetch.
3. **No secret is needed** for the core. If Tier 2 needs a token, it lives only in the host's settings or in GitHub's secrets.
4. **Rules before results.** A decision goes into `docs/decisions.md` and is committed before the thing it decides. An old entry is never rewritten.
5. **Numbers only from files.** Every number in the README and on the page comes from `results/`, written by a script. A test holds them to the files.
6. **No search runs on the test questions** before the log entry of section 7, and they are scored once. Before that entry only the wording check of section 5 reads them. It compares words and runs no search.
7. **Fast and small.** One stage at a time. Stop at its "done when". Reports of at most 15 lines. Plain searches, no background readers.
8. **Simple language** in every document. Short sentences.
9. **Nothing is claimed that is not built.** What is missing is named in the README.

---

## 10. The repository

```
scheme-search/
  README.md   SPEC.md   CLAUDE.md   LICENSE   requirements*.txt
  schemesearch/      fetch_wikipedia.py  parse_official.py  corpus.py  chunk.py
                     bm25.py  dense.py  hybrid.py  metrics.py  bootstrap.py  evaluate.py  cli.py
  data/              wiki.jsonl  official.jsonl  schemes.tsv  manifest.json  ATTRIBUTION.md
  questions/         order.md  GUIDE.md  dev.tsv  test.tsv
  artifacts/         vectors of passages and questions, with sha256
  results/           dev_*.json  test.json  tables
  docs/              decisions.md  testing.md  saving_official_pages.md
  tests/
  web/               the live page: Vite, React, TypeScript
  .github/workflows/ci.yml

Not in git:
  official_raw/      the official pages, as saved by hand (section 4.2)
  cache/             the raw answers of Wikipedia's API
```

- **Python:** 3.12, on the Mac and in CI. Packages: numpy, sentence-transformers for the vectors only, pytest, ruff. No vector database: exact search is fast at this size.
- **Web:** the same tools and versions as the author's earlier project `pune-aqi`, and the same way of deploying from CI.
- **Tests:** the metrics and BM25 against small examples worked by hand; the bootstrap with a fixed seed; the manifest's hashes; the question files' format; the guard around the test; README numbers against the result files; the browser's search against Python's.
- **One command** rebuilds every result from the saved vectors. A second command recomputes the vectors, for a machine that has the model.

---

## 11. The stages, in order

| Stage | What is done | Done when |
|---|---|---|
| 0 | Folder, git, virtual environment, `CLAUDE.md`, CI with one test | The first push is green |
| 1 | Fetch, clean and freeze the Wikipedia articles. Check the 3 pilot pages. | `data/wiki.jsonl` and its manifest are committed |
| 1b | Parse the official pages. Propose the pairs, and Vaibhav confirms them. Cut into passages. Freeze everything. Write `questions/order.md`. | Both sources are frozen, with their hashes in the log |
| 2 | Metrics, bootstrap, BM25 and fusion, all with tests on small examples. The command line search. Vaibhav writes dev questions 1 to 30. | Tests are green in CI, and `dev.tsv` is frozen |
| 3 | The model: a yes for the download, then the vectors for all passages, saved with hashes | The vectors are saved |
| 4 | Choose the two settings on dev. Start the page: the search in the browser and its check against Python. Vaibhav writes test questions 31 to 100. Then the wording check. | Dev results are in files, and `test.tsv` is frozen with its hash in the log |
| | **The log entry of section 7** | It is on GitHub **before** any test result |
| 5 | Score the test, once. Result files, tables, the README's number test. | `results/test.json` is committed |
| 6 | Where each method loses. README and docs in plain words. | CI is green |
| 7 | The page: the 100 questions, the results, the sources. Deploy from CI. | The page is live |
| 8 | A check from a fresh copy. The tag v1.0. | A stranger can clone, test and reproduce |

**The gates**

- **Friday night:** documents frozen, tools tested, 30 dev questions frozen.
- **Saturday night:** the results are final, and the page is live with a working search box.
- **Sunday 12:00, for Tier 2:** go only if everything above is done and CI is green. The answer, yes or no, is written in the log.
- **Sunday 20:00, the freeze:** after this only wording is fixed.

---

## 12. What is cut first, if time runs short

1. Tier 2, the live API.
2. Official pages: from 80 down to 40.
3. The page's view of the 100 questions. The search box and the results table stay.
4. Questions: from 100 to 80, then to 60 (20 dev and 40 test).

**Never cut:** frozen documents with their licences, questions frozen before scoring, dev apart from test, the test scored once, numbers only from files, tests and CI, a README that names what is missing.

---

## 13. What can go wrong, and what we do then

| Risk | What we do |
|---|---|
| Wikipedia's API refuses or is slow | Take the main category alone. It has over 100 pages. |
| The saved official pages cannot be read by the parser | Try the browser's other save format. If that fails, copy the text of 40 pages by hand. If that fails by Friday 19:00, the official pages stay out and the README says so. |
| The model is too big or too slow to download | Choose a smaller one on Friday night, before any question is scored, and write it in the log |
| The questions take longer | The floor is 60 |
| Two schemes fit one question | Write a detail that sets the scheme apart. After scoring, such cases are listed and no label is changed. |
| The ranges are wide and no method wins | That is a result. The README says "this test cannot tell them apart", and says what it would take. |
| A doubt about the official texts | They leave the repository. Links and hashes stay. |

---

## 14. Done means

At 23:59 on Sunday all of these are true:

- [ ] The repository is public, and CI is green on main.
- [ ] `data/` holds both sources with manifest, hashes and attribution.
- [ ] The questions are in the repository, and their hashes are in a commit older than every result.
- [ ] `results/test.json` exists, written once, and the README's numbers equal it (a test holds this).
- [ ] The README says in plain words what was found, with ranges, and what is not built.
- [ ] The live page works: a search returns documents with links to their sources.
- [ ] The tag v1.0 is set.

---

## 15. After the deadline, not before

A reranker. Answers written by a language model, each with its source. More official pages, with written permission from myScheme. Hindi script. A second model for comparison. More questions, so the ranges get narrower.

---

## 16. Who does what

| Who | What |
|---|---|
| Vaibhav Panchal | Decides what is built and approves the rules. Saves the official pages by hand. Writes every question. Confirms which documents belong to the same scheme. Approves every install, download and push. |
| Claude, an AI by Anthropic | Helped to write this plan. Writes the code, the tests and the first draft of the documents, in Claude Code and under the rules of section 9. Reviews the report of each stage in a separate chat. |

No AI writes or rewords a question.

---

## 17. Words

| Word | Meaning |
|---|---|
| Passage | A piece of a document, 150 or 300 words long |
| BM25 | A keyword score: rare shared words count more, long passages count less |
| Embedding, vector | The list of numbers a model gives for a text |
| Hybrid, fusion | Merging two rankings into one |
| Recall@5 | The share of questions with a right document in the top 5 |
| MRR@10 | The average of 1 divided by the place of the first right document, 0 if it is not in the top 10 |
| Dev, test | Questions for choosing settings, and questions for the final score |
| Bootstrap range | The range a number moves in when the questions are drawn again and again |
| Hinglish | Hindi written with Latin letters, mixed with English |

---

## 18. Small choices, with a default

| Choice | Default | When it is needed |
|---|---|---|
| The name | `scheme-search` | Before the first push |
| The licence of the code | MIT | Stage 0 |
| The look of the page | Plain and calm: one accent colour, large readable type | Stage 7 |
| The licence of the questions | CC BY 4.0 | Stage 5 |
