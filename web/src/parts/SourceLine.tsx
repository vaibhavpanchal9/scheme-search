import { day } from "../data/numbers.ts";
import type { Shown } from "../search/bm25.ts";

/** Where a text comes from: the licence of an article, or the day an official page was saved. */
export function SourceLine({ document }: { document: Shown }) {
  if (document.source === "official") {
    return <>Official page{document.saved_on && `, saved on ${day(document.saved_on)}`}. It may have changed.</>;
  }
  return (
    <>
      Wikipedia article, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>
      {document.revision_id && (
        <>
          , <a href={new URL(`/w/index.php?oldid=${document.revision_id}`, document.url).href}>the version used</a>
        </>
      )}
      .
    </>
  );
}
