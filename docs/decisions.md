# Decisions

Every decision of this project, with its date and its reason. New entries go at the end.
An old entry is never rewritten: a correction is a new entry that names the old one.

## 2027-01-01 (1): the plan, the name, the licence of the code

The plan is `SPEC.md`, written on 1 January 2027. The deadline is Sunday 3 January 2027, 23:59
Indian time. The name stays `scheme-search`. The code is under the MIT licence. Name and licence
are the defaults of SPEC.md, section 18.

## 2027-01-01 (2): Python 3.12 on the Mac

The Mac has three versions of Python: 3.15.2, 3.14.10 and 3.12.16. The virtual environment `.venv`
uses 3.12.16.

Reason: CI runs 3.12, so the Mac and CI run the same version and install the same packages.
Python 3.12 is also old enough that the packages of stage 3 (the model) have ready builds for it.
For 3.15 this was not checked.

## 2027-01-01 (3): the packages

Installed into `.venv` with Vaibhav's yes: `pytest` 9.2.0 (the tests), `ruff` 0.17.8 (the lint) and
`numpy` 2.6.0 (the maths, needed from stage 2). The requirements files name these exact versions.

Reason for exact versions: the Mac and CI must run the same code, also next month.

Fetching and cleaning the documents use only Python's standard library. Reason: fewer packages to
trust and to explain, and anyone can rebuild the documents with plain Python.

`requirements.txt` holds what the search and the evaluation need to run. `requirements-dev.txt`
adds what checks the code. The model's packages get their own file in stage 3, because CI does not
need them: CI works from the saved vectors.

## 2027-01-01 (4): the saved official pages stay out of git

`official_raw/` is in `.gitignore`. The pages that Vaibhav saves by hand stay on his Mac.

Reason: SPEC.md section 4.2 says that the repository holds only the text of an official page, its
link and the date it was saved. A page saved as a single file holds the whole page, not only its
text. Section 10 of SPEC.md listed the saved pages as part of the repository. That was a mistake,
and it is corrected there today.

What follows from it:

- The manifest keeps the sha256 of each saved page. So the text in the repository can be tied to
  one exact saved file, by anyone who has that file.
- No test may need the saved pages. The parser is tested on a small made-up page in `tests/`.
- Two tests hold the rule: `official_raw/` stays in `.gitignore`, and git tracks no file in it.

When this rule arrived, three commits existed and nothing was pushed. None of them holds a saved
page: `git log --all -- official_raw` printed nothing, and the folder was still empty.

## 2027-01-01 (5): PyTorch fits this Mac and Python 3.12

Stage 3 needs PyTorch. Checked today, before anything of it is installed:

- The Mac: Apple M4 (arm64), 10 cores, 16 GB of memory, macOS 27.3.1, 36 GiB of disk free.
- `pip index versions torch`, run in `.venv`, names 2.16.0 as the newest version that pip accepts
  for this Mac and Python 3.12.
- PyPI's file for it is `torch-2.16.0-cp312-cp312-macosx_14_0_arm64.whl`, 125.0 MB. It asks for
  Python 3.11 or newer and macOS 14 or newer.

So the choice of entry (2) stands: Python 3.12, the same as CI. Nothing of PyTorch is downloaded
yet. That waits for Vaibhav's yes in stage 3.

## 2027-01-01 (6): the public plan, and three changed rules

`SPEC.md` is now the public version of the plan. It leaves out the timetable by the hour and
personal notes. The longer first version stays on the author's Mac, in `private/`, outside git.
`SPEC.md` is the plan: where the two differ, `SPEC.md` wins.

The two versions were compared line by line. Three rules changed, on purpose. This was before the
documents were fetched and before any question was written:

1. **Section 5, the words of a title.** Before: a question that uses any word of its scheme's title
   is reworded. Now: an ordinary word may stay, such as "pension", "farmer" or "loan". Names, short
   forms and 4 words in a row are still reworded. Reason: people use these ordinary words. A full
   ban would take away what keyword search works with, and so it would favour meaning search.
2. **Section 7, point 3, the default method of the live page.** Before: the best method on dev. Now:
   the best method on dev only if the page can run every method (Tier 2). Reason: the static page
   runs keyword search only. It cannot offer a method that it does not have, and it says so.
3. **Section 9, rule 6, who may read the test questions.** Before: no script reads them before the
   log entry of section 7. Now: the wording check may read them, and no search may run on them.
   Reason: section 5 needs that check before the freeze, so the two sections contradicted each
   other. The check compares words and runs no search. The proof in section 8 follows from this:
   until the test is scored, the comparison of the browser's search with Python's uses the 30 dev
   questions only.

No other rule is lost. One step of the first version is not in `SPEC.md`: Vaibhav sees a picture of
the page before it goes online. It is a step of the work and no rule of the measuring, so it is kept
in `CLAUDE.md`.

The local commits were rebuilt before the first push, into one commit for stage 0. Reason: the first
version of the plan was in them. So entry (4), which speaks of three commits, describes commits that
were never public. Nothing that was public has been changed.

## 2027-01-01 (7): how the Wikipedia articles are fetched, cleaned and left out

Written before the fetch. SPEC.md section 4.1 gives the rules. This entry says how the code reads them.

**Which pages.** Articles in "Category:Government schemes in India" and in its subcategories, one
level down. Only articles count: no templates, portals or talk pages. An article that is in several
of these categories counts once.

**How it asks** (`schemesearch/fetch_wikipedia.py`):

- Only Wikipedia's own API. The User-Agent holds the full link to the author's GitHub profile.
- One request at a time, and one second of rest after every answer. So there is never more than one
  request per second.
- After the answer 429 ("too many requests") it stops and waits: one minute, then two, then three, or
  longer if Wikipedia says so. After five such answers in a row it gives up. The same holds when the
  API says that its servers are behind. Any other error stops the script at once.
- The text and the revision id of an article come in the same request. So they belong together.
- Every raw answer stays in `cache/wikipedia/`, outside git. A change to the cleaning needs no second
  fetch.
- A run stops before it makes more than 400 requests.

**What counts as text** (`schemesearch/corpus.py`). Wikipedia's own plain text version of the
article. It has no tables and no info boxes. Reason: it needs no parser of our own for Wikipedia's
page language, and every step after it can be explained. The price: facts that stand only in a table
are missing. From this text we remove:

- the sections "See also", "References", "Notes", "External links" and others of that kind. Reason:
  "See also" is a list of other schemes' names, so an article would match a search for a different
  scheme.
- headings that have no text under them, because their table is gone.
- characters that show nothing. Special spaces become normal spaces.

**What is left out**, each page under the first rule that fits: redirects, titles that start with
"List of", and articles with less than 500 characters. The characters are counted after the
cleaning, because that is the text the search will see. The manifest counts and names them all.

If the texts show that the cleaning must change, that is a new entry here, before the documents are
frozen.

## 2027-01-01 (8): the official pages can be read, and how

Vaibhav saved three pilot pages by hand in Chrome as "Webpage, Single File" (.mhtml): one each from
agriculture, education and health. All three can be read, so this way of saving stays.

