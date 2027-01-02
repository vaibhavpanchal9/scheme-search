import { EXAM_DAY, TIMES_RUN } from "../data/exam.ts";
import { day } from "../data/numbers.ts";
import { REPOSITORY } from "./How.tsx";
import styles from "./head.module.css";

const RULES = `${REPOSITORY}/blob/main/docs/decisions.md#2027-01-02-38-the-70-test-questions-are-frozen-and-the-rules-before-the-test-is-scored`;
const AUTHOR = "Vaibhav Panchal";

/** The headline, and the head of the form: who set the exam, how long it is, and when it was run. */
export function Head({ questions, madeUp }: { questions: number | undefined; madeUp: boolean }) {
  const [year = "", month = "", date = ""] = EXAM_DAY.split("-");
  return (
    <header className={styles.head}>
      {madeUp && (
        <p className={styles.madeUp}>
          <strong>Made-up data.</strong> Every scheme, question and number on this page is invented.
        </p>
      )}
      <div>
        <h1>
          <span>Which search finds</span> <span>the right scheme?</span>
        </h1>
        <p className={styles.what}>
          Four searches sat the same exam: {questions ? `${questions} ` : ""}questions about Indian government schemes,
          asked in plain words. <a href={RULES}>The rules were public</a> first, and the exam ran once.
        </p>
        <div className={styles.not}>
          <p>A search test, not an official source.</p>
          <a className={styles.go} href="#search">
            Try the search
          </a>
        </div>
      </div>
      <div className={styles.boxes}>
        <div className={styles.name}>
          <p className={styles.label}>Set by</p>
          {/* A screen reader gets the name once, as a name. The single letters are only for the eye. */}
          <a href="https://github.com/vaibhavpanchal9">
            <span className="unseen">{AUTHOR}</span>
            <Cells text={AUTHOR} />
          </a>
        </div>
        <div className={styles.count}>
          <p className={styles.label}>Questions</p>
          <span className="unseen">{questions}</span>
          <Cells text={String(questions ?? "  ")} />
        </div>
        <div className={styles.times}>
          <p className={styles.label}>Times the exam was run</p>
          <span className="unseen">{TIMES_RUN}</span>
          <Cells text={String(TIMES_RUN)} />
        </div>
        <div className={styles.date}>
          <p className={styles.label}>Date of the exam</p>
          <span className="unseen">{day(EXAM_DAY)}</span>
          <Digits text={date + month + year} />
        </div>
      </div>
    </header>
  );
}

/** One box for each letter. */
function Cells({ text }: { text: string }) {
  return (
    <span className={styles.cells} aria-hidden="true">
      {[...text].map((letter, place) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: the letters never change their places
        <span key={place} className={letter === " " && text.length > 2 ? styles.gap : styles.cell}>
          {letter}
        </span>
      ))}
    </span>
  );
}

/** A number the way a machine reads it: each digit written in a box, and its bubble filled below. */
function Digits({ text }: { text: string }) {
  return (
    <span className={styles.digits} aria-hidden="true">
      {[...text].map((digit, place) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: the digits never change their places
        <span key={place}>
          <b>{digit}</b>
          {[...Array(10).keys()].map((one) => (
            <i key={one} className={String(one) === digit ? styles.filled : undefined}>
              {one}
            </i>
          ))}
        </span>
      ))}
    </span>
  );
}
