import { type CSSProperties, Fragment, type KeyboardEvent, type Ref, useId } from "react";
import { inFirstFive, inTens, LEVELS, levelOf, numberOf, reach } from "../data/sheet.ts";
import { METHODS, type Method, NAMES, type Question } from "../data/types.ts";
import { useNarrow } from "../data/useNarrow.ts";
import { Hinglish, Legend, Mark } from "./Mark.tsx";
import styles from "./sheet.module.css";

const SAYS: Record<Method, string> = {
  title: "reads only the titles",
  bm25: "the keyword search",
  meaning: "compares the meaning",
  hybrid: "merges the two",
};
const LINE = 10;

type Props = {
  questions: Question[];
  /** The place of the open question in the list. */
  at: number;
  open: (place: number, clicked: boolean) => void;
};

/** One row for each search, one bubble for each question. It shows what happened and makes no claim. */
export function Sheet({ ref, ...props }: Props & { ref: Ref<HTMLDivElement> }) {
  const narrow = useNarrow();
  return (
    <>
      <p className={styles.lead}>
        One row is one search, and one bubble is one question. The fuller the bubble, the higher the right scheme stood.
        Pick a question to open it.
      </p>
      <Legend />
      <div className={styles.paper} ref={ref}>
        {narrow ? <Blocks {...props} /> : <Columns {...props} />}
      </div>
    </>
  );
}

/** The arrow keys go from question to question, so the whole sheet is one stop for the Tab key. */
function useKeys({ questions, at, open }: Props, line?: number) {
  return (event: KeyboardEvent<HTMLElement>) => {
    const last = questions.length - 1;
    const moves: Record<string, number | undefined> = {
      ArrowRight: at + 1,
      ArrowLeft: at - 1,
      Home: 0,
      End: last,
      ArrowDown: line && at + line,
      ArrowUp: line && at - line,
    };
    const to = moves[event.key];
    if (to === undefined || event.altKey || event.ctrlKey || event.metaKey) return;
    event.preventDefault();
    if (to < 0 || to > last) return;
    open(to, false);
    event.currentTarget.querySelectorAll("button")[to]?.focus();
  };
}

const placeOf = (question: Question, method: Method) => {
  const { place } = question.methods[method];
  return place === null ? LEVELS.missed.toLowerCase() : `place ${place}`;
};
const nameOf = (question: Question) =>
  `Question ${numberOf(question)}${question.lang === "hinglish" ? ", in Hinglish" : ""}`;

/** On a wide screen one question is one column, and the column is one button through all four rows. */
function Columns(props: Props) {
  const { questions, at, open } = props;
  const keys = useKeys(props);
  return (
    <div className={styles.rows}>
      <div className={styles.row} aria-hidden="true">
        <span className={styles.head}>Questions</span>
        <span className={styles.head}>In the first 5</span>
      </div>
      {METHODS.map((method) => (
        <div className={styles.row} key={method}>
          <p className={styles.who}>
            <strong>{NAMES[method]}</strong> <span>{SAYS[method]}</span>
          </p>
          <Count questions={questions} method={method} headed />
        </div>
      ))}
      <div className={styles.columns} role="toolbar" aria-label="The questions" onKeyDown={keys}>
        {inTens(questions).map((ten, part) => (
          <div className={styles.ten} key={ten[0]?.id}>
            {ten.map((question, n) => {
              const place = part * LINE + n;
              const isOpen = place === at;
              return (
                <button
                  type="button"
                  key={question.id}
                  className={styles.column}
                  style={{ "--place": place } as CSSProperties}
                  tabIndex={isOpen ? 0 : -1}
                  aria-pressed={isOpen}
                  aria-label={`${nameOf(question)}. ${METHODS.map((m) => `${NAMES[m]}: ${placeOf(question, m)}`).join(", ")}`}
                  onClick={() => open(place, true)}
                >
                  <span className={styles.number}>
                    {isOpen && <b>{numberOf(question)}</b>}
                    {question.lang === "hinglish" && <Hinglish said={false} />}
                  </span>
                  {METHODS.map((method) => (
                    <Mark key={method} level={levelOf(question.methods[method].place)} />
                  ))}
                </button>
              );
            })}
            <span className={styles.reach} aria-hidden="true">
              {reach(ten, "\u2013")}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

/** On a small screen each search has its own block, with lines of ten bubbles that a finger can hit. */
function Blocks(props: Props) {
  const { questions, at, open } = props;
  const id = useId();
  const keys = useKeys(props, LINE);
  return (
    <div className={styles.blocks}>
      {METHODS.map((method) => (
        <div key={method}>
          <p className={styles.who}>
            <strong id={`${id}${method}`}>{NAMES[method]}</strong> <span>{SAYS[method]}</span>
          </p>
          <Count questions={questions} method={method} />
          <div className={styles.lines} role="toolbar" aria-labelledby={`${id}${method}`} onKeyDown={keys}>
            {questions.map((question, place) => (
              <Fragment key={question.id}>
                {place % LINE === 0 && <span className={styles.line}>{numberOf(question)}</span>}
                <button
                  type="button"
                  className={styles.cell}
                  style={{ "--place": place } as CSSProperties}
                  tabIndex={place === at ? 0 : -1}
                  aria-pressed={place === at}
                  aria-label={`${nameOf(question)}: ${placeOf(question, method)}`}
                  onClick={() => open(place, true)}
                >
                  <Mark level={levelOf(question.methods[method].place)} />
                  {question.lang === "hinglish" && <Hinglish said={false} />}
                </button>
              </Fragment>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

/** Under a head that says "in the first 5" only a screen reader needs to hear it again. */
function Count({ questions, method, headed }: { questions: Question[]; method: Method; headed?: boolean }) {
  return (
    <p className={styles.count}>
      <span>
        <b>{inFirstFive(questions, method)}</b> of {questions.length}
      </span>{" "}
      <span className={headed ? "unseen" : undefined}>in the first 5</span>
    </p>
  );
}
