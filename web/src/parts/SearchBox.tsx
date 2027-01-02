import { type FormEvent, type Ref, useEffect, useId, useMemo, useRef, useState } from "react";
import { inFirstFive } from "../data/sheet.ts";
import type { Question } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import { type Hit, type IndexFile, Search, type Shown } from "../search/bm25.ts";
import { excerpt } from "../search/mark.ts";
import { Failed } from "./Failed.tsx";
import { SourceLine } from "./SourceLine.tsx";
import styles from "./search.module.css";

const FIRST = 5;
const MOST = 10;

type Props = {
  index: Loaded<IndexFile>;
  /** The test questions. They say how often the keyword search finds the right scheme. */
  questions: Question[];
  text: string;
  setText: (text: string) => void;
  asked: string;
  ask: (question: string) => void;
  close: (() => void) | undefined;
  box: Ref<HTMLDivElement>;
  below: Ref<HTMLDivElement>;
};

export function SearchBox({ index, questions, text, setText, asked, ask, close, box, below }: Props) {
  const id = useId();
  const search = useMemo(() => (index.state === "ready" ? new Search(index.data) : null), [index]);
  const hits = useMemo(() => (search && asked ? search.rank(asked) : null), [search, asked]);

  function submit(event: FormEvent) {
    event.preventDefault();
    ask(text);
  }

  return (
    <section className={styles.search} id="search" aria-labelledby={`${id}h`}>
      <div className={styles.box} ref={box}>
        <h2 id={`${id}h`}>Try the keyword search</h2>
        <form onSubmit={submit}>
          <label className="unseen" htmlFor={`${id}q`}>
            What do you need help with?
          </label>
          <input
            id={`${id}q`}
            type="search"
            value={text}
            maxLength={300}
            autoComplete="off"
            placeholder="What do you need help with?"
            aria-describedby={`${id}n`}
            onChange={(event) => setText(event.target.value)}
          />
          <button type="submit">Search</button>
        </form>
        <p id={`${id}n`}>
          {questions.length > 0 && (
            <span>
              It has the right scheme in the first 5 for only {inFirstFive(questions, "bm25")} of the {questions.length}{" "}
              test questions, so the right one can be missing here.
            </span>
          )}{" "}
          <span>It runs in your browser, and nothing you type is sent anywhere.</span>
        </p>
      </div>
      {index.state === "failed" && (
        <div className={styles.status}>
          <Failed what="The index of the search" again={index.again} />
        </div>
      )}
      <div ref={asked ? below : undefined}>
        <div className={asked ? styles.status : undefined}>
          <p role="status">
            {asked &&
              index.state === "loading" &&
              "The index is still loading. Your results appear as soon as it is here."}
            {hits && summary(hits.length)}
          </p>
          {asked && close && (
            <button type="button" onClick={close}>
              Back to the open question
            </button>
          )}
        </div>
        {index.state === "ready" && hits && hits.length > 0 && (
          <Hits key={asked} hits={hits} index={index.data} question={asked} />
        )}
      </div>
    </section>
  );
}

function summary(count: number): string {
  if (count === 0) return "No document shares a word with this question. Try another word for the same thing.";
  if (count === 1) return "1 document shares a word with your question.";
  return `${count} documents share a word with your question. The highest scores come first.`;
}

function Hits({ hits, index, question }: { hits: Hit[]; index: IndexFile; question: string }) {
  const [shown, setShown] = useState(FIRST);
  // The button "Show 5 more" disappears when it is pressed. The focus goes on to the first new result.
  const firstNew = useRef<HTMLAnchorElement>(null);
  useEffect(() => {
    if (shown > FIRST) firstNew.current?.focus();
  }, [shown]);

  return (
    <>
      <ol className={styles.hits}>
        {hits.slice(0, shown).map((hit, place) => (
          <Result
            key={hit.doc_id}
            hit={hit}
            index={index}
            question={question}
            link={place === FIRST ? firstNew : undefined}
          />
        ))}
      </ol>
      {hits.length > shown && shown < MOST && (
        <p className={styles.more}>
          <button type="button" onClick={() => setShown(MOST)}>
            Show {Math.min(hits.length, MOST) - FIRST} more
          </button>
        </p>
      )}
    </>
  );
}

type ResultProps = {
  hit: Hit;
  index: IndexFile;
  question: string;
  link: Ref<HTMLAnchorElement> | undefined;
};

function Result({ hit, index, question, link }: ResultProps) {
  const [whole, setWhole] = useState(false);
  const document = index.documents[index.passages.document[hit.passage] ?? -1] as Shown;
  const text = index.passages.text[hit.passage] ?? "";
  const piece = excerpt(text, question, whole);
  const canOpen = whole || piece.before || piece.after;

  return (
    <li>
      <div>
        <h3>
          <a href={document.url} ref={link}>
            {document.title}
          </a>
        </h3>
        <p className={styles.source}>
          <SourceLine document={document} />
        </p>
      </div>
      <div>
        <p className={styles.passage}>
          {piece.before && "… "}
          {piece.parts.map((part) => (part.marked ? <mark key={part.from}>{part.text}</mark> : part.text))}
          {piece.after && " …"}
        </p>
        {canOpen && (
          <button type="button" className="as-link" aria-expanded={whole} onClick={() => setWhole(!whole)}>
            {whole ? "Show less" : "Show the whole passage"}
            <span className="unseen"> of {document.title}</span>
          </button>
        )}
      </div>
    </li>
  );
}
