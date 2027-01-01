import { useId, useMemo, useState } from "react";
import { METHODS, type Method, NAMES, type Question, type TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import type { IndexFile, Shown } from "../search/bm25.ts";
import { Failed } from "./Failed.tsx";
import styles from "./parts.module.css";

const SHOWN = 5;
const SOURCES: Record<string, string> = { wikipedia: "Wikipedia", official: "Official page" };

type Props = { test: Loaded<TestFile>; index: Loaded<IndexFile> };

export function Questions({ test, index }: Props) {
  const id = useId();
  const ready = test.state === "ready" && index.state === "ready";
  return (
    <section className={styles.section} aria-labelledby={id}>
      <h2 id={id}>The test questions</h2>
      <p>Pick a question and see the first 5 documents of every search. The right scheme has a mark.</p>
      {test.state === "failed" && <Failed what="The questions" again={test.again} />}
      {index.state === "failed" && <Failed what="The titles of the documents" again={index.again} />}
      {(test.state === "loading" || index.state === "loading") && (
        <p className={styles.waiting}>Loading the questions.</p>
      )}
      {ready && <Picker questions={test.data.by_question} documents={index.data.documents} />}
    </section>
  );
}

function Picker({ questions, documents }: { questions: Question[]; documents: Shown[] }) {
  const id = useId();
  const [at, setAt] = useState(0);
  const byId = useMemo(() => new Map(documents.map((document) => [document.doc_id, document])), [documents]);
  const question = questions[at];
  if (!question) return <p>There are no questions.</p>;
  // After the last question comes the first one again. So no button is ever switched off under a finger.
  const move = (step: number) => setAt((at + step + questions.length) % questions.length);
  const right = [...new Set(question.right.map((doc_id) => byId.get(doc_id)?.title ?? doc_id))];

  return (
    <>
      <div className={styles.picker}>
        <label htmlFor={id}>Question</label>
        <select id={id} value={at} onChange={(event) => setAt(Number(event.target.value))}>
          {questions.map((one, place) => (
            <option key={one.id} value={place}>
              {number(one)}. {one.question}
            </option>
          ))}
        </select>
        <button type="button" className={styles.second} onClick={() => move(-1)}>
          Previous
        </button>
        <button type="button" className={styles.second} onClick={() => move(1)}>
          Next
        </button>
      </div>
      <div aria-live="polite">
        <blockquote className={styles.question} lang={question.lang === "hinglish" ? "hi-Latn" : "en"}>
          {question.question}
        </blockquote>
        <p>
          Question {number(question)}, in {question.lang === "hinglish" ? "Hinglish" : "English"}. The right scheme:{" "}
          <strong>{right.join(", ")}</strong>
        </p>
      </div>
      <div className={styles.methods}>
        {METHODS.map((method) => (
          <Found key={method} method={method} question={question} byId={byId} />
        ))}
      </div>
    </>
  );
}

const number = (question: Question) => Number(question.id.slice(1));

type FoundProps = { method: Method; question: Question; byId: Map<string, Shown> };

function Found({ method, question, byId }: FoundProps) {
  const id = useId();
  const { place, top } = question.methods[method];
  return (
    <div>
      <h3 id={id}>{NAMES[method]}</h3>
      <p className={styles.place}>{where(place, top.length, method)}</p>
      <ol aria-labelledby={id}>
        {top.slice(0, SHOWN).map(([doc_id]) => {
          const document = byId.get(doc_id);
          const isRight = question.right.includes(doc_id);
          return (
            <li key={doc_id} className={isRight ? styles.right : undefined}>
              <a href={document?.url}>{document?.title ?? doc_id}</a>
              <span className={styles.from}>{SOURCES[document?.source ?? ""]}</span>
              {isRight && (
                <span className={styles.tick}>
                  <svg viewBox="0 0 16 16" aria-hidden="true">
                    <path d="M3 8.5l3.5 3.5L13 4.5" />
                  </svg>
                  Right scheme
                </span>
              )}
            </li>
          );
        })}
      </ol>
    </div>
  );
}

function where(place: number | null, found: number, method: Method): string {
  if (found === 0) return `No ${method === "title" ? "title" : "document"} shares a word with this question.`;
  if (place === null) return "The right scheme is not in the first 10.";
  return `The right scheme is at place ${place}${place > SHOWN ? ", below this list" : ""}.`;
}
