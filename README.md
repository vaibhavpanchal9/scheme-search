# scheme-search

scheme-search measures which kind of search finds the right Indian government scheme for a question in
plain words.

**Live page:** [`vaibhavpanchal9.github.io/scheme-search`](https://vaibhavpanchal9.github.io/scheme-search/)

![The first screen of the page. It looks like the form of an exam, on pink paper, with the headline "Which
search finds the right scheme?". Below it stand the three sentences of the result. Then comes the answer
sheet: one row for each of the four searches, and one bubble for each of the 70 test questions. A full bubble
means that the right scheme was at place 1. Under the sheet is the box of the keyword
search.](docs/page.png)

This is a search test and not an official source. It is not connected to myScheme or to the Government
of India.

## What was found

<!-- results: written by schemesearch/readme.py, not by hand -->

70 test questions, 282 documents. The texts were cut into passages of at most 300 words, with the title added.

- **Meaning search and BM25: this test cannot tell them apart.**
- **Hybrid search is better than BM25.**
- **Hybrid search and Meaning search: this test cannot tell them apart.**

| Method | MRR@10 | At place 1 | In the first 5 | In the first 10 |
|---|---|---|---|---|
| Title-only search | 0.021 (0.004 to 0.044) | 0.000 (0.000 to 0.000) | 0.057 (0.014 to 0.115) | 0.071 (0.014 to 0.143) |
| BM25 | 0.472 (0.367 to 0.579) | 0.400 (0.285 to 0.515) | 0.585 (0.471 to 0.700) | 0.614 (0.500 to 0.729) |
| Meaning search | 0.547 (0.445 to 0.646) | 0.442 (0.328 to 0.558) | 0.671 (0.557 to 0.772) | 0.800 (0.700 to 0.886) |
| Hybrid search | 0.553 (0.450 to 0.657) | 0.471 (0.357 to 0.586) | 0.685 (0.571 to 0.786) | 0.742 (0.642 to 0.843) |

MRR@10 is the main number. The others say how often the right scheme stood there.
In brackets: the 95% range. Only the three sentences above are claims.

More: [all tables](results/test_tables.md), [where the methods differ](results/test_analysis.md),
and [every question with its top 10](results/test.json).

<!-- end of results -->

## Where each method loses

These are observations on the 70 test questions, and no claims. The examples were picked by hand, after the
test.

- **Title-only search.** For 66 of the 70 questions it does not have the right scheme in the first 5. The
  questions are written as a person asks who does not know its name. In the three examples below it does not
  have it in the first 10 either.
- **BM25.** Question 49: "I have chewed gutka for ten years and want to stop. Is there a government place that
  gives counselling and medicine to quit?" The right scheme is *Tobacco cessation clinics in India*. BM25 does
  not have it in the first 10, and meaning search has it at place 1. The person uses other words than the
  document. They share only "for", "and", "to", "is" and "a".
- **Meaning search.** Question 47: "We live in a mud house and have never owned a pucca one. Does the centre
  give money or cheaper loan interest to build a first house?" The right scheme is *Pradhan Mantri Awas
  Yojana*. Meaning search does not have it in the first 10, although both texts say "house", "build", "loan"
  and "interest". BM25 has it at place 1, and hybrid search at place 7.
- **Hybrid search.** Question 49 again. It can lose what one search alone has found: meaning search has the
  right scheme at place 1, and hybrid search does not have it in the first 10.
- **All four.** For 11 of the 70 questions no search has the right scheme in the first 10. Of these 11, 10 are
  in Hinglish. Of all 70, 23 are. An example is question 51: "Papa ke paas 2 acre zameen hai. Suna hai kisano
  ko saal me 3 baar 2000 rupay bank me aate hain, kaise milega?" The right scheme is *Pradhan Mantri Kisan
  Samman Nidhi*.

[The analysis](results/test_analysis.md) lists every question that all four miss. It also compares BM25,
meaning search and hybrid search, question by question.

## How it works

**The documents.** There are 282: 215 articles of the English Wikipedia and 67 official pages of
[myScheme](https://www.myscheme.gov.in/). A script fetched the articles through Wikipedia's API. The
official pages were saved by hand, because the site's terms forbid bots.

**The questions.** Vaibhav Panchal wrote 100 questions, as a person asks who does not know the name of
the scheme. Every third one is in Hinglish: Hindi in Latin letters, mixed with English. The first 30
(*dev*) choose two settings, and the other 70 (*test*) are the exam.

**The four methods.**

1. **Title only.** Keyword search that reads nothing but the titles. It is the floor: it shows how far
   names alone get.
2. **Keyword search (BM25).** It looks for the words that a question shares with a document, and rare
   words count more. It fails if a person uses other words than the document.
3. **Meaning search.** A small language model turns each text into a list of numbers, and texts with a
   similar meaning get similar numbers. So "money for a farmer" can match "income support". The model is
   `intfloat/multilingual-e5-small`.
4. **Both together (hybrid).** It merges the two rankings by their places. A document that stands high in
   both comes out on top.

**The score.** For each question we look for the first right document in the top 10. First place gives
1 point, second place 1/2, third place 1/3, and no place in the top 10 gives 0. The average is called
MRR@10, and it is the main number.

## Why the numbers can be trusted

Every decision stands in a [log](docs/decisions.md), with its date and its reason. An old entry is never
changed. A correction is a new entry, such as [entry 12][e12].

- **The rules were written before the results.** How the search and the measuring work is in
  [entry 11][e11]. What is scored, and which sentences are allowed afterwards, is in [entry 17][e17].
- **The documents were frozen before the first question.** [Entry 28][e28] names the sha256 of each file,
  which is its fingerprint. A test fails if one of them changes.
- **The test is scored once.** A guard refuses to start before the rules are committed, and it refuses a
  second run ([entry 17][e17]).
- **Every number has a range.** It shows how far the number could move with other questions. "A is better
  than B" is written only if the 95% range of their difference does not include 0. Otherwise it says "this
  test cannot tell them apart".
- **CI computes every result again.** It does so on each push, from the saved vectors
  ([entry 29][e29]), and compares each number with the saved one.

What the tests hold, and how we know that they can fail, is in [docs/testing.md](docs/testing.md).

## What is weak or missing

- **Up to 6 of the 75 saved places.** The plan was to save the first 5 schemes of 15 categories. At 6
  places the name of the file did not fit the scheme inside. So the saved page may not be the one that the
  site showed there. No page was chosen by its content ([entry 22][e22]).
- **The steps of a second way to apply.** 2 official pages offer both "Online" and "Offline". Only the
  steps of the way that was open are in the text ([entry 15][e15]).
- **Facts that stand only in tables.** Wikipedia's plain text has no tables and no info boxes. What an
  article says only there cannot be found.
- **Only 70 test questions.** Small differences between the methods cannot be seen. Three claims are made
  from the same test, each with its own 95% range. So the chance that at least one of them is wrong is
  higher than for a single claim.
- **BM25 was not tested at its own best setting from dev.** One setting was chosen for all searches, by the
  best average of BM25 and meaning search on the 30 dev questions. For BM25 alone, another setting had a
  higher MRR@10 there: 0.386 with passages of 150 words and no title, against 0.336 with the chosen setting
  ([the numbers](results/dev_choice.json)). With 30 questions this can be chance.
- **One person wrote all the questions.** Other people ask in other ways.
- **The text was not hidden while the questions were written.** They were prepared outside the tool that hides
  it, and entered afterwards. All of them passed the same check of the wording before the freeze
  ([entry 39][e39]).
- **Some documents are not about one scheme.** A few are overview pages, laws or organisations. For a
  question about one of them, other documents can fit as well. Only the documents of its own scheme count
  as right ([entry 37][e37]).
- **The search box on the live page is keyword search only.** Meaning search and hybrid search need the model,
  and there is no server for it.
- **No second model sorts the best results again.** Such a model is called a reranker. It reads the question
  and a document together. It was not built, so this project cannot say what it would change.
- **No Hindi letters.** The questions are in English or Hinglish. The keyword search does not read Hindi
  letters at all.
- **No written answers.** The project finds documents. It writes no answer and gives no advice.
- **A pair of documents can be missing.** If two documents describe the same scheme, both count as right.
  One such pair was found by comparing names and openings. Nobody read all texts in full
  ([entry 27][e27]).

## How to run it

You need Python 3.12. These commands are for macOS and Linux.

```
git clone https://github.com/vaibhavpanchal9/scheme-search.git
cd scheme-search
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
```

Then run the tests, compute every saved result again and compare it, and try the keyword search:

```
.venv/bin/python -m pytest -q
.venv/bin/python -m schemesearch.evaluate check
.venv/bin/python -m schemesearch.cli "a question"
```

**The page** needs Node 26. The second command writes the index of the search, and what Python finds with it.
The third one checks the page: lint, types, tests, the same search as in Python, and a build.

```
npm --prefix web ci
.venv/bin/python -m schemesearch.web_index check
npm --prefix web run check
```

This shows the page with made-up data, and it says so at the top. The command prints the address to open, and
Ctrl+C stops it.

```
npm --prefix web run dev
```

And this shows it with the real results. It writes the real files, builds the page, checks that the built page
is the real one, and then prints the address.

```
.venv/bin/python -m schemesearch.page write
npm --prefix web run build
.venv/bin/python -m schemesearch.page check
npm --prefix web run preview
```

**The vectors** are in `artifacts/`, so nobody has to make them again. Whoever wants to needs about
1.6 GB on the disk. On another computer the last digits can differ. The second command fetches the model, and
the third one writes the files in `artifacts/` again.

```
.venv/bin/python -m pip install -r requirements-model.txt
.venv/bin/python -m schemesearch.embed download
.venv/bin/python -m schemesearch.embed passages
```

## Who did what

| Who | What |
|---|---|
| Vaibhav Panchal | Decides what is built and approves the rules. Saves the official pages by hand. Writes every question. Confirms which documents belong to the same scheme. Approves every install, download and push. |
| Claude, an AI by Anthropic | Helped to write the plan. Writes the code, the tests and the first draft of the documents, in Claude Code and under the rules of the plan. Reviews the report of each stage in a separate chat. |

No AI writes or rewords a question. The plan is [SPEC.md](SPEC.md), and the rules for the questions are in
[questions/GUIDE.md](questions/GUIDE.md).

## Licences

- **The code:** [MIT](LICENSE).
- **The questions** in `questions/`: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), by Vaibhav
  Panchal.
- **The Wikipedia texts** in `data/wiki.jsonl`:
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). They were written by the contributors of
  Wikipedia.
