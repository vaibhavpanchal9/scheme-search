// The format of results/test.json, as schemesearch/evaluate.py writes it. Only what the page reads.

export const METHODS = ["title", "bm25", "meaning", "hybrid"] as const;
export const MEASURES = ["recall@1", "recall@5", "recall@10", "mrr@10"] as const;
export type Method = (typeof METHODS)[number];
export type Measure = (typeof MEASURES)[number];

/** A value, and the low and the high end of its 95% range. */
export type WithRange = [value: number, low: number, high: number];

export type Question = {
  id: string;
  question: string;
  lang: "en" | "hinglish";
  /** The documents of the right scheme. */
  right: string[];
  methods: Record<Method, { place: number | null; top: [doc_id: string, score: number][] }>;
};

export type TestFile = {
  /** Only the invented files have this mark. */
  made_up?: boolean;
  questions: number;
  documents: number;
  methods: Record<Method, Record<Measure, WithRange>>;
  differences: { first: Method; second: Method; difference: Record<Measure, WithRange>; claim: string }[];
  by_question: Question[];
};

export const NAMES: Record<Method, string> = {
  title: "Title-only search",
  bm25: "BM25",
  meaning: "Meaning search",
  hybrid: "Hybrid search",
};