**How they are read** (`schemesearch/parse_official.py`). The page gives each part of a scheme its
own id. We keep seven parts: details, benefits, eligibility, exclusions, application process,
documents required, and the questions with their answers. None of the three pilot pages has the part
"exclusions". That name is a guess, so an unknown part with a heading is reported and not lost in
silence. We leave out the list of links, the site's menus and its small windows. Nothing is
reworded.

**The check.** A second reading, written in a different way, cut the same parts out of the page code
and compared them letter by letter, without spaces. All 18 parts of the three pages were the same.

**Which pages, in detail.** The first 5 schemes of each category, in the site's own order, without a
filter. A scheme that is already saved under another category is not saved again, and no sixth one
takes its place. Reason: so the site's order decides, and nobody's taste. If a page is saved twice,
it counts once, by its address.

**The file name** is `category_position_short-name.mhtml`. Category and position must be there. The
short name is for the eye, so capitals and brackets in it are fine. The guide for saving is
`docs/saving_official_pages.md`.

## 2027-01-01 (9): one addition to the cleaning

Entry (7) said that a change to the cleaning is a new entry. This is the one change.

Footnote marks such as `[1]` are removed. Wikipedia's plain text should not have them, but a few
texts do. Other words in square brackets stay, because they belong to the sentence.

This was seen in the raw answers in the cache, before the documents were frozen and before any
question was written. No second fetch was needed.

## 2027-01-01 (10): three more headings that are only lists of sources

Vaibhav found a list of sources that the cleaning had left in: "Additional reading" in the article
"Kudumbashree". The look for such headings had been made when 181 of the 224 texts were fetched, and
it was not repeated at the end. It is repeated now, on all of them. It looked at the names of the
headings, and also at lines that look like a source. Two more were found: "Further consideration" in
"Nikshay Poshan Yojana" and "Published works" in "Maharashtra Arthik Vikas Mahamandal".

All three headings are dropped now. Each stands in one article only, so no other text changes. Lists
of a scheme's own results stay, such as the books of the "National Translation Mission".

The files in `data/` are built again from the same raw answers. The documents are not frozen yet, and
no question is written yet.

## 2027-01-01 (11): how the search and the measuring work, before their code

Vaibhav's seven choices for stage 2, written before the code and before any question exists. Under
each one, "in detail" says what the code does where the choice leaves something open.

**1. Words.** Accents are removed, everything is lowercase, and a word is a run of a-z and 0-9. No
stop words and no stemming. The browser's search must be able to do exactly the same.

- In detail: the text is taken apart into letters and accents (Unicode NFD), and the signs U+0300 to
  U+036F are dropped. So "Yojanā" becomes "yojana". Python and a browser both have this step.
- What follows: "6,000" is the two words "6" and "000", and "farmer's" is "farmer" and "s". Words in
  Hindi letters are no words for the keyword search. Documents and questions are treated alike.

**2. Passages.** Whole sentences, at most 150 or 300 words, no overlap. A line end also ends a
sentence. A sentence longer than the limit is cut at the limit. A title that is added does not count.

- In detail: a word is a word of choice 1. A passage takes sentences as long as they fit, also across
  a line end. A sentence ends at ".", "!" or "?" before a space and a capital letter. So "Rs. 6,000"
  is not cut in two. "Dr. Singh" can be cut, but only if a passage is full just there.
- A cut inside a long sentence falls on a space, so a number such as "1,00,000" stays whole.
- A passage is a piece of the document, letter for letter. Nothing is lost between two passages.

**3. BM25 over passages.** k1 = 1.2, b = 0.75, idf = ln(1 + (N - n + 0.5) / (n + 0.5)). Each
different word of the question counts once.

- In detail: N is the number of passages, n the number of passages with the word. A word adds
  idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * length / average length)), where tf says how often the
  word is in the passage. If the title is added, its words count in tf and in the length.
- Title-only search is the same formula. Each title is then one passage.

**4. Ranking.** A document gets the score of its best passage. A document that shares no word with the
question is not ranked. Ties go by doc_id.

- In detail: doc_ids are compared as text, from small to large. Meaning search shares no words by
  design, so it ranks every document.

**5. Hybrid.** Add up 1 / (60 + place) from the two document rankings. A document that is missing from
a ranking gets nothing from it.

- In detail: the first place is 1. The whole rankings are merged, not only their top 10.

**6. Bootstrap.** 10,000 draws of the questions with replacement, a fixed seed, the same draws for all
methods, and the range from the 2.5 to the 97.5 percentile.

- In detail: the seed is 20270101. The range of a difference comes from the differences question by
  question. For a part of the questions, such as Hinglish, the draws are made from that part alone.
  Between two values the percentile is read on a straight line, as numpy does by default.

**7. The two settings on dev.** One choice for all methods: the pair (passage length, title or not)
with the highest average MRR@10 of BM25 and meaning search. On a tie, the shorter passages, then no
title.

**No search on the real documents is shown before the questions are frozen.** Reason: whoever has seen
what a search finds writes other questions. The tests use small made-up documents.

## 2027-01-01 (12): a comma inside a number is dropped (corrects choice 1 of entry 11)

Entry (11) made two words of "6,000": "6" and "000". Now the comma inside a number is dropped before
the words are made. So "6,000" is the word "6000", and "1,00,000" is the word "100000".

Reason: people type "6000" in a question. With entry (11) that question could not match "6,000" in a
document. 140 of the 215 articles have at least one number with such a comma. The change was made
before any question existed.

The pattern for the comma is the same in Python and in JavaScript:

    (\d),(?=(?:\d{2,3},)*\d{3}(?!\d))

In words: a comma after a digit, if groups of two or three digits follow and the last group has
exactly three. It fits the Indian way (1,00,000) and the western way (100,000). Lists stay lists:
"17,18" and "2019,2020" stay two numbers each.

- In detail: in Python the pattern reads only the digits 0 to 9, because JavaScript does the same. The
  order of the steps is: accents, commas, small letters, words.
- What it changes in the 215 articles: 673 numbers. Only one other pair of digits has a comma between
  them, in the years "2007-08,08-09", and it stays as it is.
- What it cannot tell: two numbers of a list without a space, such as "500,600", become one. All 68
  places in the articles that have this shape were read, and each one is an amount.
- A number such as "1,00,000" now counts as one word for the length of a passage. Before, it was three.

Everything else in entry (11) stays.

## 2027-01-01 (13): the model for meaning search, and how it is used

Written before the code of stage 3. No vector of a real document is made before the documents are
frozen in stage 1b.

**The model** is `intfloat/multilingual-e5-small`, the first choice of SPEC.md section 6. The exact
revision is pinned: `614241f622f53c4eeff9890bdc4f31cfecc418b3`. Read on its page before the download:

- Licence: MIT. It is open to everyone, without an account.
- Only the files that are needed are downloaded: the weights once, as `model.safetensors` (470.64 MB),
  the tokenizer and the small settings files. The same weights in other formats are left out.
- Vaibhav's conditions for the yes were the MIT licence and less than 2 GB in all.

**The packages** are `torch` 2.16.0 and `sentence-transformers` 6.3.0, in a file of their own,
`requirements-model.txt`. Only a machine that makes vectors needs them. CI does not install them, and
no test in CI needs the model.

**How a text becomes a vector:**

