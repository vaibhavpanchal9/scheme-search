import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import devJson from "../made-up/dev.json";
import indexJson from "../made-up/index.json";
import testJson from "../made-up/test.json";
import { App } from "./App.tsx";
import { range, three } from "./data/numbers.ts";
import { LEVELS, type Level } from "./data/sheet.ts";
import { type DevFile, MEASURES, METHODS, NAMES, type Question, type TestFile } from "./data/types.ts";
import styles from "./parts/results.module.css";
import { type IndexFile, Search } from "./search/bm25.ts";

const index = indexJson as unknown as IndexFile;
const file = testJson as unknown as TestFile;
const dev = devJson as unknown as DevFile;

type Answer = () => Promise<unknown>;
let answers: Record<string, Answer>;

beforeEach(() => {
  answers = { "./index.json": async () => index, "./test.json": async () => file, "./dev.json": async () => dev };
  vi.stubGlobal("fetch", async (address: string) => {
    const content = await (answers[address] as Answer)();
    return { ok: content !== undefined, status: 404, json: async () => content };
  });
});

async function ask(question: string) {
  await userEvent.type(screen.getByRole("searchbox"), `${question}{Enter}`);
}
const section = (name: string) => screen.getByRole("region", { name });
const open = async () => {
  render(<App />);
  await screen.findByRole("group", { name: /^Dev questions/ });
  await screen.findAllByRole("heading", { level: 3, name: "Hybrid search" });
};
const number = (question: Question) => Number(question.id.slice(1));
const columns = () => within(screen.getByRole("toolbar", { name: "The questions" })).getAllByRole("button");
const levels = (part: Element) =>
  [...part.querySelectorAll("[data-level]")].map((one) => one.getAttribute("data-level"));
const wanted = (question: Question) =>
  METHODS.map((method): Level => {
    const { place } = question.methods[method];
    if (place === null) return "missed";
    if (place === 1) return "one";
    return place < 6 ? "five" : "ten";
  });

test("the page says what it is, and its parts stand in the agreed order", async () => {
  await open();
  const text = document.body.textContent ?? "";
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Which search finds the right scheme?");
  expect(text).toContain("A search test, not an official source");
  expect(screen.getAllByRole("heading", { level: 2 }).map((one) => one.textContent)).toEqual([
    "What the test found",
    "The answer sheet",
    "Try the keyword search",
    "Question 31",
    "The numbers",
    `All ${file.by_question.length + dev.by_question.length} questions`,
    "How it was made",
  ]);
  // The letters stand in boxes of their own, and still the link has one name: this one.
  const author = screen.getByRole("link", { name: "Vaibhav Panchal" });
  expect(author).toHaveAttribute("href", "https://github.com/vaibhavpanchal9");
  expect(section("How it was made")).toHaveTextContent(
    "Vaibhav made the rules and wrote the questions, and Claude Code wrote the code.",
  );
  const links = within(section("How it was made")).getAllByRole("link");
  expect(links.map((one) => one.getAttribute("href"))).toEqual([
    "https://github.com/vaibhavpanchal9/scheme-search/blob/main/README.md#what-is-weak-or-missing",
    "https://github.com/vaibhavpanchal9/scheme-search",
    "https://github.com/vaibhavpanchal9/scheme-search/blob/main/docs/decisions.md",
    "https://github.com/vaibhavpanchal9/scheme-search/blob/main/data/ATTRIBUTION.md",
    "https://www.myscheme.gov.in/",
    expect.stringContaining("OFL.txt"),
  ]);
});

test("made-up data is named at the top, at the finding, at the chart and at the table", async () => {
  await open();
  expect(screen.getByText("Made-up data.")).toBeVisible();
  expect(section("What the test found")).toHaveTextContent("These sentences are invented.");
  expect(screen.getByRole("figure")).toHaveTextContent("These numbers are invented.");
  expect(screen.getByRole("table")).toHaveTextContent("These numbers are invented.");
});

