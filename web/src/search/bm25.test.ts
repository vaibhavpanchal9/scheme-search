import { expect, test } from "vitest";
import { type IndexFile, Search } from "./bm25.ts";

// Three documents and four passages, all made up. The average length is 4, and the idf values are
// chosen so that every score can be worked out by hand. A passage of average length has
// slowed = 1.2, so a word that it holds once adds idf * 2.2 / 2.2 = idf.
const shown = (doc_id: string) => ({ doc_id, title: doc_id, url: "", source: "made up" });
const index: IndexFile = {
  setting: "made_up",
  k1: 1.2,
  b: 0.75,
  average_length: 4,
  documents: [shown("c"), shown("a"), shown("b")],
  passages: { document: [0, 1, 1, 2], length: [4, 4, 8, 4], text: ["", "", "", ""] },
  idf: { "1": 2, "2": 1, "3": 0.5 },
  words: { boat: [0, 1, 1, 1], coat: [2, 2], net: [0, 1, 1, 1, 2, 1], rain: [3, 1], "6000": [3, 1] },
};
const search = new Search(index);
const found = (question: string) => search.rank(question).map((hit) => [hit.doc_id, hit.score, hit.passage]);

test("a score by hand, in a passage of twice the average length", () => {
  // slowed = 1.2 * (0.25 + 0.75 * 2) = 2.1, and 2 * 2 * 2.2 / (2 + 2.1) = 2.146341
  expect(found("coat")).toEqual([["a", 2.146341, 2]]);
});

test("equal scores go by doc_id, not by the order of the file", () => {
  expect(found("boat")).toEqual([
    ["a", 1, 1],
    ["c", 1, 0],
  ]);
});

test("the scores of different words are added, and a word that is there twice counts once", () => {
  expect(found("rain 6,000 rain")).toEqual([["b", 4, 3]]);
});

test("a document counts with its best passage", () => {
  // Document a: passage 1 has boat and net (1.5). Passage 2 has net alone, and it is long.
  expect(found("net boat")).toEqual([
    ["a", 1.5, 1],
    ["c", 1.5, 0],
  ]);
  // Now passage 2 is the better one: 2.146341 + 0.5 * 2.2 / (1 + 2.1) = 2.501180
  expect(found("net coat")[0]).toEqual(["a", 2.50118, 2]);
});

test("of two equally good passages of one document the first one is taken", () => {
  const twice = { ...index, passages: { ...index.passages, document: [0, 0, 1, 2] } };
  expect(new Search(twice).rank("boat")).toEqual([{ doc_id: "c", score: 1, passage: 0 }]);
  const turned = new Search({ ...twice, words: { boat: [1, 1, 0, 1] } });
  expect(turned.rank("boat")).toEqual([{ doc_id: "c", score: 1, passage: 0 }]);
});

test("a score is rounded by its exact value", () => {
  // 1.0000015 is stored as a little less than that, so Python's round gives 1.000001. To multiply by
  // a million first gives exactly 1000001.5, and Math.round would make 1.000002 of it.
  const edge = new Search({ ...index, idf: { "1": 1.0000015 } });
  expect(Math.round(1.0000015 * 1e6) / 1e6).toBe(1.000002);
  expect(edge.rank("rain")[0]?.score).toBe(1.000001);
});

test("no shared word, no document, also for words that every JavaScript object knows", () => {
  expect(found("constructor")).toEqual([]);
  expect(found("नाव ?")).toEqual([]);
  expect(found("")).toEqual([]);
});

test("a broken index file stops the search", () => {
  const broken = new Search({ ...index, idf: {} });
  expect(() => broken.rank("boat")).toThrow("broken");
});
