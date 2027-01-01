// What a visitor sees of a passage: a piece of it, with the words of the question marked.
// Nothing here changes what is found or in which order.
import { words } from "./words.ts";

// The same list as SMALL_WORDS in schemesearch/questions.py. They count in the search, but to mark
// every "the" would only make the text hard to read. They are marked only if nothing else matches.
const SMALL = new Set(
  (
    "a an and are as at be by for from in into is it its of on or per that the this to under with " +
    "aur hai hain ka ke ki ko me mein par se"
  ).split(" "),
);
// A number with its commas, or a run of letters and digits of any alphabet.
const TOKEN = /\d[\d,]*\d(?![\p{L}\p{M}\p{N}])|[\p{L}\p{M}\p{N}]+/gu;
const PIECE = 45;

type Token = { from: number; to: number; word: string | undefined };
export type Part = { text: string; marked: boolean; from: number };
export type Excerpt = { parts: Part[]; before: boolean; after: boolean };

function tokens(text: string, question: string): Token[] {
  const all = new Set(words(question));
  const telling = new Set([...all].filter((word) => word.length > 1 && !SMALL.has(word)));
  const asked = words(text).some((word) => telling.has(word)) ? telling : all;
  return [...text.matchAll(TOKEN)].map((match) => ({
    from: match.index,
    to: match.index + match[0].length,
    word: words(match[0]).find((word) => asked.has(word)),
  }));
}

/** The best 45 words: as many different words of the question as possible, then a sentence start. */
function best(text: string, all: Token[]): [number, number] {
  let chosen = 0;
  let most = -1;
  for (let start = 0; start + PIECE <= all.length; start += 1) {
    const found = all.slice(start, start + PIECE).flatMap((token) => token.word ?? []);
    const opens = start === 0 || /[.!?\n]\s*$/.test(text.slice(0, all[start]?.from));
    const points = new Set(found).size * 1000 + found.length * 2 + (opens ? 1 : 0);
    if (points > most) [chosen, most] = [start, points];
  }
  return [chosen, chosen + PIECE];
}

/** The passage letter for letter, or its best piece, cut into marked and unmarked parts. */
export function excerpt(text: string, question: string, whole: boolean): Excerpt {
  const all = tokens(text, question);
  const long = all.length > PIECE * 1.3 && !whole;
  const [first, last] = long ? best(text, all) : [0, all.length];
  const from = first === 0 ? 0 : (all[first]?.from ?? 0);
  const next = all[last]?.from ?? text.length;
  // The piece takes the full stop or comma after its last word with it.
  const to = last >= all.length ? text.length : from + text.slice(from, next).trimEnd().length;

  const parts: Part[] = [];
  let at = from;
  for (const token of all.slice(first, last)) {
    if (!token.word) continue;
    if (token.from > at) parts.push({ text: text.slice(at, token.from), marked: false, from: at });
    parts.push({ text: text.slice(token.from, token.to), marked: true, from: token.from });
    at = token.to;
  }
  if (at < to) parts.push({ text: text.slice(at, to), marked: false, from: at });
  return { parts, before: from > 0, after: to < text.length };
}