- "query: " stands before each question and "passage: " before each passage. The model was trained with
  these words, and its page asks for them in every language. An added title comes after the prefix.
- Average pooling: the vector of a text is the average of the vectors of its tokens. A token is a
  piece of a word. Then the vector is brought to length 1.
- On the CPU. Reason: every computer has one, so anyone can repeat it.
- The model reads at most 512 tokens. What is longer is cut off at the end. After the freeze, the
  passages that are longer are counted for all four settings, and the numbers go into this log.

**How vectors are compared:**

- The score is the dot product. For vectors of length 1 it says how much they point the same way.
- Scores are computed with 64-bit numbers and rounded to 6 decimals before the ranking. Reason: two
  computers can differ in the last digits. With the rounding, the Mac and CI give the same order.
- A document gets the score of its best passage, and ties go by doc_id, as in entry (11).

**The saved vectors** go into `artifacts/`, with a list that holds the sha256 of each file, the sha256
of the texts they were made from, the model and its revision. So nobody can mix up the vectors of one
setting with the passages of another: the program refuses them.

## 2027-01-01 (14): the model is on the Mac, and what was checked

Packages and model together take about 1.6 GB on the disk. Only the eight files of entry (13) were
downloaded. `transformers` 5.27.1 and `tokenizers` 0.23.3 are pinned too, because they decide how a
text is cut into tokens.

Checked with the real model, on a few made-up sentences and with the network blocked:

- The file of weights has the sha256 that its page names.
- The vectors are the same as vectors made by hand with average pooling and length 1. The largest
  difference in any number was 0.000000015.
- A second run gives exactly the same vectors. If a text goes in alone and not with others, a number
  changes by 0.0000001 at most. So the saved vectors count, and the order of the texts is fixed.
- A text of more than 512 tokens is cut off there: a change after that place changes nothing.
- The first version of the token counter counted a space at the end of a text as one token more than
  the model does. Now the counter is the model's own tokenizer.

This check is no result of the project. No real document and no question of Vaibhav was used, and
nothing was chosen by it.

## 2027-01-01 (15): official pages with "Online" and "Offline"

Some official pages offer two ways to apply, "Online" and "Offline". Chrome saves only the one that is
open. Vaibhav decided: such a page is saved once, as it opens. So the other way to apply is missing in
our text, and the README will say so. Who can apply and what they get is complete.

## 2027-01-01 (16): the tool for writing the questions

Written before its code. The tool is `python -m schemesearch.write_questions`. Vaibhav writes every
question. The tool shows, asks, checks and saves. It writes no question and proposes no words.

**What it does**

1. It goes down `questions/order.md` and shows the next scheme: title, link and about 250 words of
   text, and more if asked.
2. A scheme can be skipped with a short reason. Skips go into `questions/skipped.tsv`.
3. Before the question is typed, the screen is cleared. Title and text are hidden while Vaibhav
   writes, so that he does not copy words. He can look again, and then they are hidden again. Every
   third question is in Hinglish: numbers 3, 6, 9 and so on.
4. The question is checked at once. Flagged are 4 words in a row from the scheme's documents, and
   words of the title. Small words such as "of", "for" and "the" are not flagged.
5. It saves after every question. Questions 1 to 30 go into `dev.tsv`, 31 to 100 into `test.tsv`.
6. It runs no search and shows no search result. A test holds that it does not even load the search.

**In detail**

- If a scheme has an official page and an article, the official page is shown first, because it says
  first what is given and to whom. The check reads all documents of the scheme.
- A word is a word of entries (11) and (12), so "6000" in a question and "6,000" in a document are the
  same. The list of small words is in `schemesearch/questions.py`. Single letters count as small.
- 4 copied words in a row must be reworded: the tool does not save them. Only if all four are small
  words they are not flagged. A word of the title can be kept if it is an ordinary word. A name or a
  short form may not be kept. The tool cannot tell these apart, so that is Vaibhav's decision.
- The column `note` holds "kept: ..." with the kept words, and "reworded" if an earlier version was
  flagged. So the log can later say how many questions were flagged and how many kept a word.
- The column `lang` is `en` or `hinglish`. A question with Hindi letters is not saved.
- The tool reads `test.tsv` to go on where it stopped. This is part of the wording check that SPEC.md
  section 9, rule 6 allows. It compares words and runs no search.

**The files it needs** come with stage 1b. `data/schemes.tsv` has one line for each document, with the
columns `scheme_id` and `doc_id`. In `questions/order.md` each scheme is a line such as
"1. `scheme-id` Title".

## 2027-01-01 (17): the scoring, its claims, and the guard of the test

Written before its code, and before any question exists. The program is `schemesearch/evaluate.py`.

**What is scored.** Four methods: title-only search, BM25, meaning search, hybrid. For each question
and method the file holds the top 10 and the place of the first right document. A right document is
any document of the question's scheme. Then come the averages of Recall@1, @5, @10 and MRR@10, each
with its range.

**Claims** are made for three pairs only: meaning search against BM25, hybrid against BM25, and hybrid
against meaning search.

- A claim is read from the 95% range of the difference in MRR@10 on the test. If the range does not
  include 0, it says "A is better than B". Otherwise it says "this test cannot tell them apart".
- Title-only search is a floor. It is shown, and nothing is claimed about it.
- On dev the three differences are shown with their ranges, and no claim is made.
- Three claims are made from one test, each with its own 95% range. So the chance that at least one of
  them is wrong is higher than for a single claim. The README will say this.

**The views** show numbers with ranges. No differences and no claims are made from them.

- By source: "Wikipedia alone" and "official pages alone". The collection then holds only the
  documents of that source, the searches are built again for it, and only the questions count that
  have a right document there.
- By language: the English and the Hinglish questions, each searched in the whole collection.
- Where the first right document comes from: for each method the share of questions where it is an
  article, an official page, or not in the top 10.

**On dev** all four settings are scored, one file for each: `results/dev_passages_150.json` and so on.
`results/dev_choice.json` holds the choice by the rule of entry (11), choice 7. Dev is scored only if
the sha256 of `dev.tsv` stands in the committed log. So the questions are frozen first.

**The guard of the test.** `evaluate.py test` runs only if all of this is true:

1. The committed version of this log has an entry with "before the test is scored" in its heading.
   That is the entry of SPEC.md section 7.
2. This entry names the sha256 of `questions/test.tsv` as the file is now.
3. This entry names the chosen setting, in the form "chosen setting: `passages_150`", and it is the
   one in `results/dev_choice.json`.
4. `results/test.json` does not exist, and no earlier commit has it either. So deleting the file does
   not open the test again.

The same guard stands before the step that makes the vectors of the test questions.

**Repeating a result is not a second run.** `evaluate.py check` computes every result file again, with
the settings that stand in it, and says whether each number is the same. It writes nothing and accepts
no other setting. CI uses it, and anyone who wants to check the numbers.

**Numbers.** The files hold 6 decimals, and claims and choices are read from these. The tables show 3
decimals. A value is cut off there and not rounded up, and a range is only ever made wider.

## 2027-01-01 (18): equal scores must be equal for the computer too

A correction in the code of entry (11), written before any question exists. No result changes.