test.each(["./index.json", "./test.json", "./dev.json"])(
  "one made-up file is enough for the line: %s",
  async (name) => {
    const real = { "./index.json": index, "./test.json": file, "./dev.json": dev };
    for (const [address, content] of Object.entries(real)) {
      answers[address] = async () => ({ ...content, made_up: address === name ? true : undefined });
    }
    await open();
    expect(screen.getByText("Made-up data.")).toBeVisible();
  },
);

test("files without the mark show no such line", async () => {
  answers = {
    "./index.json": async () => ({ ...index, made_up: undefined }),
    "./test.json": async () => ({ ...file, made_up: undefined }),
    "./dev.json": async () => ({ ...dev, made_up: undefined }),
  };
  await open();
  expect(document.body).not.toHaveTextContent(/made-up data|invented\./i);
});

test("a search shows title, link, marked words, and the licence or the saving date", async () => {
  await open();
  await ask("a sewing machine for widows");
  const found = new Search(index).rank("a sewing machine for widows");
  const results = within(section("Try the keyword search")).getAllByRole("heading", { level: 3 });
  expect(results).toHaveLength(5);
  const items = results.map((one) => one.closest("li") as HTMLElement);
  const documents = found.slice(0, 5).map((hit) => index.documents.find((d) => d.doc_id === hit.doc_id));
  expect(results.map((one) => one.textContent)).toEqual(documents.map((one) => one?.title));
  const links = results.map((one) => within(one).getByRole("link").getAttribute("href"));
  expect(links).toEqual(documents.map((one) => one?.url));

  const official = items.find((one) => one.textContent?.includes("Official page")) as HTMLElement;
  expect(official).toHaveTextContent("Official page, saved on 1 January 2027. It may have changed.");
  const article = items.find((one) => one.textContent?.includes("Wikipedia")) as HTMLElement;
  expect(within(article).getByRole("link", { name: "CC BY-SA 4.0" })).toBeVisible();
  expect(within(article).getByRole("link", { name: "the version used" })).toHaveAttribute(
    "href",
    "https://example.org/w/index.php?oldid=1001",
  );
  const marks = [...(items[0] as HTMLElement).querySelectorAll("mark")].map((one) => one.textContent?.toLowerCase());
  expect(new Set(marks)).toEqual(new Set(["sewing", "machine", "widows"]));
});

test("a button shows the whole passage, and another one five more documents", async () => {
  await open();
  await ask("a sewing machine for widows");
  const box = within(section("Try the keyword search"));
  const button = box.getAllByRole("button", { name: /whole passage/ })[0] as HTMLElement;
  const item = button.closest("li") as HTMLElement;
  expect(item).toHaveTextContent("…");
  await userEvent.click(button);
  expect(item).not.toHaveTextContent("…");
  expect(within(item).getByRole("button")).toHaveAttribute("aria-expanded", "true");

  await userEvent.click(box.getByRole("button", { name: "Show 5 more" }));
  const links = box.getAllByRole("heading", { level: 3 }).map((one) => within(one).getByRole("link"));
  expect(links).toHaveLength(10);
  expect(links[5]).toHaveFocus();
  expect(box.queryByRole("button", { name: /more$/ })).toBeNull();
});

test("no shared word gives a sentence and no result", async () => {
  await open();
  const box = within(section("Try the keyword search"));
  await ask("xylophone");
  expect(box.getByRole("status")).toHaveTextContent("No document shares a word with this question.");
  expect(box.queryAllByRole("heading", { level: 3 })).toHaveLength(0);
});

test("below the box stands the open question or the results, whichever was asked for last", async () => {
  await open();
  const box = within(section("Try the keyword search"));
  const question = file.by_question[0]?.question as string;
  await userEvent.click(screen.getByRole("button", { name: "Search with this question" }));
  expect(screen.getByRole("searchbox")).toHaveValue(question);
  expect(box.getAllByRole("heading", { level: 3 })).toHaveLength(5);
  expect(screen.queryByRole("region", { name: "Question 31" })).toBeNull();
  await userEvent.click(box.getByRole("button", { name: "Back to the open question" }));
  expect(section("Question 31")).toHaveTextContent(question);
  expect(box.queryAllByRole("heading", { level: 3 })).toHaveLength(0);
  await ask("boat net");
  await userEvent.click(columns()[2] as HTMLElement);
  expect(section("Question 33, in Hinglish")).toBeVisible();
  expect(box.queryAllByRole("heading", { level: 3 })).toHaveLength(0);
});

