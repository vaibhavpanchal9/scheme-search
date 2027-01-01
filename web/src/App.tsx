import styles from "./App.module.css";
import type { DevFile, TestFile } from "./data/types.ts";
import { useFile } from "./data/useFile.ts";
import { Finding } from "./parts/Finding.tsx";
import { How } from "./parts/How.tsx";
import { Questions } from "./parts/Questions.tsx";
import { Results } from "./parts/Results.tsx";
import { SearchBox } from "./parts/SearchBox.tsx";
import type { IndexFile } from "./search/bm25.ts";

export function App() {
  const index = useFile<IndexFile>("index.json");
  const test = useFile<TestFile>("test.json");
  const dev = useFile<DevFile>("dev.json");
  const madeUp = [index, test, dev].some((file) => file.state === "ready" && file.data.made_up);

  return (
    <div className={styles.page}>
      <header>
        {madeUp && (
          <p className={styles.madeUp}>
            <strong>Made-up data.</strong> Every scheme, question and number on this page is invented.
          </p>
        )}
        <h1 className={styles.headline}>Which search finds the right scheme?</h1>
        <p className={styles.author}>
          by <a href="https://github.com/vaibhavpanchal9">Vaibhav Panchal</a>
        </p>
        <p className={styles.what}>
          A test of which kind of search finds the right Indian government scheme when people ask in their own words.
        </p>
        <p className={styles.not}>A search test, not an official source.</p>
      </header>
      <main>
        <Finding test={test} />
        <SearchBox index={index} examples={test.state === "ready" ? test.data.by_question.slice(0, 3) : []} />
        <Results test={test} />
        <Questions test={test} dev={dev} index={index} />
        <How />
      </main>
    </div>
  );
}