The rule is "ties go by doc_id". The code could break it. In hybrid search the places 3 and 80 give
exactly the same points as the places 24 and 30. But a computer keeps only about 16 digits of 1/63, so
the two sums can differ in the last one. Then that digit decides, and not the doc_id. BM25 has the same
problem when it adds the same numbers in another order. It is rare: with 2,000 pairs of random
rankings, the top 10 of hybrid search was another one in 1 case.

- **Hybrid search** now adds exact fractions.
- **BM25 and title-only search** now round each score to 6 decimals before ranking, as meaning search
  does since entry (13). This also helps another computer, or JavaScript on the page, to give the same
  order.

It was found by computing the scoring a second time with a separate program, on random made-up data.

## 2027-01-01 (19): the keyword search in the browser, and its check against Python

Written before its code. This is the first part of the page (SPEC.md, stage 4). It has no design, no
text and no deploy yet.

**The tools** are those of an earlier project of Vaibhav, `pune-aqi`, with the same versions: React,
Vite, Vitest, TypeScript, Biome. Its lock file is taken over, so also the packages behind them are the
same. No package may run a script while it is installed.

**The index file** is written by Python (`schemesearch/web_index.py`) with the same BM25 class that
the scoring uses. The browser only reads it.

- It holds k1, b, the average length, the documents (doc_id, title, link, source), the passages with
  their lengths, and for each word the passages that have it and how often.
- It holds the idf values, so the browser computes no logarithm. Two computers can differ in the last
  digit of a logarithm. An idf depends only on the number of passages that have the word. So the file
  has one value for each such number, and not one for each word. This makes it smaller.
- The setting, such as `passages_150`, must be named. There is no default, because dev chooses it.
- The file is not in git. It is made new from `data/` each time, so it cannot be out of date.

**The search in TypeScript** (`web/src/search/`) takes the same steps as Python, in the same order:
the words of entries (11) and (12), BM25, the best passage of each document, ties by doc_id.

- Each score is rounded with `Number(score.toFixed(6))`, as Vaibhav decided. Like Python's `round`, it
  looks at the exact value of the number. `Math.round(score * 1e6) / 1e6` multiplies first, and that
  product has an error of its own. One difference stays: if a score lies exactly in the middle between
  two values, Python takes the even one and JavaScript the larger one. The check below would show it.
- doc_ids are compared as text. They may hold ASCII characters only, and the script that writes the
  index refuses others. Python and JavaScript order all other characters in different ways.

**The check** runs in CI, and whenever it is asked for:

- Python draws 300 lists of 1 to 12 random words from the documents, with the fixed seed 20270101. The
  words are taken as they stand in the text, such as "Rs.6,000," or "farmer's". So the word rule is
  checked too. Half of the lists come from the running text, where common words are frequent. The
  other half come from the list of different words, where most are rare.
- For each list the top 10 must be the same: the same documents in the same order, the same scores to
  the last digit, and the same best passage.
- All four settings are checked with the same 300 lists. So it does not matter which one dev chooses.
- It prints only how many lists are the same. What was found stays in a file that git ignores. Nobody
  reads it, because no search result may be seen before the questions are frozen.

The check of SPEC.md section 8 with the real questions comes later, when they are frozen.

## 2027-01-01 (20): the first version of the page, with made-up data

Written before its code. The page is built now and filled later. It is not put online yet.

**The data.** The page reads two files: `index.json` (entry 19) and `test.json`, which is
`results/test.json` as `evaluate.py` writes it. The questions, the places and the claims stand in
`test.json`.

- For now both files are made up. `tests/made_up_page.py` invents schemes, documents, questions and
  vectors, and sends them through the real scripts. So the format is the real one. A test makes the
  files again and compares them with the ones in `web/made-up/`.
- Both made-up files hold `"made_up": true`. Then the page says at the top and at the table that
  everything is invented. The real scripts never write this mark. Later only the files are swapped.
- Each document in the index also gets what its source line needs: `revision_id` for a Wikipedia
  article, `saved_on` for an official page (the date as 2027-01-01).

**What the page says about the test.**

- The table shows the four methods in a fixed order, each number with its 95% range. Values are cut off
  after 3 decimals and ranges are only made wider, as in entry (17).
- The best number is not marked, by bold type or colour. That would be a claim.
- The only sentences about who is better are the three claims in `test.json`. The page writes none.
- It says that the search box runs the keyword search only, and that nothing typed is sent anywhere.

**The search box.**

- It shows 5 documents, and 5 more on request. For each: title, source, link, the best passage, and the
  licence or the saving date. Official pages also say "it may have changed".
- The passage is shown as a piece of about 45 words, where most of the question's words are, letter for
  letter. A button shows the whole passage.
- The question's words are marked, but not small words such as "for" and "the". These count in the search
  too, and marking them would only make the text hard to read.
- The index is fetched after the page is drawn. Whoever asks before it is there gets the answer as soon
  as it is.

**The look.** White, large type, one accent colour: a dark blue, `#1b3a6b`. No green, no emblem, no flag
colours, so that nobody takes the page for myScheme or another official site. The typeface is the one
of the visitor's system, so no font is loaded. Nothing moves.

**The checks.** Vitest tests the parts with the made-up files, and CI builds the page. On the Mac, a
script opens the built page in the installed Chrome at 360 and 1280 pixels. It takes pictures, looks
for faults with axe, and uses the page with the keyboard alone.

## 2027-01-01 (21): small words are marked if nothing else matches (adds to entry 20)

Entry (20) leaves small words unmarked. The first look at the page showed a result without any mark: it
was found only through "with" and "a". A visitor cannot see why it is there. So if a passage holds no
other word of the question, its small words are marked after all.

## 2027-01-01 (22): the saved pages, and five names that did not fit

Vaibhav saved 75 pages: the places 1 to 5 in all 15 categories. All of them can be read.

In 5 files the short name did not fit the scheme inside. They are renamed by the scheme inside. Category
and number stay, and the files themselves do not change.

| Name before | Name now |
|---|---|
| `banking_4_mahila-samruddhi-yojana` | `banking_4_loan-foreign-study` |
| `business_2_term-loan-gskvn` | `business_2_virasat-ka-samvardhan` |
| `business_3_micro-finance-shg` | `business_3_meghalaya-sericulture-weaving` |
| `business_4_swayam-saksham-yojana` | `business_4_mahila-samruddhi-yojana` |
| `social_3_tuition-sahay-yojana` | `social_3_virasat-ka-samvardhan` |

A sixth one, `science_1`, was called `sukhatme-award-statistics` and held "Market Development
Assistance". Vaibhav had renamed it himself before.

**What this means.** At these 6 places the saved page may not be the one that the site showed there. So
"the first 5 schemes of each category" may be wrong at up to 6 of 75 places. The README will say so. No
page was chosen by its content. For the test this does no harm: a question belongs to a scheme, and not
to a place in a list of the site.

## 2027-01-01 (23): how data/official.jsonl is built

Written before its code, `schemesearch/official.py`.

- One line for each scheme: `doc_id`, `source` ("official"), `title`, `url`, `saved_on`, `text`. The
  doc_id is "official-" and the last part of the address.
