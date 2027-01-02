import { useId, useMemo, useState } from "react";
import { inOrder, levelOf, numberOf } from "../data/sheet.ts";
import { type DevFile, METHODS, type Method, type Question, type TestFile } from "../data/types.ts";
import type { Loaded } from "../data/useFile.ts";
import type { IndexFile, Shown } from "../search/bm25.ts";
import { Answers, RightScheme } from "./Answers.tsx";
import { Failed } from "./Failed.tsx";
import form from "./form.module.css";
import { Hinglish, Legend, Mark } from "./Mark.tsx";
import styles from "./questions.module.css";

const PAGE = 10;
const SHORT: Record<Method, string> = { title: "Title-only", bm25: "BM25", meaning: "Meaning", hybrid: "Hybrid" };

type Props = { test: Loaded<TestFile>; dev: Loaded<DevFile>; index: Loaded<IndexFile> };

/** All questions, ten at a time. The dev questions stay apart, because the settings were chosen on them. */
export function Questions({ test, dev, index }: Props) {
  const id = useId();
  const [first, setFirst] = useState("");
  const groups = [
    { name: "Test questions", note: "", members: useInOrder(test) },
    {
      name: "Dev questions",
      note: "They only served to choose the settings.",
      members: useInOrder(dev),
    },
  ].map((group) => ({ ...group, pages: inPages(group.members) }));
  const all = groups.flatMap(({ pages, name, note }) => pages.map((members) => ({ members, name, note })));
  const page = all.find(({ members }) => members[0]?.id === first) ?? all[0];
  const count = groups.reduce((sum, { members }) => sum + members.length, 0);

  return (
    <section className={form.part} aria-labelledby={id}>
      <div className={form.side}>
        <h2 id={id}>All {test.state === "ready" && dev.state === "ready" && count} questions</h2>
        <p>Pick one to see the right scheme and the first 5 documents of every search.</p>
        <Legend />
      </div>
      <div>
        {(test.state === "loading" || dev.state === "loading") && <p className={form.block}>Loading the questions.</p>}
        {test.state === "failed" && (
          <div className={form.block}>
            <Failed what="The test questions" again={test.again} />
          </div>
        )}
        {dev.state === "failed" && (
          <div className={form.block}>
            <Failed what="The dev questions" again={dev.again} />
          </div>
        )}
        {index.state === "failed" && (
          <div className={form.block}>
            <Failed what="The titles of the documents" again={index.again} />
          </div>
        )}
        <div className={styles.groups}>
          {groups.map(
            ({ name, note, members, pages }) =>
              pages.length > 0 && (
                <fieldset key={name}>
                  <legend>
                    {name} ({members.length})
                  </legend>
                  {note && <p>{note}</p>}
                  <div>
                    {pages.map((one) => (
                      <button
                        type="button"
                        key={one[0]?.id}
                        aria-pressed={one === page?.members}
                        onClick={() => setFirst(one[0]?.id ?? "")}
                      >
                        {reach(one, "\u2013")}
                      </button>
                    ))}
                  </div>
                </fieldset>
              ),
          )}
        </div>
        {page && (
          <>
            <div className={styles.heads}>
              <p role="status">
                {page.name} {reach(page.members)}
              </p>
              <div aria-hidden="true">
                {METHODS.map((method) => (
                  <span key={method}>{SHORT[method]}</span>
                ))}
              </div>
            </div>
            <ol className={styles.list} aria-label={`${page.name} ${reach(page.members)}`}>
              {page.members.map((question) => (
                <Row
                  key={question.id}
                  question={question}
                  documents={index.state === "ready" ? index.data.documents : undefined}
                />
              ))}
            </ol>
          </>
        )}
      </div>
    </section>
  );
}

function Row({ question, documents }: { question: Question; documents: Shown[] | undefined }) {
  const [open, setOpen] = useState(false);
  return (
    <li>
      <button type="button" className={styles.row} aria-expanded={open} onClick={() => setOpen(!open)}>
        <span className={styles.number}>
          {numberOf(question)}
          {question.lang === "hinglish" && <Hinglish />}
        </span>{" "}
        <span lang={question.lang === "hinglish" ? "hi-Latn" : "en"}>{question.question}</span>
        <span className={styles.marks}>
          {METHODS.map((method) => (
            <Mark key={method} level={levelOf(question.methods[method].place)} />
          ))}
        </span>
        <svg className={styles.sign} viewBox="0 0 12 12" aria-hidden="true">
          <path d="M1 6h10" />
          {!open && <path d="M6 1v10" />}
        </svg>
      </button>
      {open && (
        <div className={styles.opened}>
          {documents ? (
            <>
              <RightScheme question={question} documents={documents} />
              <Answers question={question} documents={documents} />
            </>
          ) : (
            <p>The titles of the documents are not here yet.</p>
          )}
        </div>
      )}
    </li>
  );
}

const useInOrder = (file: Loaded<DevFile>) =>
  useMemo(() => (file.state === "ready" ? inOrder(file.data.by_question) : []), [file]);

/** Questions 31 to 40, 41 to 50, and so on. */
function inPages(questions: Question[]): Question[][] {
  const pages: Question[][] = [];
  for (let from = 0; from < questions.length; from += PAGE) pages.push(questions.slice(from, from + PAGE));
  return pages;
}

const reach = (page: Question[], to = " to ") =>
  `${numberOf(page[0] as Question)}${to}${numberOf(page[page.length - 1] as Question)}`;
