// The format of the files in results/, as schemesearch/evaluate.py writes them. Only what the page reads.

export const METHODS = ["title", "bm25", "meaning", "hybrid"] as const;
/** The main number comes first. */
export const MEASURES = ["mrr@10", "recall@1", "recall@5", "recall@10"] as const;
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

/** The result of dev with the chosen setting. Its averages are not shown: the setting was chosen on them. */
export type DevFile = Pick<TestFile, "made_up" | "by_question">;

export const NAMES: Record<Method, string> = {
  title: "Title-only search",
  bm25: "BM25",
  meaning: "Meaning search",
  hybrid: "Hybrid search",
};