- The text is the seven parts of entry (8), in the order of the page, each with its own heading.
  Nothing is reworded or left out. Only what entry (8) names is not taken: menus, links, small windows.
- A page that was saved more than once counts once, by its address. The first saving gives the date. If
  two savings of one address have different texts, the script stops.
- The manifest names every saved file with its sha256, address, date, category and number, also the ones
  that count only once. So anyone who has the files can check them. The files stay out of git.
- The manifest also marks the pages that offer a second way to apply, whose steps are missing
  (entry 15).
- `data/ATTRIBUTION.md` names the source, its copyright policy and the dates.

## 2027-01-01 (24): which documents belong to one scheme

Written before the pairs are looked for. The rule is Vaibhav's:

- Two documents belong together only if they describe the same scheme: under the same name, a short form,
  or an earlier name.
- A part of a bigger scheme is a scheme of its own. So is the same kind of help in another state.
- Pairs are looked for between the two sources, and also inside Wikipedia.

Claude Code compares titles, short forms, earlier names and the opening of the texts, and proposes the
pairs. Vaibhav decides each one. No search of this project is used for it.

`data/schemes.tsv` then has one line for each document. The `scheme_id` is the doc_id of the scheme's
official page, or else of its first article.

## 2027-01-01 (25): small windows inside a part are left out

Entry (23) says that small windows are not taken. On one page of 67, the "Indira Gandhi National
Disability Pension Scheme", the site puts its windows inside the part "Application Process". So seven
lines such as "You need to sign in before applying for schemes" and "Apply Now" stood in the text.
Neither of the two readings of entry (8) could see that, because both took the whole part. A look for
the words of such windows in all texts found it.

Each part has one heading of its own. Only on this page a part has more, and all of them belong to the
windows or to the button. So every further heading inside a part is left out. No other text changes.

## 2027-01-01 (26): the name of a place may stay in a question

Written before the first question. The rule is Vaibhav's. It adds to SPEC.md section 5 and to entry (16).

The name of a state or a place counts as an ordinary word. It may stay in a question, even if it is in
the title. Reason: people say where they live, and it sets two similar schemes apart.

The tool flags such a word like every word of the title. The writer keeps it with `k`, and it stands in
the column `note`. So the log can later count these questions too. Four words in a row from the
document are still a copy, also if one of them is a place.

## 2027-01-01 (27): the pairs are decided, and how the list of schemes is made

**The pairs.** By the rule of entry (24), Claude Code proposed 12 cases, and Vaibhav decided each one.

- Together: "Kanyashree Prakalpa", the official page and the article. Same name, same state, same two
  payments.
- Apart, because the one is a part of the other: PM Awas Yojana and PM Gramin Awas Yojana. The
  disability pension and the National Social Assistance Scheme. The immunization page of Uttarakhand
  and the Universal Immunisation Programme.
- Apart, because a new scheme replaced the old one or took it in: Swarna Jayanti Shahari Rozgar Yojana
  and Deen Dayal Upadhyaya Antyodaya Yojana, which was the most doubtful case. Rashtriya Madhyamik
  Shiksha Abhiyan and the National Education Mission. Rashtriya Swasthya Bima Yojana and Ayushman
  Bharat.
- Apart, because they are different schemes: PM Garib Kalyan Yojana and PM Garib Kalyan Anna Yojana.
  Kishori Shakti Yojana and Sabla. Jal Jeevan Mission and Jal Shakti Abhiyan. Foster care in Goa and
  the Integrated Child Protection Scheme. Wells in Gujarat and the SC, ST Sub-Plan of Andhra Pradesh.

What was compared: all titles, short forms and openings, and the sentences about renaming, replacing or
merging. Nobody read all texts in full. So a pair can be missing.

**What this means for the scores.** Only the documents of a question's own scheme count as right. If a
search finds the bigger scheme and not its part, it counts as wrong. SPEC.md section 5 asks for a
detail in each question that sets the scheme apart.

**The files**, written by `schemesearch/schemes.py`:

- `data/schemes.tsv`: one line for each document, sorted by scheme_id, the document that gives the id
  first.
- `questions/order.md`: all schemes, sorted by scheme_id and then shuffled by Python's
  `random.Random(20270101)`. Articles that describe no single scheme, such as "Pensions in India", are
  in the list too. They are skipped by the rule of the guide, with the reason written down.

## 2027-01-01 (28): the documents are frozen

282 documents, 281 schemes: 215 articles of Wikipedia and 67 official pages. No question is written yet.
Only the check of entry (19) has searched in them, with random words, and it shows nobody what it finds.

From now on no document, no pair and no place in the list changes. A test compares these four files with
this table. If a mistake is found later, it stays and is named in the README.

| File | sha256 |
|---|---|
| `data/wiki.jsonl` | `e23b93302852ef2e892d54ae4dbbb790662b0c43966c382c19e12946a74cb6bd` |
| `data/official.jsonl` | `a7378f9ba94b27ffaf715e08a39d04a5898dc1afb63cca9d99309c695799840c` |
| `data/schemes.tsv` | `3f5453139b1c22f10ed7ec3c3ca7508f34b3669543d5ce16563ccd27001f8ff6` |
| `questions/order.md` | `115759c0b01c2cd5f3e4f4dc0f6789a84378ca2794495cb881527ee2700af410` |

**Passages that are too long for the model** (entry 13). It reads at most 512 tokens and does not see
what comes after. Keyword search reads the whole passage.

| Setting | Passages | Longer than 512 tokens | The longest, in tokens |
|---|---|---|---|
| `passages_150` | 1715 | 0 | 376 |
| `passages_150_title` | 1715 | 0 | 379 |
| `passages_300` | 894 | 8 | 730 |
| `passages_300_title` | 894 | 10 | 733 |

So with 300 words the meaning search misses the end of about 1 passage in 100. Nothing is changed
because of this. Dev chooses between the settings, as entry (11) says.

## 2027-01-01 (29): the vectors of the passages are saved

Made after the freeze, from the frozen passages, by the way of entry (13): four files in `artifacts/`,
together 8.0 million bytes. `artifacts/vectors.json` names the sha256 of each file and of its texts.

Checked: for each setting a sample of 32 passages, with the longest ones in it, was computed a second time
with the average made by hand. The largest difference in any number was 0.0000002 or less. A test in CI
holds the files to the frozen passages, without the model.

No question was compared with them. `questions/` is now also under the rule that git changes no line
ends, because its files are frozen by their sha256 too.

## 2027-01-01 (30): the page after Vaibhav's first look (changes entry 20)

Written before the change. The data stay made up, and the page is not online yet.

- **Author.** Under the headline stands "by Vaibhav Panchal", with a link to the GitHub profile.
- **The finding comes first.** The three claims of `test.json` stand above the search box, with a link to
  the numbers. They stand only there. The section with the numbers keeps the rule for a claim and the
  three differences behind the sentences.
- **A chart of MRR@10** stands above the table. One row for each method, in the fixed order: a dot for the
  value and a line for its 95% range, on an axis from 0 to 1. One colour for all, and no mark for the
  best. The table is its text version. The page says that overlapping lines do not decide anything: a
  claim looks at the difference, question by question.
