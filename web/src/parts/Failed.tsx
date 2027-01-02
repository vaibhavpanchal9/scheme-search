export function Failed({ what, again }: { what: string; again: () => void }) {
  return (
    <p role="alert">
      {what} could not be loaded. Please check your connection.{" "}
      <button type="button" onClick={again}>
        Try again
      </button>
    </p>
  );
}
