# How to write the questions

Vaibhav writes all 100 questions. No program and no AI writes or rewords one. Questions 1 to 30 are
for choosing the settings (**dev**). Questions 31 to 100 are the final exam (**test**).

```
.venv/bin/python -m schemesearch.write_questions          # write, and go on where you stopped
.venv/bin/python -m schemesearch.write_questions check    # check all saved questions once more
```

The tool runs no search. Please run none yourself before the questions are frozen. Whoever has seen
what a search finds writes other questions.

## The rules

| Rule | Why |
|---|---|
| Take the schemes as the list gives them, from the top. | The list decides, not your taste. |
| Skip a scheme if you need more than one minute to say what it gives and to whom. Write the reason. | The set stays honest and quick to write. |
| One question for each scheme. | Each scheme counts the same. |
| Ask as a person who does not know the scheme. No name, no short form. | With the name, keyword search is too easy. |
| Use your own words. Never 4 words in a row from the text. | Copied words help keyword search. |
| An ordinary word may stay, also if it is in the title: "pension", "farmer", "loan". | People use these words. Without them, meaning search would get an advantage. |
| The name of a state or a place may stay too, also if it is in the title. | People say where they live. It also sets two similar schemes apart. |
| Add one detail: who, how much, or for what. | Two schemes must not fit one question. |
| Every third question is in Hinglish, with Latin letters. | We want to see which method copes with it. |

Take about 2 minutes for each question.

## What the tool does

1. It shows the scheme. Read until you know what it gives and to whom. `m` shows more text.
2. Press Return. Title and text disappear. Write the question from your head.
3. `?` shows the scheme again. When you go back to writing, it is hidden again.
4. The tool checks your words:
   - **Copied from the document:** 4 words in a row. Say it in your own words. This cannot be kept.
   - **In the title:** decide yourself. The scheme's name or short form must go. An ordinary word or a
     place may stay: press `k`. The word is written into the column `note`.
5. Return saves. Each question is on the disk before the next one comes. `q` stops at any time.

**To write a question again** before the freeze: open `dev.tsv` or `test.tsv`, delete its line, and
start the tool. It asks for this question again. After the freeze no question changes. A wrong one
stays and is named in the README.

## Three examples

These three schemes do not exist. They only show the rules.

**1. Blue Kite Sewing Board.** *"The Board lends a sewing machine for two years to widows who want to
earn at home. No fee is charged."*

- Not like this: "What is the Blue Kite Sewing Board?" It has the name.
- Not like this: "Who lends a sewing machine for two years?" These are the text's own words in a row.
- Good: "My husband has died and I want to stitch clothes from my house, can I borrow the equipment?"
- "Sewing" stands in the title. It is an ordinary word, so it could have stayed.

**2. Harbour Net Renewal Yojana.** *"Owners of a registered boat get a new fishing net every second
year. The boat must be shorter than ten metres."*

- Not like this: "HNRY ke liye kaise apply karein?" It has the short form.
- Not like this: "Is there help for fishermen?" Many schemes fit. A detail is missing.
- Good, in Hinglish: "meri chhoti naav hai, machhli pakadne ka jaal phat gaya, sarkar naya degi kya?"

**3. Hill Pupils Travel Mission.** *"Pupils in villages above 2,000 metres get a free bus pass and two
sets of school clothes each year."*

- Not like this: "Which mission helps hill pupils travel?" All the words are from the title.
- Good: "We live high up in the mountains and the class is far away, who pays the daily ride for my
  daughter?"
