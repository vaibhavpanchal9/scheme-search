import { LEVELS, type Level } from "../data/sheet.ts";
import styles from "./mark.module.css";

/** One bubble. How far it is filled says how high the right scheme stood. */
export function Mark({ level }: { level: Level }) {
  return <span className={`${styles.mark} ${styles[level]}`} data-level={level} aria-hidden="true" />;
}

/** The small mark next to the number of a Hinglish question. */
export function Hinglish({ said = true }: { said?: boolean }) {
  return (
    <>
      <svg className={styles.hinglish} viewBox="0 0 8 8" aria-hidden="true">
        <path d="M4 0l4 4-4 4-4-4z" />
      </svg>
      {said && <span className="unseen">, in Hinglish</span>}
    </>
  );
}

export function Legend({ levels = true }: { levels?: boolean }) {
  return (
    <ul className={styles.legend}>
      {levels &&
        (Object.keys(LEVELS) as Level[]).map((level) => (
          <li key={level}>
            <Mark level={level} />
            {LEVELS[level]}
          </li>
        ))}
      <li>
        <Hinglish said={false} />
        Hinglish question
      </li>
    </ul>
  );
}