test("the box says for how many test questions the keyword search has the right scheme in the first 5", async () => {
  await open();
  const count = (questions: Question[]) =>
    questions.filter(({ methods }) => methods.bm25.place !== null && methods.bm25.place <= 5).length;
  const said = (questions: Question[]) =>
    `first 5 for only ${count(questions)} of the ${questions.length} test questions, so the right one can be missing here.`;
  expect(section("Try the keyword search")).toHaveTextContent(said(file.by_question));
  // The number is the one of the table, too.
  expect(count(file.by_question)).toBe(Math.round(file.methods.bm25["recall@5"][0] * file.questions));

  // Another file gives another number. So it is counted, and not written by hand.
  cleanup();
  const fewer = file.by_question.slice(0, 4);
  answers["./test.json"] = async () => ({ ...file, questions: 4, by_question: fewer });
  await open();
  expect(count(fewer)).not.toBe(count(file.by_question));
  expect(section("Try the keyword search")).toHaveTextContent(said(fewer));
});

test("the sheet has one column for each test question, in the order of the numbers, as the file says", async () => {
  // In the real file two questions stand at the end, because they were written again.
  // And one question gets the places at which a bubble changes.
  const edges = { title: 1, bm25: 5, meaning: 6, hybrid: 10 };
  const questions = file.by_question.map((question, at) => {
    if (at !== 4) return question;
    const methods = Object.fromEntries(METHODS.map((m) => [m, { ...question.methods[m], place: edges[m] }]));
    return { ...question, methods } as Question;
  });
  const mixed = [...questions.slice(3), ...questions.slice(0, 3)];
  answers["./test.json"] = async () => ({ ...file, by_question: mixed });
  await open();
  expect(columns()).toHaveLength(file.by_question.length);
  questions.forEach((question, at) => {
    const column = columns()[at] as HTMLElement;
    expect(levels(column)).toEqual(wanted(question));
    const places = METHODS.map((method) => {
      const { place } = question.methods[method];
      return `${NAMES[method]}: ${place === null ? "not in the first 10" : `place ${place}`}`;
    });
    const language = question.lang === "hinglish" ? ", in Hinglish" : "";
    expect(column).toHaveAccessibleName(`Question ${number(question)}${language}. ${places.join(", ")}`);
    // The small mark of a Hinglish question, and nothing for the others.
    expect(column.querySelectorAll("svg")).toHaveLength(question.lang === "hinglish" ? 1 : 0);
  });
  expect(levels(columns()[4] as HTMLElement)).toEqual(["one", "five", "ten", "ten"]);
  expect(new Set(questions.flatMap(wanted))).toEqual(new Set(Object.keys(LEVELS)));
});

test("the sheet counts the first 5 of every search, and no row stands out", async () => {
  await open();
  const sheet = section("The answer sheet");
  METHODS.forEach((method) => {
    const count = Math.round(file.methods[method]["recall@5"][0] * file.questions);
    const name = within(sheet).getByText(NAMES[method]).closest("p") as HTMLElement;
    expect(name.nextElementSibling).toHaveTextContent(`${count} of ${file.questions} in the first 5`);
  });
  const counts = [...sheet.querySelectorAll("p")].filter((one) => /in the first 5$/.test(one.textContent ?? ""));
  expect(counts).toHaveLength(METHODS.length);
  expect(new Set(counts.map((one) => one.outerHTML.replace(/<b>\d+<\/b>/, ""))).size).toBe(1);
});

