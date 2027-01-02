import { useId, useMemo } from "react";
import { levelOf } from "../data/sheet.ts";
import { METHODS, type Method, NAMES, type Question } from "../data/types.ts";
import type { Shown } from "../search/bm25.ts";
import { Mark } from "./Mark.tsx";
import styles from "./question.module.css";

const SHOWN = 5;
const SOURCES: Record<string, string> = { wikipedia: "Wikipedia", official: "Official page" };

type Props = { question: Question; documents: Shown[] };
const useById = (documents: Shown[]) => useMemo(() => new Map(documents.map((one) => [one.doc_id, one])), [documents]);

export function Asked({ question }: { question: Question }) {
  return <blockquote lang={question.lang === "hinglish" ? "hi-Latn" : "en"}>{question.question}</blockquote>;
}

export function RightScheme({ question, documents }: Props) {
  const byId = useById(documents);
  const titles = [...new Set(question.right.map((doc_id) => byId.get(doc_id)?.title ?? doc_id))];
  return (
    <p className={styles.scheme}>
      The right scheme: <strong>{titles.join(", ")}</strong>
    </p>
  );
}

/** The first 5 documents of every search for one question, with a mark at the right scheme. */
export function Answers({ question, documents }: Props) {
  const byId = useById(documents);
  return (
    <div className={styles.answers}>
      {METHODS.map((method) => (
        <Found key={method} method={method} question={question} byId={byId} />
      ))}
    </div>
  );
}

function Found({ method, question, byId }: { method: Method; question: Question; byId: Map<string, Shown> }) {
  const id = useId();
  const { place, top } = question.methods[method];
  return (
    <div>
      <h3 id={id}>
        <Mark level={levelOf(place)} />
        {NAMES[method]}
      </h3>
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
