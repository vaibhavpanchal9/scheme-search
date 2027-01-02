import { useId } from "react";
import type { TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import { Failed } from "./Failed.tsx";
import styles from "./finding.module.css";

/** The three sentences that the rule of the log allows, word for word from the file. */
export function Finding({ test }: { test: Loaded<TestFile> }) {
  const id = useId();
  return (
    <section className={styles.finding} aria-labelledby={id}>
      <div>
        <h2 id={id}>What the test found</h2>
        <p>
          {test.state === "ready" && test.data.made_up && "These sentences are invented. "}
          <a href="#numbers">See the numbers</a>
        </p>
      </div>
      {test.state === "loading" && <p>Loading the finding.</p>}
      {test.state === "failed" && <Failed what="The finding" again={test.again} />}
      {test.state === "ready" && (
        <ul>
          {test.data.differences.map(({ claim }) => (
            <li key={claim}>{claim}</li>
          ))}
        </ul>
      )}
      <p className={styles.words}>
        BM25 is the keyword search. Meaning search compares the meaning. Hybrid search merges the two.
      </p>
    </section>
  );
}