test("one question is one column: a click or the arrow keys open it, and only it is marked", async () => {
  await open();
  const last = file.by_question.length - 1;
  const shows = (at: number) => {
    const question = file.by_question[at] as Question;
    expect(screen.getByRole("region", { name: new RegExp(`^Question ${number(question)}\\b`) })).toHaveTextContent(
      question.question,
    );
    expect(columns().map((one) => one.getAttribute("aria-pressed") === "true")).toEqual(
      columns().map((_, place) => place === at),
    );
    // The whole sheet is one stop for the Tab key.
    expect(columns().filter((one) => one.tabIndex === 0)).toEqual([columns()[at]]);
  };
  shows(0);
  // A bubble of the third row belongs to the same button as the whole column.
  await userEvent.click(columns()[5]?.querySelectorAll("[data-level]")[2] as Element);
  shows(5);
  await userEvent.keyboard("{ArrowRight}");
  shows(6);
  expect(columns()[6]).toHaveFocus();
  await userEvent.keyboard("{ArrowLeft}{ArrowLeft}");
  shows(4);
  await userEvent.keyboard("{End}{ArrowRight}");
  shows(last);
  await userEvent.keyboard("{Home}{ArrowLeft}");
  shows(0);
});

test("on a phone each search has lines of ten, and a tap marks the question in all four blocks", async () => {
  vi.stubGlobal("matchMedia", () => ({ matches: true, addEventListener: () => {}, removeEventListener: () => {} }));
  await open();
  const blocks = screen.getAllByRole("toolbar");
  expect(blocks.map((one) => one.getAttribute("aria-labelledby"))).toHaveLength(METHODS.length);
  METHODS.forEach((method, n) => {
    const block = blocks[n] as HTMLElement;
    expect(block).toHaveAccessibleName(NAMES[method]);
    expect(levels(block)).toEqual(file.by_question.map((question) => wanted(question)[n]));
    // Before every tenth bubble stands the number with which the line begins.
    const starts = [...block.children].filter((one) => one.tagName === "SPAN").map((one) => one.textContent);
    expect(starts).toEqual(["31", "41"]);
    expect(block.children[11]).toHaveTextContent("41");
  });
  await userEvent.click(within(blocks[2] as HTMLElement).getAllByRole("button")[1] as HTMLElement);
  for (const block of blocks) {
    const marked = within(block).getAllByRole("button", { pressed: true });
    expect(marked).toEqual([within(block).getAllByRole("button")[1]]);
  }
  expect(screen.getByRole("region", { name: /^Question 32/ })).toBeVisible();
  await userEvent.keyboard("{ArrowDown}");
  expect(screen.getByRole("region", { name: /^Question 42/ })).toBeVisible();
});

test("a Hinglish question has a mark with a legend, and the page writes no sentence about it", async () => {
  await open();
  expect(within(section("The answer sheet")).getByText("Hinglish question")).toBeVisible();
  const text = [...document.querySelectorAll("p, dd, li, td, figcaption, caption")]
    .map((one) => one.textContent ?? "")
    .filter((one) => one.includes("Hinglish") && one !== "Hinglish question");
  // What is left are only the questions themselves, with "in Hinglish" for a screen reader.
  for (const one of text) expect(one).toMatch(/^\d+, in Hinglish /);
});

test("the table holds the numbers of the file, with the main number first and plain words", async () => {
  await open();
  const heads = screen.getAllByRole("columnheader").map((one) => one.textContent);
  expect(heads).toEqual([
    "Method",
    "MRR@10 the main number",
    "At place 1 Recall@1",
    "In the first 5 Recall@5",
    "In the first 10 Recall@10",
  ]);
  const rows = within(screen.getByRole("table")).getAllByRole("row").slice(1);
  expect(rows.map((row) => within(row).getByRole("rowheader").textContent)).toEqual(METHODS.map((m) => NAMES[m]));
  METHODS.forEach((method, n) => {
    const cells = within(rows[n] as HTMLElement).getAllByRole("cell");
    MEASURES.forEach((measure, at) => {
      const [value, low, high] = file.methods[method][measure];
      expect(cells[at]).toHaveTextContent(`${three(value)} ${range(low, high)}`);
    });
  });
});