- **The official texts** in `data/official.jsonl`: the source is myScheme. Its
  [copyright policy](https://www.myscheme.gov.in/copyright-policy) allows to reproduce them accurately and
  with the source named. They may have changed since they were saved.
- **The model:** MIT. It is not in this repository.
- **The typeface of the page**, Archivo: [SIL Open Font License](web/src/fonts/OFL.txt).

[data/ATTRIBUTION.md](data/ATTRIBUTION.md) names every article and every page, with link and date.

[e11]: docs/decisions.md#2027-01-01-11-how-the-search-and-the-measuring-work-before-their-code
[e12]: docs/decisions.md#2027-01-01-12-a-comma-inside-a-number-is-dropped-corrects-choice-1-of-entry-11
[e15]: docs/decisions.md#2027-01-01-15-official-pages-with-online-and-offline
[e17]: docs/decisions.md#2027-01-01-17-the-scoring-its-claims-and-the-guard-of-the-test
[e22]: docs/decisions.md#2027-01-01-22-the-saved-pages-and-five-names-that-did-not-fit
[e27]: docs/decisions.md#2027-01-01-27-the-pairs-are-decided-and-how-the-list-of-schemes-is-made
[e28]: docs/decisions.md#2027-01-01-28-the-documents-are-frozen
[e29]: docs/decisions.md#2027-01-01-29-the-vectors-of-the-passages-are-saved
[e37]: docs/decisions.md#2027-01-02-37-how-the-100-questions-were-written
[e39]: docs/decisions.md#2027-01-02-39-how-the-questions-were-prepared-adds-to-entries-16-and-37
