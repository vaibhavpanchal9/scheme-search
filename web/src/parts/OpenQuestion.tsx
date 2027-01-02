import { type Ref, useId } from "react";
import { numberOf } from "../data/sheet.ts";
import type { Question } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import type { IndexFile } from "../search/bm25.ts";
import { Answers, Asked, RightScheme } from "./Answers.tsx";
import { Failed } from "./Failed.tsx";
import { Hinglish } from "./Mark.tsx";
import styles from "./question.module.css";

type Props = {
  question: Question;
  index: Loaded<IndexFile>;
  step: (by: number) => void;
  ask: () => void;
  ref: Ref<HTMLDivElement>;
};

/** The question that is marked on the answer sheet, and the first 5 documents of every search. */
export function OpenQuestion({ question, index, step, ask, ref }: Props) {
  const id = useId();
  return (
    <section className={styles.open} aria-labelledby={id} ref={ref}>
      <div className={styles.asked}>
        <h2 id={id}>
          Question {numberOf(question)}
          {question.lang === "hinglish" && <Hinglish />}
        </h2>
        <div aria-live="polite">
          <Asked question={question} />
        </div>
        {index.state === "ready" && <RightScheme question={question} documents={index.data.documents} />}
        <div className={styles.steps}>
          <button type="button" onClick={() => step(-1)}>
            Previous
          </button>
          <button type="button" onClick={() => step(1)}>
            Next
          </button>
          <button type="button" className="as-link" onClick={ask}>
            Search with this question
          </button>
          <a className={styles.back} href="#sheet">
            Back to the answer sheet
          </a>
        </div>
      </div>
      {index.state === "loading" && <p className={styles.waiting}>Loading the titles of the documents.</p>}
      {index.state === "failed" && (
        <div className={styles.waiting}>
          <Failed what="The titles of the documents" again={index.again} />
        </div>
      )}
      {index.state === "ready" && <Answers question={question} documents={index.data.documents} />}
    </section>
  );
}
