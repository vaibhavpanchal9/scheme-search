// The keyword search in the browser. The same steps as schemesearch/bm25.py and ranking.py, on the
// index file that Python wrote (schemesearch/web_index.py). Here no logarithm is computed.
import { words } from "./words.ts";

/** What the page shows of a document. An article has a revision_id, an official page has saved_on. */
export type Shown = {
  doc_id: string;
  title: string;
  url: string;
  source: string;
  revision_id?: number;
  saved_on?: string;
};

/** The index file. Passage n is the n-th entry of each list in `passages`. */
export type IndexFile = {
  /** Only the invented file has this mark. */
  made_up?: boolean;
  setting: string;
  k1: number;
  b: number;
  average_length: number;
  documents: Shown[];
  passages: { document: number[]; length: number[]; text: string[] };
  /** For a word that stands in n passages: idf[n]. */
  idf: Record<string, number>;
  /** For each word: passage, how often, next passage, how often, and so on. */
  words: Record<string, number[]>;
};

export type Hit = { doc_id: string; score: number; passage: number };

const DECIMALS = 6;

/** A list of the file may not end early. Then the file is broken, and a wrong order would be worse. */
function there<T>(value: T | undefined): T {
  if (value === undefined) throw new Error("the index file is broken");
  return value;
}

export class Search {
  private readonly index: IndexFile;
  // A Map and not the object itself: every object has a "constructor", also if no passage has this word.
  private readonly foundIn: Map<string, number[]>;

  constructor(index: IndexFile) {
    this.index = index;
    this.foundIn = new Map(Object.entries(index.words));
  }

  /** The score of every passage that shares a word with the question. */
  private scores(question: string): Map<number, number> {
    const { k1, b, average_length, passages, idf } = this.index;
    const scores = new Map<number, number>();
    // Each different word once, in the order of the question. So the sums are added in Python's order.
    for (const word of new Set(words(question))) {
      const found = this.foundIn.get(word);
      if (!found) continue;
      const rare = there(idf[found.length / 2]);
      for (let n = 0; n < found.length; n += 2) {
        const passage = there(found[n]);
        const tf = there(found[n + 1]);
        const slowed = k1 * (1 - b + (b * there(passages.length[passage])) / average_length);
        const gain = (rare * tf * (k1 + 1)) / (tf + slowed);
        scores.set(passage, (scores.get(passage) ?? 0) + gain);
      }
    }
    return scores;
  }

  /** The documents by their best passage, best first. Ties go by doc_id. */
  rank(question: string): Hit[] {
    const best = new Map<number, Hit>();
    // From the first passage to the last. So of two equally good passages the first one is taken.
    for (const [passage, exact] of [...this.scores(question)].sort(([a], [b]) => a - b)) {
      const score = Number(exact.toFixed(DECIMALS));
      const document = there(this.index.passages.document[passage]);
      const before = best.get(document);
      if (before && before.score >= score) continue;
      best.set(document, { doc_id: there(this.index.documents[document]).doc_id, score, passage });
    }
    return [...best.values()].sort((a, b) => b.score - a.score || (a.doc_id < b.doc_id ? -1 : 1));
  }
}