- **The table.** MRR@10 comes first, because it is the main number. The other columns have plain words,
  with the technical name below: "at place 1" (Recall@1), "in the first 5" (Recall@5), "in the first 10"
  (Recall@10).
- **All questions, in two groups:** the test questions, and the dev questions that only served to choose
  the settings. The dev questions come from a third file, `dev.json`. It is the file that `evaluate.py`
  writes for dev with the chosen setting. The page shows no average of it, because the settings were
  chosen on these questions. So their numbers would look too good.
- **"How it was made"** says who did what, and links to the part of the README about what is weak or
  missing.
- **The width.** On a wide screen everything stands in one centred column of 880 pixels. Running text
  stays a little narrower, because very long lines are hard to read.

The made-up `index.json` and `test.json` do not change. The made-up dev questions ask about the same
invented schemes.

## 2027-01-01 (31): no two questions may have the same text (adds to entry 16)

Written before the change of the code, and before the freeze of `dev.tsv`.

Vaibhav found a gap in the tool: question 1 had the same text as question 2, and nothing flagged it. Two
equal questions for two schemes cannot both be right, and one of them would count twice.

- The tool refuses a text that another question already has, and names that question. It cannot be kept
  with `k`. The check of all saved questions refuses it too. Both look at `dev.tsv` and `test.tsv`
  together.
- "The same text" means: the same words in the same order, by entries (11) and (12). So a capital letter
  or a question mark does not make another question.
- A refused double does not count as "reworded". That word stays for copied words and words of the title,
  as in entry (16).

## 2027-01-01 (32): the 30 dev questions are frozen

Vaibhav wrote all 30. No search has run on any of them. From now on no dev question changes. If a mistake
is found later, it stays and is named in the README.

| File | sha256 |
|---|---|
| `questions/dev.tsv` | `d0d63c77a3e180ed1d6b136b493a736e8d50946f26ffd8b211c520a9bbd39a71` |

- **The schemes** are the first 30 of `questions/order.md`. None was skipped. 20 questions are in
  English and 10 in Hinglish: every third one.
- **The check of the wording:** 1 of 30 questions was flagged while it was written (number 26). It was
  reworded, and it kept one ordinary word of the title ("english"). No question kept the name of a place.
  Now nothing is flagged.
- **A double:** question 1 first had the same text as question 2. Vaibhav wrote question 1 again before the
  freeze. So its line is the last one of the file. By the rule of entry (31) this does not count as
  reworded. Now no two questions have the same text.

## 2027-01-01 (33): Vaibhav sees the results of dev only after test.tsv is frozen

Written before dev is scored. The rule is Vaibhav's.

The 70 test questions are not written yet. Whoever knows what a search found, or which method was ahead,
writes other questions. So until the sha256 of `questions/test.tsv` stands in this log:

- Claude Code shows Vaibhav no number, no ranking and no example of dev, and does not say which method was
  better. It only says whether the steps worked.
- Vaibhav does not open `results/`, and no search runs for Vaibhav on the real documents.
- The files of dev are on GitHub before that, because the order of the commits is the proof. CI computes
  them again, and prints only "the same" or "DIFFERENT".
- The log names the chosen setting, which is only the length of the passages and whether the title is
  added. It does not say how any method did.

## 2027-01-01 (34): dev is scored, and the setting is chosen

Done after the freeze of entry (32) was committed and pushed. The vectors of the 30 questions were made by
the way of entry (13). Then all four settings were scored by entry (17).

The chosen setting: `passages_300_title`. It is the one that choice 7 of entry (11) gives, and it counts for all
methods. Nothing else is tuned. By entry (33) this entry says nothing about how any method did.

| File | sha256 |
|---|---|
| `artifacts/questions_dev.npy` | `80efd79591f4d8e6bd1196da6185865941f703756d96b458ac9b0390c2aa100f` |
| `results/dev_choice.json` | `3eb37000390f91d38b35b586dcf706ae76c365539b5b1b6b46a6c6e4ab562329` |
| `results/dev_passages_150.json` | `3bf644103aa313da9cee6acebf30adcc751e77e45b1b7b61326e8538b2000db4` |
| `results/dev_passages_150_title.json` | `0b2cc25b63339ee10474f1b93e715455258124d4dedf61d80e7091af01d7b470` |
| `results/dev_passages_300.json` | `098402c43d6a6f76438bf4c373e5dd88472944447432a475626809e2a4377535` |
| `results/dev_passages_300_title.json` | `b1d092f18c5cddc3c36848efe071b43ec2effd73943ac16250c62bd781251e7e` |
| `results/dev_tables.md` | `8a23f9dec322c34865fadbb80f9c9ffeb772a96f1ef2799a8cff182a81379d88` |

Checked, each with "yes" or "no" as the only answer:

- `evaluate.py check` computed all result files again. They are the same.
- A second program, written separately, scored dev too. It shares only the cut passages and the saved
  vectors with the first one. For every question, method and setting it finds the same place of the right
  scheme and the same top 10, and by the rule it chooses the same setting.
- The vectors of the 30 questions were made a second time, with the average made by hand. No number
  differs by 0.000001 or more.

## 2027-01-01 (35): the analysis of the test, fixed before the test

Written before its code. The test questions are not finished, and no test result exists. So nobody can
choose what to look at by what looks good. The code is tested with made-up data only.

`python -m schemesearch.analysis` reads `results/test.json` and writes `results/test_analysis.md`. From
`data/` it takes only the titles of the schemes. The file has three parts:

1. **By language and by source.** Two tables, one for MRR@10 and one for "in the first 5" (Recall@5). The
   rows: all questions, English, Hinglish, only Wikipedia's documents, only official pages. The last two
   are the views of entry (17): the collection holds only that source. Each row names its number of
   questions, and each value has its 95% range.
2. **Missed by every method.** The questions where none of the four searches has a right document in the
   top 10. With the question, its language and the right scheme.
3. **The three pairs of entry (17).** For each pair: how many questions have a right document in the top 5
   with both, with only the first, with only the second, and with none. Then the questions of the two
   middle groups, each with both places.

**No claim is made from it.** The groups are small, and there are many of them. So some will look
interesting by chance. The file says this at its top. The only claims are the three of entry (17).

Nothing is left out because of what it shows. A later look at something else gets its own file and the
label "after the test".

## 2027-01-01 (36): how the numbers get into the README and onto the page

Written before its code.

**What counts as the real result.** One function in `guard.py` decides, for the analysis, the README and the
page. It says no if one of these is not true:

1. `results/test.json` exists, is about the test, and has no mark that it is made up.
2. The sha256 of every file that it was made from is the one of the file here now. So an invented file
   without its mark is refused too.
3. The committed log has the entry "before the test is scored", and it names this `test.tsv`.
4. Its setting is the one that dev has chosen.

**The README.** `python -m schemesearch.readme` writes the part "What was found" between two markers: the
three claims word for word, and the table of the four methods with ranges. Nobody writes there by hand.
Tests hold it:

- Between the markers stands exactly what the script writes. Before the test, that is "Comes after the
  test."
- Outside the markers every number is on a list in the test, and the counts come from the files. So no
  number of a result can stand there.
- After the test the README may not say any more that the test has not run.

