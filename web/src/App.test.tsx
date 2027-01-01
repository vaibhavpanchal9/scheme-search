import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import devJson from "../made-up/dev.json";
import indexJson from "../made-up/index.json";
import testJson from "../made-up/test.json";
import { App } from "./App.tsx";
import { range, three } from "./data/numbers.ts";
import { type DevFile, MEASURES, METHODS, NAMES, type TestFile } from "./data/types.ts";
import styles from "./parts/parts.module.css";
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
};

test("the page says what it is, and its parts stand in the agreed order", async () => {
  await open();
  const text = document.body.textContent ?? "";
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Which search finds the right scheme?");
  expect(text).toContain("A search test, not an official source");
  expect(screen.getAllByRole("heading", { level: 2 }).map((one) => one.textContent)).toEqual([
    "What the test found",
    "Try the keyword search",
    "The numbers",
    "The questions",
    "How it was made",
  ]);
  expect(screen.getByRole("heading", { level: 1 }).nextElementSibling).toHaveTextContent("by Vaibhav Panchal");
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

test("no shared word gives a sentence and no result, and a test question can be tried", async () => {
  await open();
  const box = within(section("Try the keyword search"));
  await ask("xylophone");
  expect(box.getByRole("status")).toHaveTextContent("No document shares a word with this question.");
  expect(box.queryAllByRole("heading", { level: 3 })).toHaveLength(0);
  const example = file.by_question[0]?.question as string;
  await userEvent.click(box.getByRole("button", { name: example }));
  expect(screen.getByRole("searchbox")).toHaveValue(example);
  expect(box.getAllByRole("heading", { level: 3 })).toHaveLength(5);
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

test("only the three sentences of the file say who is better, above the search box", async () => {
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
  const part = within(section("The questions"));
  for (const [at, question] of [...file.by_question, ...dev.by_question].entries()) {
    await userEvent.selectOptions(part.getByRole("combobox"), String(at));
    expect(document.querySelector("blockquote")).toHaveTextContent(question.question);
    const onlyDev = part.queryByText(/only served to choose the settings\.$/);
    expect(onlyDev !== null).toBe(at >= file.by_question.length);
    for (const method of METHODS) {
      const { top, place } = question.methods[method];
      const list = part.getByRole("list", { name: NAMES[method] });
      const items = within(list).queryAllByRole("listitem");
      expect(items).toHaveLength(Math.min(top.length, 5));
      const right = items.map((one) => one.textContent?.includes("Right scheme"));
      expect(right).toEqual(top.slice(0, 5).map(([doc_id]) => question.right.includes(doc_id)));
      const said = list.parentElement?.textContent;
      if (place) expect(said).toContain(`at place ${place}`);
      else expect(said).toMatch(/not in the first 10|No (title|document) shares/);
    }
  }
});

test("the list has the test questions first, and the dev questions in a group of their own", async () => {
  await open();
  const groups = within(screen.getByRole("combobox")).getAllByRole("group") as HTMLOptGroupElement[];
  expect(groups.map((one) => one.label)).toEqual([
    `Test questions (${file.by_question.length})`,
    `Dev questions (${dev.by_question.length}), only for choosing the settings`,
  ]);
  const texts = groups.map((one) => [...one.querySelectorAll("option")].map((option) => option.textContent));
  const wanted = [file, dev].map((one) => one.by_question.map((q) => `${Number(q.id.slice(1))}. ${q.question}`));
  expect(texts).toEqual(wanted);
});

test("without the dev file the test questions are there, and it can be asked for again", async () => {
  answers["./dev.json"] = async () => undefined;
  render(<App />);
  expect(await screen.findByRole("alert")).toHaveTextContent("The dev questions could not be loaded");
  expect(await screen.findByRole("group")).toHaveAttribute("label", `Test questions (${file.by_question.length})`);
  answers["./dev.json"] = async () => dev;
  await userEvent.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByRole("group", { name: /^Dev/ })).toBeVisible();
});

test("Next and Previous go round in a circle, through both groups", async () => {
  await open();
  const part = within(section("The questions"));
  await userEvent.click(part.getByRole("button", { name: "Previous" }));
  expect(part.getByRole("combobox")).toHaveValue(String(file.by_question.length + dev.by_question.length - 1));
  await userEvent.click(part.getByRole("button", { name: "Next" }));
  expect(part.getByRole("combobox")).toHaveValue("0");
});

test("a slow index holds nothing back, and the question is answered when it comes", async () => {
  let letGo = (_: unknown) => {};
  answers["./index.json"] = () => new Promise((done) => (letGo = done));
  render(<App />);
  expect(await screen.findByRole("table")).toBeVisible();
  await ask("boat net");
  expect(screen.getByRole("status")).toHaveTextContent("still loading");
  letGo(index);
  await waitFor(() => expect(screen.getByRole("status")).toHaveTextContent(/document/));
  expect(document.querySelector("mark")).not.toBeNull();
});

test("a file that does not come can be asked for again", async () => {
  answers["./index.json"] = async () => undefined;
  render(<App />);
  const box = within(section("Try the keyword search"));
  expect(await box.findByRole("alert")).toHaveTextContent("could not be loaded");
  answers["./index.json"] = async () => index;
  await userEvent.click(box.getByRole("button", { name: "Try again" }));
  expect(await screen.findByRole("combobox")).toBeVisible();
  expect(screen.queryByRole("alert")).toBeNull();
});