test("the chart puts each value and its range at the right place, and all methods look the same", async () => {
  await open();
  const tracks = [...screen.getByRole("figure").querySelectorAll("[data-method]")];
  expect(tracks.map((one) => one.getAttribute("data-method"))).toEqual([...METHODS]);
  const places = (one: Element | null, ...names: string[]) =>
    names.map((name) => Number.parseFloat(one?.getAttribute(name) ?? "") / 100);
  METHODS.forEach((method, n) => {
    const [value, low, high] = file.methods[method]["mrr@10"];
    const track = tracks[n] as Element;
    const [x] = places(track.querySelector("circle"), "cx");
    const [from, to] = places(track.querySelector(`.${styles.spread}`), "x1", "x2");
    expect(x).toBeCloseTo(value, 4);
    expect(from).toBeCloseTo(low, 4);
    expect(to).toBeCloseTo(high, 4);
    expect(track.querySelector("title")).toHaveTextContent(`${NAMES[method]}: ${three(value)} (${range(low, high)})`);
  });
  const look = tracks.map((one) => one.innerHTML.replace(/<title>.*?<\/title>|(cx|x1|x2)="[^"]*"/g, ""));
  expect(new Set(look).size).toBe(1);
  expect(within(screen.getByRole("figure")).getByText("0.25")).toHaveAttribute("x", "25.000%");
});

test("only the three sentences of the file say who is better, at the top", async () => {
  const claims = [
    "Meaning search is better than BM25.",
    "Hybrid search and BM25: this test cannot tell them apart.",
    "X.",
  ];
  const differences = file.differences.map((row, n) => ({ ...row, claim: claims[n] }));
  answers["./test.json"] = async () => ({ ...file, differences });
  await open();
  const sentences = within(section("What the test found")).getAllByRole("listitem");
  expect(sentences.map((one) => one.textContent)).toEqual(claims);
  const link = within(section("What the test found")).getByRole("link", { name: "See the numbers" });
  expect(document.querySelector(link.getAttribute("href") as string)).toBe(section("The numbers"));
  // The sentences stand on the page once. Everything else on it says nothing about better or worse.
  let text = document.body.textContent ?? "";
  for (const claim of claims) {
    expect(text.split(claim)).toHaveLength(2);
    text = text.replace(claim, "");
  }
  expect(text).not.toMatch(/better than|worse|\bbest\b|\bwins?\b|cannot tell/i);
  const gaps = within(section("The numbers")).getAllByRole("listitem");
  file.differences.forEach(({ first, second, difference }, n) => {
    const [value, low, high] = difference["mrr@10"];
    expect(gaps[n]).toHaveTextContent(`${NAMES[first]} minus ${NAMES[second]}: ${three(value)} (${range(low, high)})`);
  });
  // No number of the table stands out: that would be a claim too.
  expect(screen.getByRole("table").querySelector("strong, b, mark, em")).toBeNull();
});

test("every question shows the first 5 documents of each search, with a mark at the right scheme", async () => {
  await open();
  const part = within(section(`All ${file.by_question.length + dev.by_question.length} questions`));
  const seen: string[] = [];
  for (const page of part
    .getAllByRole("button", { pressed: false })
    .concat(part.getByRole("button", { pressed: true }))) {
    await userEvent.click(page);
    for (const row of part.getAllByRole("button", { expanded: false })) {
      const question = [...file.by_question, ...dev.by_question].find(
        (one) => one.question === row.querySelector("[lang]")?.textContent,
      ) as Question;
      seen.push(question.id);
      expect(levels(row)).toEqual(wanted(question));
      await userEvent.click(row);
      const item = within(row.closest("li") as HTMLElement);
      for (const method of METHODS) {
        const { top, place } = question.methods[method];
        const list = item.getByRole("list", { name: NAMES[method] });
        const items = within(list).queryAllByRole("listitem");
        expect(items).toHaveLength(Math.min(top.length, 5));
        const right = items.map((one) => one.textContent?.includes("Right scheme"));
        expect(right).toEqual(top.slice(0, 5).map(([doc_id]) => question.right.includes(doc_id)));
        const said = list.parentElement?.textContent;
        if (place) expect(said).toContain(`at place ${place}`);
        else expect(said).toMatch(/not in the first 10|No (title|document) shares/);
      }
      await userEvent.click(row);
    }
  }
  expect(seen.sort()).toEqual([...file.by_question, ...dev.by_question].map(({ id }) => id).sort());
});

test("the list has ten questions at a time, and the dev questions stand in a group of their own", async () => {
  await open();
  const groups = ["Test questions", "Dev questions"].map((name) =>
    screen.getByRole("group", { name: new RegExp(`^${name} \\(\\d+\\)$`) }),
  );
  const pages = groups.map((one) =>
    within(one)
      .getAllByRole("button")
      .map((button) => button.textContent),
  );
  expect(pages).toEqual([["31\u201340", "41\u201342"], ["1\u20135"]]);
  expect(groups[0]).toHaveTextContent(`Test questions (${file.by_question.length})`);
  expect(groups[1]).toHaveTextContent(`Dev questions (${dev.by_question.length})`);
  expect(groups[1]).toHaveTextContent("They only served to choose the settings.");
  const shown = () =>
    within(screen.getByRole("list", { name: /^(Test|Dev) questions \d+ to \d+$/ }))
      .getAllByRole("button")
      .map((one) => one.querySelector("[lang]")?.textContent);
  expect(shown()).toEqual(file.by_question.slice(0, 10).map(({ question }) => question));
  await userEvent.click(within(groups[1] as HTMLElement).getByRole("button"));
  expect(shown()).toEqual(dev.by_question.map(({ question }) => question));
  expect(screen.getByRole("list", { name: "Dev questions 1 to 5" })).toBeVisible();
  // The dev questions are not on the sheet.
  expect(columns()).toHaveLength(file.by_question.length);
});

test("without the dev file the test questions are there, and it can be asked for again", async () => {
  answers["./dev.json"] = async () => undefined;
  render(<App />);
  expect(await screen.findByRole("alert")).toHaveTextContent("The dev questions could not be loaded");
  expect(await screen.findByRole("group")).toHaveTextContent(`Test questions (${file.by_question.length})`);
  answers["./dev.json"] = async () => dev;
  await userEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByRole("group", { name: /^Dev/ })).toBeVisible();
});

