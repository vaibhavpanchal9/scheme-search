import styles from "./parts.module.css";

export function Failed({ what, again }: { what: string; again: () => void }) {
  return (
    <p role="alert">
      {what} could not be loaded. Please check your connection.{" "}
      <button type="button" className={styles.second} onClick={again}>
        Try again
      </button>
    </p>
  );
}
