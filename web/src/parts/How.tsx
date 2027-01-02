import { useId } from "react";
import licence from "../fonts/OFL.txt?url";
import form from "./form.module.css";
import styles from "./how.module.css";

export const REPOSITORY = "https://github.com/vaibhavpanchal9/scheme-search";

export function How() {
  const id = useId();
  return (
    <section className={form.part} aria-labelledby={id}>
      <div className={form.side}>
        <h2 id={id}>How it was made</h2>
        <p>Vaibhav made the rules and wrote the questions, and Claude Code wrote the code.</p>
      </div>
      <div>
        <dl className={styles.how}>
          <dt>Documents</dt>
          <dd>
            Wikipedia articles about Indian government schemes, and official pages of myScheme that were saved by hand.
          </dd>
          <dt>Questions</dt>
          <dd>Every question was written by hand, without looking at what a search finds.</dd>
          <dt>Searches</dt>
          <dd>
            Keyword search (BM25) looks for the same words. Meaning search compares the meaning, with the small language
            model multilingual-e5-small. Hybrid search merges the two lists.
          </dd>
          <dt>Rules</dt>
          <dd>
            The settings were chosen on the dev questions. The rules were written down first, and the test ran once, on
            the test questions.
          </dd>
        </dl>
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
          <li>
            <a href={licence}>The licence of the typeface Archivo</a>
          </li>
        </ul>
      </div>
    </section>
  );
}
