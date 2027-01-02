import { useId } from "react";
import { range, three } from "../data/numbers.ts";
import { MEASURES, METHODS, type Measure, NAMES, type TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import { Chart } from "./Chart.tsx";
import { Failed } from "./Failed.tsx";
import form from "./form.module.css";
import styles from "./results.module.css";

/** Plain words for each column, and the technical name below. */
const HEADS: Record<Measure, [string, string]> = {
  "mrr@10": ["MRR@10", "the main number"],
  "recall@1": ["At place 1", "Recall@1"],
  "recall@5": ["In the first 5", "Recall@5"],
  "recall@10": ["In the first 10", "Recall@10"],
};

/** The numbers of the test. Who is better is said by the sentences at the top, and not here. */
export function Results({ test }: { test: Loaded<TestFile> }) {
  const id = useId();
  return (
    <section className={form.part} id="numbers" aria-labelledby={id}>
      <div className={form.side}>
        <h2 id={id}>The numbers</h2>
        {test.state === "ready" && (
          <p>
            {test.data.questions} questions, {test.data.documents} documents. For each question the right scheme is
            known.
          </p>
        )}
        <dl className={styles.terms}>
          <dt>MRR@10</dt>
          <dd>
            A question counts 1 if the right scheme is at place 1, 1/2 at place 2, and so on to 1/10. After that it
            counts 0. This is the average.
          </dd>
          <dt>95% range</dt>
          <dd>The range the number moves in when the questions are drawn again and again.</dd>
          <dt>Title-only search</dt>
          <dd>It reads the titles alone. It shows how far names alone get, and nothing is claimed about it.</dd>
        </dl>
      </div>
      {test.state === "loading" && <p className={styles.waiting}>Loading the numbers.</p>}
      {test.state === "failed" && (
        <div className={form.block}>
          <Failed what="The numbers" again={test.again} />
        </div>
      )}
      {test.state === "ready" && <Numbers test={test.data} />}
    </section>
  );
}

function Numbers({ test }: { test: TestFile }) {
  return (
    <div>
      <Chart test={test} />
      {/* On a phone the rows become blocks. The roles are written out, because some browsers forget that it
          is a table when its parts are shown in another way. */}
      <table className={styles.table} role="table">
        <caption>
          MRR@10, and the share of questions with the right scheme at place 1, in the first 5 and in the first 10. Below
          each value: its 95% range.
          {test.made_up && " These numbers are invented."}
        </caption>
        <thead role="rowgroup">
          <tr role="row">
            <th scope="col" role="columnheader">
              Method
            </th>
            {MEASURES.map((measure) => (
              <th scope="col" role="columnheader" key={measure}>
                {HEADS[measure][0]} <span className={styles.technical}>{HEADS[measure][1]}</span>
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
                      {HEADS[measure][0]} <span className={styles.technical}>{HEADS[measure][1]}</span>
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
      <div className={`${form.block} ${styles.behind}`}>
        <h3>What stands behind the three sentences at the top</h3>
        <p>
          One search is called better only if the 95% range of the difference in MRR@10 does not include 0. This rule
          was fixed before the test. Whether two lines in the chart overlap decides nothing: every question went to all
          searches, so the difference is measured question by question.
        </p>
        <ul className={styles.differences}>
          {test.differences.map(({ first, second, difference }) => {
            const [value, low, high] = difference["mrr@10"];
            return (
              <li key={`${first} ${second}`}>
                {NAMES[first]} minus {NAMES[second]}: {three(value)} ({range(low, high)})
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
