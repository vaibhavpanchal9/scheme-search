import { useId } from "react";
import styles from "./parts.module.css";

const REPOSITORY = "https://github.com/vaibhavpanchal9/scheme-search";

export function How() {
  const id = useId();
  return (
    <section className={styles.section} aria-labelledby={id}>
      <h2 id={id}>How it was made</h2>
      <p>
        The documents are Wikipedia articles about Indian government schemes, and official pages of myScheme that were
        saved by hand. Every question was written by hand, without looking at what a search finds.
      </p>
      <p>
        Keyword search (BM25) looks for the same words. Meaning search compares the meaning, with the small language
        model multilingual-e5-small. Hybrid search merges the two lists.
      </p>
      <p>
        The settings were chosen on the dev questions. The rules were written down first, and the test ran once, on the
        test questions.
      </p>
      <p>Vaibhav made the rules and wrote the questions, and Claude Code wrote the code.</p>
      <ul className={styles.links}>
        <li>
          <a href={`${REPOSITORY}/blob/main/README.md#what-is-weak-or-missing`}>What is weak or missing</a>
        </li>
        <li>
          <a href={REPOSITORY}>The code, the data and the questions</a>
        </li>
        <li>
          <a href={`${REPOSITORY}/blob/main/docs/decisions.md`}>The log of all decisions</a>
        </li>
        <li>
          <a href={`${REPOSITORY}/blob/main/data/ATTRIBUTION.md`}>The sources, with licences and dates</a>
        </li>
        <li>
          <a href="https://www.myscheme.gov.in/">myScheme, the official site of the government</a>
        </li>
      </ul>
    </section>
  );
}
