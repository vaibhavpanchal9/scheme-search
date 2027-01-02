import { useSyncExternalStore } from "react";

// Below this width 70 columns are too narrow. Then the answer sheet has lines of ten bubbles.
const NARROW = "(max-width: 63.99em)";

function subscribe(changed: () => void) {
  const query = window.matchMedia(NARROW);
  query.addEventListener("change", changed);
  return () => query.removeEventListener("change", changed);
}

export const useNarrow = () => useSyncExternalStore(subscribe, () => window.matchMedia(NARROW).matches);