**The page.** `python -m schemesearch.page write` makes the three files of the real page: the index for the
chosen setting, `test.json`, and the dev file of the same setting. After the build, `page check` compares
each of them with the built page, byte for byte.

**The workflow** `page.yml` publishes on GitHub Pages. It starts only by hand, never with a push, because
Vaibhav sees a picture of the real page before it goes online. Its order: is the result real, then all
checks of `ci.yml`, then the build and `page check`, and only then the deploy.

**The browser's search.** SPEC.md section 8 promises that its check against Python uses the questions too.
From now on it uses the 30 dev questions, and the test questions only if `results/test.json` exists. It
prints only how many are the same.

## 2027-01-02 (37): how the 100 questions were written

Written before the freeze of `questions/test.tsv`. The first three points are what Vaibhav says.

- Vaibhav wrote all 100 questions, without any AI.
- Before the freeze Vaibhav repaired two questions in the tool. Question 38 had copied words. Question 50
  had a word of the title without a note. So their lines are the last two of `questions/test.tsv`.
- No scheme was skipped. This also holds for the few overview pages, laws and organisations in the list.
- What follows from the last point: for a question about an overview page, a law or an organisation, other
  documents can fit as well. Only the documents of its own scheme count as right. The README names this
  under "What is weak or missing", and part 6 of entry (38) says what happens with such a case.

## 2027-01-02 (38): the 70 test questions are frozen, and the rules before the test is scored

Written, committed and pushed before any search has run on a test question.

**1. The questions.** Vaibhav wrote all 70, numbers 31 to 100: 47 in English and 23 in Hinglish. From now on
none of them changes. A wrong one stays and is named in the README.

| File | sha256 |
|---|---|
| `questions/test.tsv` | `00729d5e71aeda40e124592b72ae7b8b672fe86b6cbfca47059d970df58f6bb8` |

- Skipped schemes: 0, so there is no `questions/skipped.tsv`.
- The check of the wording, counted from the column `note`: 12 of 70 questions were flagged while they were
  written. 5 were reworded, and 8 kept a word of the title, 2 of these the name of a place. Question 38
  is not in these numbers, because its `note` is empty: an earlier version had copied words, see entry
  (37). Now nothing is flagged, and no two of the 100 questions have the same text.

**2. The methods and the setting.** Title-only search, BM25 (k1 = 1.2, b = 0.75), meaning search with
`intfloat/multilingual-e5-small`, and hybrid search (k = 60), as in the entries (11) to (13) and (18).
All of them use the chosen setting: `passages_300_title`. Dev has chosen it by choice 7 of entry (11), see
entry (34).

| File | sha256 |
|---|---|
| `data/wiki.jsonl` | `e23b93302852ef2e892d54ae4dbbb790662b0c43966c382c19e12946a74cb6bd` |
| `data/official.jsonl` | `a7378f9ba94b27ffaf715e08a39d04a5898dc1afb63cca9d99309c695799840c` |
| `data/schemes.tsv` | `3f5453139b1c22f10ed7ec3c3ca7508f34b3669543d5ce16563ccd27001f8ff6` |
| `questions/order.md` | `115759c0b01c2cd5f3e4f4dc0f6789a84378ca2794495cb881527ee2700af410` |
| `questions/dev.tsv` | `d0d63c77a3e180ed1d6b136b493a736e8d50946f26ffd8b211c520a9bbd39a71` |
| `artifacts/passages_150.npy` | `1d1293bdbba3eefdda764f7fa0e4433fb9b1782b398a5755f8c0917639738a21` |
| `artifacts/passages_150_title.npy` | `36831886c281288e3e5d32a284d8b8b5dbd3047b2a1fd71ba2dae7dd62dfc354` |
| `artifacts/passages_300.npy` | `9036666abe7844e98978412663f2adfad90f50f94bbe04886ce4177b19cb2b0f` |
| `artifacts/passages_300_title.npy` | `8f57eba4e857a1aabb9c0cce2bbe84e4f8f083f7eb7882dee3d70767d2d1364b` |
| `results/dev_choice.json` | `3eb37000390f91d38b35b586dcf706ae76c365539b5b1b6b46a6c6e4ab562329` |

The code is the one of commit `fbc4f244990c2f6d0e022a85057f24c8cf451e82`. Until the test is
scored, nothing in `schemesearch/` changes, except for such a correction as part 6 allows.

**3. What may be claimed.** For the three pairs of entry (17): "A is better than B" only if the 95% range of
their difference in MRR@10 on the test does not include 0. Otherwise: "this test cannot tell them apart". The
README and the page take these sentences word for word from `results/test.json`.

**4. What is looked at besides.** Only the views of entry (17) and the analysis of entry (35). No claim is
made from them.

**5. The live page.** The static page runs keyword search only, and it says so. If Tier 2 is built, its
default is the method with the highest MRR@10 on dev with the chosen setting. The result of the test does not
change that.

**6. The test is scored once.**

- The order: this entry is on GitHub. Then the vectors of the 70 questions, then
  `python -m schemesearch.evaluate test`, then `evaluate check`, the analysis and the README.
- If the program stops with an error before `results/test.json` is there, the error is corrected and
  written into the log, and the test starts again. Nothing of the stopped run is looked at. The correction
  may only make the program run. It changes nothing in the methods, the setting or the rules.
- If a mistake in the code is found after the scoring, `results/test.json` stays as it is, and the
  README names the mistake. The corrected numbers get their own file with the label "after the test". If a
  number changes, the README shows both results side by side. A claim stays only if both results support it.
- If a search finds a document that also answers a question but does not belong to its scheme, the
  place stays as it is and no label is changed. The README may name such cases.

**7. When Vaibhav sees the results of dev.** From this entry on, as entry (33) says.

## 2027-01-02 (39): how the questions were prepared (adds to entries 16 and 37)

Written before any search has run on a test question. In the words of Vaibhav:

The questions were prepared outside the tool and entered afterwards. So the tool did not hide the text while
they were written. Before the freeze all 100 questions passed the same check of the wording.

## 2027-01-02 (40): the test was scored, once

Done after entry (38) was on GitHub, and in the order of its part 6. The code is the one that entry (38)
names. Nothing in `schemesearch/` was changed. The program stopped with no error. Before it, one command had
a typing mistake of Claude Code in the shell. So no program started, and no file was written.

| File | sha256 |
|---|---|
| `results/test.json` | `65b7ac25498d51d381adc58705006285243c14b3eff591afa5182ca354d86668` |
| `results/test_tables.md` | `d2c5fce571c7e131789545315d62f2db6fe413386d0866ab3777107042a20aa4` |
| `results/test_analysis.md` | `cc845f7cae07b7f20f3240de0d78aa4e0652f38dbef223156d9c3aad113cfb12` |
| `artifacts/questions_test.npy` | `65c149b3689c408d3e5f5d5095b6fa8be30395e37318939500f7b57c0641f08b` |

The three claims, word for word from `results/test.json`:

- Meaning search and BM25: this test cannot tell them apart.
- Hybrid search is better than BM25.
- Hybrid search and Meaning search: this test cannot tell them apart.

Nothing else is claimed. All numbers are in the files above.

**Checked:**

