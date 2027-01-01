import { useCallback, useEffect, useState } from "react";

export type Loaded<T> = { state: "loading" } | { state: "failed"; again: () => void } | { state: "ready"; data: T };

/** Fetch one file of the page, after the page is drawn. So a slow file never holds the page back. */
export function useFile<T>(name: string): Loaded<T> {
  const [attempt, setAttempt] = useState(0);
  const [answer, setAnswer] = useState<{ data: T } | "failed" | null>(null);

  // biome-ignore lint/correctness/useExhaustiveDependencies: a new attempt must fetch again
  useEffect(() => {
    const stop = new AbortController();
    setAnswer(null);
    fetch(`./${name}`, { signal: stop.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`${name}: ${response.status}`);
        return response.json() as Promise<T>;
      })
      .then(
        (data) => !stop.signal.aborted && setAnswer({ data }),
        () => !stop.signal.aborted && setAnswer("failed"),
      );
    return () => stop.abort();
  }, [name, attempt]);

  const again = useCallback(() => setAttempt((before) => before + 1), []);
  if (answer === "failed") return { state: "failed", again };
  return answer ? { state: "ready", data: answer.data } : { state: "loading" };
}
