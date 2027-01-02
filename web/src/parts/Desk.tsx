import { useEffect, useId, useMemo, useRef, useState } from "react";
import { inOrder } from "../data/sheet.ts";
import type { TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import type { IndexFile } from "../search/bm25.ts";
import { Failed } from "./Failed.tsx";
import { OpenQuestion } from "./OpenQuestion.tsx";
import { SearchBox } from "./SearchBox.tsx";
import { Sheet } from "./Sheet.tsx";
import styles from "./sheet.module.css";

/**
 * The answer sheet, the search box directly under it, and below both what was asked for last: the open
 * question, or the results of a search.
 */
export function Desk({ test, index }: { test: Loaded<TestFile>; index: Loaded<IndexFile> }) {
  const id = useId();
  const [at, setAt] = useState(0);
  const [text, setText] = useState("");
  const [asked, setAsked] = useState("");
  const questions = useMemo(() => (test.state === "ready" ? inOrder(test.data.by_question) : []), [test]);
  const question = questions[at];

  // A click may open something that is below the screen. Each click counts up, and then the page moves there.
  const [clicks, setClicks] = useState(0);
  const paper = useRef<HTMLDivElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const below = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (clicks > 0) show(asked ? box.current : paper.current, below.current);
  }, [clicks, asked]);

  function open(place: number, clicked: boolean) {
    setAt(place);
    setAsked("");
    if (clicked) setClicks((before) => before + 1);
  }
  function ask(words: string) {
    setText(words);
    setAsked(words.trim());
    setClicks((before) => before + 1);
  }

  return (
    <>
      <section className={styles.desk} id="sheet" aria-labelledby={id}>
        <h2 id={id}>The answer sheet</h2>
        {test.state === "loading" && <p className={styles.waiting}>Loading the answer sheet.</p>}
        {test.state === "failed" && <Failed what="The answer sheet" again={test.again} />}
        {test.state === "ready" && <Sheet ref={paper} questions={questions} at={at} open={open} />}
      </section>
      <SearchBox
        index={index}
        questions={questions}
        text={text}
        setText={setText}
        asked={asked}
        ask={ask}
        close={question && (() => open(at, true))}
        box={box}
        below={below}
      />
      {question && !asked && (
        <OpenQuestion
          ref={below}
          question={question}
          index={index}
          // After the last question comes the first one again. So no button is ever switched off under a finger.
          step={(by) => open((at + by + questions.length) % questions.length, false)}
          ask={() => ask(question.question)}
        />
      )}
    </>
  );
}

/** Move the page if what was opened is not in sight: up to the sheet if both fit, or else to what was opened. */
function show(above: HTMLElement | null, opened: HTMLElement | null) {
  if (!above || !opened) return;
  const screen = window.innerHeight;
  const start = above.getBoundingClientRect().top;
  const { top, bottom, height } = opened.getBoundingClientRect();
  const inSight = Math.min(bottom, screen) - Math.max(top, 0);
  if (inSight >= Math.min(height, screen * 0.4)) return;
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const to = top - start < screen * 0.6 ? start : top;
  window.scrollBy({ top: to - 12, behavior: calm ? "instant" : "smooth" });
}