- `evaluate check` computed all result files again. They are the same.
- A second program, written separately, scored the test too. It shares only the cut passages and the saved
  vectors with the first one. It finds the same places, the same top 10, the same numbers and ranges, also by
  language and by source, and the same three claims.
- In its first run one top 10 was different: question 51, keyword search, places 8 and 9. The mistake was in
  the second program. It made "12" out of "1,2", against the rule of entry (12). That changed one word in 2
  of the 894 passages. With the rule of entry (12) in the second program all is the same.
- The vectors of the 70 questions were made a second time, with the average made by hand. No number differs by
  0.000001 or more.

## 2027-01-02 (41): the page becomes an answer sheet (changes entries 20 and 30)

Written before its code. The page is still not online.

**The choice.** Three directions were drawn as pictures, with the real data: an answer sheet, shapes, and an
exam night. Vaibhav chose the answer sheet, with the layout of the exam night, where more fits on the first
screen. The drafts of the two others are not in the repository.

**The idea.** The test is an exam. The four searches are the students, and the test questions are the exam. So
the page looks like the form of such an exam, with bubbles filled by pencil.

**What changes:**

- **The look.** Pink paper, lines in a darker pink, and pencil black. Before, it was white with one dark blue,
  in one column of 880 pixels. The typeface is Archivo. Its file is in `web/src/fonts/` with its free licence,
  the SIL Open Font License, and nothing is loaded from another server.
- **The answer sheet.** One row for each search, in the fixed order, and one bubble for each test question. The
  bubble shows if the right scheme was at place 1, at place 2 to 5, at place 6 to 10, or not in the first 10.
  The last column counts the questions with the right scheme in the first 5. Everything comes from `test.json`.
  The sheet shows what happened. It makes no claim, and no row stands out.
- **One question is one column.** A click anywhere in it opens the question, with the first 5 documents of
  every search, and the column is marked in all four rows. On a phone each search has lines of 10 bubbles.
- **Hinglish questions** have a small mark next to their number, and a legend says what it is. The page writes no
  sentence about them, because that would be a claim.
- **The search box stands directly under the sheet.** Next to it stands for how many test questions the keyword
  search has the right scheme in the first 5, and that the right one can be missing. The page counts this from
  `test.json`. Below the box stands what was asked for last: the open question, or the results of a search.
- **The three example questions are gone.** A button at the open question searches with it instead.
- **All questions** stand in a list, ten at a time. The dev questions stay apart.

**What stays.** The three claims word for word, and no other sentence about who is better. The chart and the
table, with the ranges and the rule for cutting off. No average of the dev questions. The mark for made-up
data. The line "A search test, not an official source". No emblem, no flag colours, no green.

**Two facts that are not in `test.json`.** The head of the form shows the date of the exam, and that it was
run once. Both come from entry (40). A test compares them with this log.

**Motion.** The bubbles are filled once, when the sheet appears. A visitor whose computer asks for less
motion sees them filled from the start.

**A limit.** On a laptop a column is about 13 pixels wide. WCAG 2.2 asks for 24, or for another way to do the
same. The other ways are the arrow keys, the buttons "Previous" and "Next", and the list of all questions. The
check in Chrome leaves out the columns by name and measures all other controls.

**The tests.** The page tests change where the page changes. What they protect stays: the claims, the numbers,
the ranges, the marks at the right scheme, and the dev questions apart.

## 2027-01-02 (42): the page is online

The address is https://vaibhavpanchal9.github.io/scheme-search/. Vaibhav saw the pictures of the real page
first and then gave the yes.

- **Date:** 2 January 2027, 17:06 Indian time.
- **Commit:** `43e159325d3b1c62afb2f128b5660000388bd54d`.
- **How:** the workflow `page.yml` of entry (36), started once by hand. Its checks passed, and then it compared
  the built page with the result files, byte for byte. The run is
  https://github.com/vaibhavpanchal9/scheme-search/actions/runs/53291730231.

**Looked at afterwards,** in Chrome at 360 and 1280 pixels. Every file loads, and nothing comes from another
server. The three data files are the real ones, byte for byte. A click in the sheet opens its question, and a
search shows its first 5 documents. This was done once, on one computer, by a script that is not in the
repository.

**What follows.** A push does not change the page. Whoever wants to change it starts the workflow again.

## 2027-01-02 (43): the answer sheet is straight, and online (changes entry 41)

**What was wrong.** Vaibhav saw it in a picture. The lines of the sheet jumped by up to one pixel at the edges
of its cells. The columns were not whole pixels wide. Numbers such as 40 and 100 crossed the lines. And the
claims, the sheet and the search box each began at another place.

**What changed.**

- Each line is drawn once, from edge to edge. Before, its parts were drawn in two ways.
- Every column is whole pixels wide: 12 on a screen of 1280 pixels, 13 from 1360 pixels on, and fewer on a
  narrower one. Entry (41) said about 13 for a laptop. The other ways to open a question are the same.
- The numbers stand in a head above the sheet, as 31 to 40, 41 to 50 and so on. Only the open question shows
  its own number.
- The claims, the columns and the search box begin at the same line.
- The bubbles keep their meaning. Every count and every claim is the same.

**The ruler.** No check had seen the fault. Now the check in Chrome measures the lines in a picture, on four
kinds of screens. It fails on the old sheet. It passes on the new one, with the made-up and with the real data.

**Online now:** commit `c3828c1066a822b7e160d71f84ea80c4ada9f1f4`, since 2 January 2027, 17:40 Indian time. The
run is https://github.com/vaibhavpanchal9/scheme-search/actions/runs/53295203000. Afterwards the live page was
opened in Chrome at 360 and 1280 pixels. The new sheet is there, the three data files are the real ones, a click
opens its question, and a search works.

## 2027-01-02 (44): no Tier 2

The gate of SPEC.md, section 11, asks on Sunday at 12:00 if Tier 2 is built: a live hybrid search for any
question. Vaibhav's answer is **no**. It was given on Saturday, 2 January 2027, before the gate.

- The project is complete without it. SPEC.md, section 8, calls Tier 1 alone a deployed, working project.
- The model would need a server.
- Then the page could no longer say that nothing a person types is sent anywhere.

So the search box stays keyword search only, and it says so. What meaning search and hybrid search found for the
100 questions stays on the page.

## 2027-01-02 (45): the licence of the questions, and the default of the command

Two small points after v1.0. The tag stays on commit `6503032`.

**1. The questions are under CC BY 4.0, by Vaibhav Panchal.** It counts for the questions in `questions/`.
SPEC.md, section 18, planned this licence, but the README did not name it. Now it does, and a test holds it.

**2. The command `schemesearch.cli` uses the setting of the exam and of the live page**: 300 words, with the
title. Before, it used 150 words without the title, which was set before dev had chosen. So the command could
show other documents than the page for the same question. `--words 150` and `--no-with-title` still choose the
other settings. A test compares the default with the chosen setting in `results/dev_choice.json`.

- An older test of the command expected that a word of the title alone finds nothing. That was the old default.
  The test now asks for it with `--no-with-title`, and checks the new default besides.
- No result changes: the scoring and the page take their setting from `results/dev_choice.json`, and not from
  the command. Nothing in `data/`, `questions/`, `results/` or `artifacts/` was changed.
