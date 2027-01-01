// Does the search in the browser find the same as Python? (docs/decisions.md, 2027-01-01 (19))
//
//   python -m schemesearch.web_index check     writes what Python finds into web/check/
//   npm run agree                              searches the same lists here and compares
//
// It prints numbers only. What was found is not shown, also not if something differs.
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { Search } from "../src/search/bm25.ts";

const FOLDER = fileURLToPath(new URL("../check/", import.meta.url));
const SETTINGS = 4;
const LISTS = 300;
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
  const { lists, found } = read(`${name}.expected.json`);
  const same = lists.filter((question, n) => {
    const mine = search.rank(question).slice(0, TOP);
    const theirs = found[n];
    return (
      mine.length === theirs.length &&
      mine.every((hit, place) => {
        const [doc_id, score, passage] = theirs[place];
        return hit.doc_id === doc_id && hit.score === score && hit.passage === passage;
      })
    );
  }).length;
  const full = found.filter((top) => top.length === TOP).length;
  console.log(`${name}: ${same} of ${lists.length} lists the same (${full} of them with a full top ${TOP})`);
  if (same !== LISTS || lists.length !== LISTS) wrong += 1;
}
process.exit(wrong ? 1 : 0);
