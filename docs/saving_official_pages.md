# How to save the official pages

You save these pages by hand, in Chrome. No program may open myscheme.gov.in: its terms of use forbid
it. So no extension that saves pages for you, and no script.

## Which pages

- **The first 5 schemes of each category**, in the order in which the site shows them.
- Change no filter and no sorting. Take them as they come, also the ones you do not know.
- The target is 80 pages. The floor is 40. Finish one category before you start the next. So if time
  runs out, the finished categories are complete.
- A scheme that you have already saved under another category: skip it, and take no sixth one in its
  place. If you save it twice by mistake, nothing breaks. The script sees the same address and counts
  it once.

## How to save one page

1. Open the scheme's own page. Its address looks like `https://www.myscheme.gov.in/schemes/...`.
2. Use the site in English.
3. Wait until you can see the text under "Details" and "Benefits".
4. You need not open the questions at the bottom. Their answers are in the file anyway.
5. If "Application Process" offers both "Online" and "Offline", click neither: save the page as it
   opens. None of the three pilot pages had both, so tell Claude Code the name of the first such file.
6. Press Cmd + S. Choose the format **"Webpage, Single File"**.
7. Give it a name as below, and save it into the folder `official_raw/`.

## The name of the file

`category_position_short-name.mhtml`, for example `agriculture_1_pm-kisan.mhtml`.

| Part | What it is |
|---|---|
| category | The first word of the category's name. Use the same word for all 5. If two categories start with the same word, take two words: `word-word`. |
| position | The place in the site's list: 1, 2, 3, 4 or 5. If you skipped a scheme, leave its number out. |
| short-name | A few words, so that you know the page again. Only for the eye. Use `-` and no spaces. |

Small letters are best, but capitals do no harm.

## Check what you have saved

```
.venv/bin/python -m schemesearch.parse_official
```

It reads the files on this computer and uses no network. For each page it says `ok` or what is wrong.
Run it after each category. If a part is "missing or empty", the page had not finished loading: open
it again, wait, and save it once more under the same name.

## Where the pages go

`official_raw/` is not in git. The pages stay on your Mac. The repository gets their text, their
address, the date of saving and the sha256 of each file.
