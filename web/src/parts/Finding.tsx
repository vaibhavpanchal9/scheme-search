import { useId } from "react";
import type { TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import { Failed } from "./Failed.tsx";
import styles from "./parts.module.css";

/** The three sentences that the rule of the log allows, word for word from the file. */
export function Finding({ test }: { test: Loaded<TestFile> }) {
  const id = useId();
  return (
    <section className={styles.section} aria-labelledby={id}>
      <h2 id={id}>What the test found</h2>
      {test.state === "loading" && <p className={styles.waitingShort}>Loading the finding.</p>}
      {test.state === "failed" && <Failed what="The finding" again={test.again} />}
      {test.state === "ready" && (
        <>
          <ul className={styles.claims}>
            {test.data.differences.map(({ claim }) => (
              <li key={claim}>{claim}</li>
            ))}
          </ul>
          <p>
            Measured on {test.data.questions} test questions.{test.data.made_up && " These sentences are invented."}{" "}
            BM25 is the keyword search. Meaning search compares the meaning. Hybrid search merges the two.
          </p>
          <p>
            <a href="#numbers">See the numbers</a>
          </p>
        </>
      )}
    </section>
  );
}