test("Next and Previous go round in a circle", async () => {
  await open();
  const numbers = file.by_question.map(number);
  await userEvent.click(screen.getByRole("button", { name: "Previous" }));
  expect(screen.getByRole("region", { name: new RegExp(`^Question ${numbers.at(-1)}\\b`) })).toBeVisible();
  await userEvent.click(screen.getByRole("button", { name: "Next" }));
  expect(section("Question 31")).toBeVisible();
});

test("a slow index holds nothing back, and the question is answered when it comes", async () => {
  let letGo = (_: unknown) => {};
  answers["./index.json"] = () => new Promise((done) => (letGo = done));
  render(<App />);
  expect(await screen.findByRole("table")).toBeVisible();
  expect(columns()).toHaveLength(file.by_question.length);
  const box = within(section("Try the keyword search"));
  await ask("boat net");
  expect(box.getByRole("status")).toHaveTextContent("still loading");
  letGo(index);
  await waitFor(() => expect(box.getByRole("status")).toHaveTextContent(/document/));
  expect(document.querySelector("mark")).not.toBeNull();
});

test("a file that does not come can be asked for again", async () => {
  answers["./index.json"] = async () => undefined;
  render(<App />);
  const box = within(section("Try the keyword search"));
  expect(await box.findByRole("alert")).toHaveTextContent("could not be loaded");
  answers["./index.json"] = async () => index;
  await userEvent.click(box.getByRole("button", { name: "Try again" }));
  expect(await screen.findAllByRole("heading", { level: 3, name: "Hybrid search" })).not.toHaveLength(0);
  expect(screen.queryByRole("alert")).toBeNull();
});
