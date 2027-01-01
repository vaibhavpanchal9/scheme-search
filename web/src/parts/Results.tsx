import { useId } from "react";
import { range, three } from "../data/numbers.ts";
import { MEASURES, METHODS, NAMES, type TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import { Failed } from "./Failed.tsx";
import styles from "./parts.module.css";

const HEADS = { "recall@1": "Recall@1", "recall@5": "Recall@5", "recall@10": "Recall@10", "mrr@10": "MRR@10" };

/** The results of the test. Who is better is said by the sentences of the file, and by nothing else here. */
export function Results({ test }: { test: Loaded<TestFile> }) {
  const id = useId();
  return (
    <section className={styles.section} aria-labelledby={id}>
      <h2 id={id}>The results of the test</h2>
      {test.state === "loading" && <p className={styles.waiting}>Loading the results.</p>}
      {test.state === "failed" && <Failed what="The results" again={test.again} />}
      {test.state === "ready" && <Table test={test.data} />}
    </section>
  );
}

function Table({ test }: { test: TestFile }) {
  return (
    <>
      <p>
        {test.questions} questions, {test.documents} documents. For each question the right scheme is known.
      </p>
      {/* On a phone the rows become blocks. The roles are written out, because some browsers forget that it
          is a table when its parts are shown in another way. */}
      <table className={styles.table} role="table">
        <caption>
          How often each search finds the right scheme. Below each value: its 95% range.
          {test.made_up && " These numbers are invented."}
        </caption>
        <thead role="rowgroup">
          <tr role="row">
            <th scope="col" role="columnheader">
              Method
            </th>
            {MEASURES.map((measure) => (
              <th scope="col" role="columnheader" key={measure}>
                {HEADS[measure]}
              </th>
            ))}
          </tr>
        </thead>
        <tbody role="rowgroup">
          {METHODS.map((method) => (
            <tr role="row" key={method}>
              <th scope="row" role="rowheader">
                {NAMES[method]}
              </th>
              {MEASURES.map((measure) => {
                const [value, low, high] = test.methods[method][measure];
                return (
                  <td role="cell" key={measure}>
                    <span className={styles.label} aria-hidden="true">
                      {HEADS[measure]}
                    </span>
                    <span className={styles.value}>{three(value)}</span>{" "}
                    <span className={styles.range}>{range(low, high)}</span>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <dl className={styles.terms}>
        <dt>Recall@5</dt>
        <dd>The share of questions with the right scheme among the first 5 documents.</dd>
        <dt>MRR@10</dt>
        <dd>
          The main number. A question counts 1 if the right scheme is at place 1, 1/2 at place 2, and so on to 1/10.
          After that it counts 0. This is the average.
        </dd>
        <dt>BM25</dt>
        <dd>The keyword search, the one in the box above.</dd>
        <dt>Title-only search</dt>
        <dd>It reads the titles alone. It shows how far names alone get, and nothing is claimed about it.</dd>
      </dl>
      <h3>What this test can say</h3>
      <p>
        One search is called better only if the 95% range of the difference in MRR@10 does not include 0. This rule was
        fixed before the test.
      </p>
      <ul className={styles.claims}>
        {test.differences.map(({ first, second, difference, claim }) => {
          const [value, low, high] = difference["mrr@10"];
          return (
            <li key={`${first} ${second}`}>
              <strong>{claim}</strong>
              <span>
                {NAMES[first]} minus {NAMES[second]}: {three(value)} ({range(low, high)})
              </span>
            </li>
          );
        })}
      </ul>
    </>
  );
}
