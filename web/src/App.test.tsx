import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import indexJson from "../made-up/index.json";
import testJson from "../made-up/test.json";
import { App } from "./App.tsx";
import { range, three } from "./data/numbers.ts";
import { MEASURES, METHODS, NAMES, type TestFile } from "./data/types.ts";
import { type IndexFile, Search } from "./search/bm25.ts";

const index = indexJson as unknown as IndexFile;
const file = testJson as unknown as TestFile;

type Answer = () => Promise<unknown>;
let answers: Record<string, Answer>;

beforeEach(() => {
  answers = { "./index.json": async () => index, "./test.json": async () => file };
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
  await screen.findByRole("combobox");
};

test("the page says what it is, and its parts stand in the agreed order", async () => {
  await open();
  const text = document.body.textContent ?? "";
  expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Which search finds the right scheme?");
  expect(text).toContain("A search test, not an official source");
  expect(screen.getAllByRole("heading", { level: 2 }).map((one) => one.textContent)).toEqual([
    "Try the keyword search",
    "The results of the test",
    "The test questions",
    "How it was made",
  ]);
  const links = within(section("How it was made")).getAllByRole("link");
  expect(links.map((one) => one.getAttribute("href"))).toEqual([
    "https://github.com/vaibhavpanchal9/scheme-search",
    "https://github.com/vaibhavpanchal9/scheme-search/blob/main/docs/decisions.md",
    "https://github.com/vaibhavpanchal9/scheme-search/blob/main/data/ATTRIBUTION.md",
    "https://www.myscheme.gov.in/",
  ]);
});

test("made-up data is named at the top and at the table, and real data is not", async () => {
  await open();
  expect(screen.getByText("Made-up data.")).toBeVisible();
  expect(screen.getByRole("table")).toHaveTextContent("These numbers are invented.");
});

test("files without the mark show no such line", async () => {
  answers = {
    "./index.json": async () => ({ ...index, made_up: undefined }),
    "./test.json": async () => ({ ...file, made_up: undefined }),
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

test("the table holds the numbers of the file", async () => {
  await open();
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

test("only the three sentences of the file say who is better", async () => {
  const claims = [
    "Meaning search is better than BM25.",
    "Hybrid search and BM25: this test cannot tell them apart.",
    "X.",
  ];
  const differences = file.differences.map((row, n) => ({ ...row, claim: claims[n] }));
  answers["./test.json"] = async () => ({ ...file, differences });
  await open();
  let text = section("The results of the test").textContent ?? "";
  for (const claim of claims) {
    expect(text.split(claim)).toHaveLength(2);
    text = text.replace(claim, "");
  }
  expect(text).not.toMatch(/better than|worse|\bbest\b|\bwins?\b|cannot tell/i);
  // No number of the table stands out: that would be a claim too.
  expect(screen.getByRole("table").querySelector("strong, b, mark, em")).toBeNull();
});

test("every question shows the first 5 documents of each search, with a mark at the right scheme", async () => {
  await open();
  const part = within(section("The test questions"));
  for (const [at, question] of file.by_question.entries()) {
    await userEvent.selectOptions(part.getByRole("combobox"), String(at));
    expect(document.querySelector("blockquote")).toHaveTextContent(question.question);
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

test("Next and Previous go round in a circle", async () => {
  await open();
  const part = within(section("The test questions"));
  await userEvent.click(part.getByRole("button", { name: "Previous" }));
  expect(part.getByRole("combobox")).toHaveValue(String(file.by_question.length - 1));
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
