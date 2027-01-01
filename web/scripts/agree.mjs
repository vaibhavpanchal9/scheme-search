// Does the search in the browser find the same as Python? (docs/decisions.md, 2027-01-01 (19))
//
//   python -m schemesearch.web_index check     writes what Python finds into web/check/
//   npm run agree                              searches the same lists here and compares
//
// The lists are 300 lists of random words, and after them the questions that were scored already: the 30 dev
// questions, and after the test all 100 (entry 36). It prints numbers only. What was found is not shown, also not if something differs.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { Search } from "../src/search/bm25.ts";

const FOLDER = fileURLToPath(new URL("../check/", import.meta.url));
const SETTINGS = 4;
const LISTS = 300; // of random words
const QUESTIONS = [30, 100]; // before and after the test
const TOP = 10;

if (!existsSync(FOLDER)) {
  console.log("web/check/ is not there. First run: python -m schemesearch.web_index check");
  process.exit(1);
}
const read = (name) => JSON.parse(readFileSync(FOLDER + name, "utf8"));
const names = readdirSync(FOLDER)
  .filter((name) => name.endsWith(".expected.json"))
  .map((name) => name.replace(".expected.json", ""))
  .sort();

let wrong = names.length === SETTINGS ? 0 : 1;
if (wrong) console.log(`expected ${SETTINGS} settings and found ${names.length}`);
for (const name of names) {
  const search = new Search(read(`${name}.index.json`));
  const { lists, questions, found } = read(`${name}.expected.json`);
  const same = lists.map((question, n) => {
    const mine = search.rank(question).slice(0, TOP);
    const theirs = found[n];
    return (
      mine.length === theirs.length &&
      mine.every((hit, place) => {
        const [doc_id, score, passage] = theirs[place];
        return hit.doc_id === doc_id && hit.score === score && hit.passage === passage;
      })
    );
  });
  const right = same.slice(0, LISTS).filter(Boolean).length;
  const rightQuestions = same.slice(LISTS).filter(Boolean).length;
  const full = found.slice(0, LISTS).filter((top) => top.length === TOP).length;
  console.log(
    `${name}: ${right} of ${LISTS} random lists the same (${full} of them with a full top ${TOP}), ` +
      `${rightQuestions} of ${questions} questions the same`,
  );
  if (!QUESTIONS.includes(questions) || lists.length !== LISTS + questions || same.includes(false)) wrong += 1;
}
process.exit(wrong ? 1 : 0);
