import { type FormEvent, useEffect, useId, useMemo, useRef, useState } from "react";
import type { Question } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import { type Hit, type IndexFile, Search, type Shown } from "../search/bm25.ts";
import { excerpt } from "../search/mark.ts";
import { Failed } from "./Failed.tsx";
import styles from "./parts.module.css";
import { SourceLine } from "./SourceLine.tsx";

const FIRST = 5;
const MOST = 10;

type Props = { index: Loaded<IndexFile>; examples: Question[] };

export function SearchBox({ index, examples }: Props) {
  const id = useId();
  const [text, setText] = useState("");
  const [asked, setAsked] = useState("");
  const [shown, setShown] = useState(FIRST);
  const search = useMemo(() => (index.state === "ready" ? new Search(index.data) : null), [index]);
  const hits = useMemo(() => (search && asked ? search.rank(asked) : null), [search, asked]);

  // The button "Show 5 more" disappears when it is pressed. The focus goes on to the first new result.
  const firstNew = useRef<HTMLAnchorElement>(null);
  useEffect(() => {
    if (shown > FIRST) firstNew.current?.focus();
  }, [shown]);

  function ask(question: string) {
    setText(question);
    setAsked(question.trim());
    setShown(FIRST);
  }
  function submit(event: FormEvent) {
    event.preventDefault();
    ask(text);
  }

  return (
    <section className={styles.section} aria-labelledby={`${id}h`}>
      <h2 id={`${id}h`}>Try the keyword search</h2>
      <p id={`${id}n`} className={styles.note}>
        This box runs the keyword search (BM25) in your browser. Nothing you type is sent anywhere.
      </p>
      <form className={styles.form} onSubmit={submit}>
        <label htmlFor={`${id}q`}>What do you need help with?</label>
        <input
          id={`${id}q`}
          type="search"
          value={text}
          maxLength={300}
          autoComplete="off"
          aria-describedby={`${id}n`}
          onChange={(event) => setText(event.target.value)}
        />
        <button type="submit">Search</button>
      </form>
      {examples.length > 0 && (
        <div className={styles.examples}>
          <p id={`${id}e`}>Or try one of the test questions:</p>
          <ul aria-labelledby={`${id}e`}>
            {examples.map((example) => (
              <li key={example.id}>
                <button type="button" className={styles.asLink} onClick={() => ask(example.question)}>
                  {example.question}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
      <p role="status" className={styles.status}>
        {asked && index.state === "loading" && "The index is still loading. Your results appear as soon as it is here."}
        {hits && summary(hits.length)}
      </p>
      {index.state === "failed" && <Failed what="The index of the search" again={index.again} />}
      {index.state === "ready" && hits && hits.length > 0 && (
        <ol className={styles.hits}>
          {hits.slice(0, shown).map((hit, place) => (
            <Result
              key={`${asked} ${hit.doc_id}`}
              hit={hit}
              index={index.data}
              question={asked}
              link={place === FIRST ? firstNew : undefined}
            />
          ))}
        </ol>
      )}
      {hits && hits.length > shown && shown < MOST && (
        <button type="button" className={styles.second} onClick={() => setShown(MOST)}>
          Show {Math.min(hits.length, MOST) - FIRST} more
        </button>
      )}
    </section>
  );
}

function summary(count: number): string {
  if (count === 0) return "No document shares a word with this question. Try another word for the same thing.";
  if (count === 1) return "1 document shares a word with your question.";
  return `${count} documents share a word with your question. The best ones come first.`;
}

type ResultProps = {
  hit: Hit;
  index: IndexFile;
  question: string;
  link: React.Ref<HTMLAnchorElement> | undefined;
};

function Result({ hit, index, question, link }: ResultProps) {
  const [whole, setWhole] = useState(false);
  const document = index.documents[index.passages.document[hit.passage] ?? -1] as Shown;
  const text = index.passages.text[hit.passage] ?? "";
  const piece = excerpt(text, question, whole);
  const canOpen = whole || piece.before || piece.after;

  return (
    <li>
      <h3>
        <a href={document.url} ref={link}>
          {document.title}
        </a>
      </h3>
      <p className={styles.source}>
        <SourceLine document={document} />
      </p>
      <p className={styles.passage}>
        {piece.before && "… "}
        {piece.parts.map((part) => (part.marked ? <mark key={part.from}>{part.text}</mark> : part.text))}
        {piece.after && " …"}
      </p>
      {canOpen && (
        <button type="button" className={styles.asLink} aria-expanded={whole} onClick={() => setWhole(!whole)}>
          {whole ? "Show less" : "Show the whole passage"}
          <span className={styles.unseen}> of {document.title}</span>
        </button>
      )}
    </li>
  );
}
