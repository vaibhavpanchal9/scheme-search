import { range, three } from "../data/numbers.ts";
import { METHODS, NAMES, type TestFile } from "../data/types.ts";
import styles from "./results.module.css";

const TICKS = [0, 0.25, 0.5, 0.75, 1];
const MIDDLE = "50%";
const at = (number: number) => `${(number * 100).toFixed(3)}%`;

/**
 * MRR@10 as a picture: a dot for each value, and a line for its 95% range. All methods look the same and
 * keep their order, because marking the best one would be a claim. The table below is the text version.
 */
export function Chart({ test }: { test: TestFile }) {
  return (
    <figure className={styles.chart}>
      <figcaption>
        <strong>MRR@10 of each search.</strong> The dot is the value, and the line is its 95% range. 1 would be perfect.
        {test.made_up && " These numbers are invented."}
      </figcaption>
      <div aria-hidden="true">
        {METHODS.map((method) => {
          const [value, low, high] = test.methods[method]["mrr@10"];
          return (
            <div className={styles.row} key={method}>
              <span>{NAMES[method]}</span>
              <svg className={styles.track} data-method={method}>
                <title>{`${NAMES[method]}: ${three(value)} (${range(low, high)})`}</title>
                {/* The whole row shows the numbers when the mouse is over it, not only the dot. */}
                <rect width="100%" height="100%" fill="transparent" />
                {TICKS.map((tick) => (
                  <line key={tick} className={styles.grid} x1={at(tick)} x2={at(tick)} y1="0" y2="100%" />
                ))}
                <line className={styles.spread} x1={at(low)} x2={at(high)} y1={MIDDLE} y2={MIDDLE} />
                <circle className={styles.dot} cx={at(value)} cy={MIDDLE} r="7" />
              </svg>
            </div>
          );
        })}
        <div className={styles.row}>
          <span />
          <svg className={styles.axis} aria-hidden="true">
            {TICKS.map((tick) => (
              <text key={tick} x={at(tick)} y="1em" textAnchor="middle">
                {tick}
              </text>
            ))}
          </svg>
        </div>
      </div>
    </figure>
  );
}
