import { expect, test } from "vitest";
import { excerpt } from "./mark.ts";

const marked = (text: string, question: string) =>
  excerpt(text, question, true).parts.flatMap((part) => (part.marked ? part.text : []));

test.each([
  ["A Boat, a boat and a boathouse.", "who pays for my boat", ["Boat", "boat"]],
  ["Rs. 6,000 for a net", "6000 rs", ["Rs", "6,000"]],
  ["The Café is open 24x7", "cafe 24x7", ["Café", "24x7"]],
  ["The farmer's net", "the farmer's field", ["farmer"]],
  ["नाव boat", "boat नाव", ["boat"]],
  ["Nothing here", "boat", []],
])("%s, asked for: %s", (text, question, expected) => {
  expect(marked(text, question)).toEqual(expected);
});

test("small words are marked only if nothing else matches", () => {
  expect(marked("A net for the boat", "a boat for me")).toEqual(["boat"]);
  expect(marked("A net for the boat", "a coat for me")).toEqual(["A", "for"]);
});

const filler = (n: number) => `${Array.from({ length: n }, (_, at) => `w${at}`).join(" ")}.`;

test("a long passage is cut to the piece with most different words of the question, letter for letter", () => {
  const text = `${filler(60)} boat boat boat. ${filler(60)} A net, and a boat for Rs. 6,000. ${filler(60)}`;
  const { parts, before, after } = excerpt(text, "boat net 6000", false);
  const piece = parts.map((part) => part.text).join("");
  expect(before && after).toBe(true);
  expect(text).toContain(piece);
  expect(piece).toContain("A net, and a boat for Rs. 6,000.");
  expect(piece.split(" ").length).toBeLessThanOrEqual(46);
  expect(piece).toBe(piece.trim());
});

test("of equally good pieces the one that opens with a sentence is taken", () => {
  const text = `${filler(30)} One boat. ${filler(80)}`;
  expect(excerpt(text, "boat", false).parts[0]?.text).toMatch(/^w0 /);
  const later = `${filler(70)} Here is one boat. ${filler(80)}`;
  expect(excerpt(later, "boat", false).parts[0]?.text).toMatch(/^Here is one $/);
});

test("the whole passage and a short one are not cut", () => {
  const long = `${filler(200)} boat`;
  for (const [text, whole] of [
    [long, true],
    [filler(50), false],
  ] as const) {
    const { parts, before, after } = excerpt(text, "boat", whole);
    expect(parts.map((part) => part.text).join("")).toBe(text);
    expect(before || after).toBe(false);
  }
});
