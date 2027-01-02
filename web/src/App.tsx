import type { DevFile, TestFile } from "./data/types.ts";
import { useFile } from "./data/useFile.ts";
import { Desk } from "./parts/Desk.tsx";
import { Finding } from "./parts/Finding.tsx";
import styles from "./parts/form.module.css";
import { Head } from "./parts/Head.tsx";
import { How } from "./parts/How.tsx";
import { Questions } from "./parts/Questions.tsx";
import { Results } from "./parts/Results.tsx";
import type { IndexFile } from "./search/bm25.ts";

export function App() {
  const index = useFile<IndexFile>("index.json");
  const test = useFile<TestFile>("test.json");
  const dev = useFile<DevFile>("dev.json");
  const madeUp = [index, test, dev].some((file) => file.state === "ready" && file.data.made_up);

  return (
    <div className={styles.form}>
      <Head questions={test.state === "ready" ? test.data.questions : undefined} madeUp={madeUp} />
      <main>
        <Finding test={test} />
        <Desk test={test} index={index} />
        <Results test={test} />
        <Questions test={test} dev={dev} index={index} />
        <How />
      </main>
    </div>
  );
}
