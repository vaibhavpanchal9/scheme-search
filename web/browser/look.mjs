// The built page in a real browser: pictures, and what a picture cannot show. It looks at what is in dist/,
// so at the made-up page or, after the test, at the real one.
//
//   npm run build:made-up && npm run look
//
// It serves dist/ on this computer and opens it in the Chrome that is installed here, with an empty
// temporary profile and no window. Nothing is downloaded, and a request to any other address is refused
// and reported. It checks:
//   - at 360 and 1280 pixels: axe finds no fault (contrast, names, structure), nothing sticks out to the
//     side, and every control is large enough for a finger
//   - with the keyboard alone: every control is reached, shows the focus, and works
//   - while the index is still on its way, the page is there and can be used
// The pictures go into web/browser/pictures/, which git ignores.
import { spawn } from "node:child_process";
import { mkdirSync, rmSync } from "node:fs";
import { fileURLToPath } from "node:url";
import AxeBuilder from "@axe-core/playwright";
import { chromium } from "@playwright/test";

const WEB = fileURLToPath(new URL("../", import.meta.url));
const PICTURES = fileURLToPath(new URL("./pictures/", import.meta.url));
const PAGE = "http://127.0.0.1:4176/";
const WIDTHS = { phone: [360, 740], desktop: [1280, 900] };
const SMALLEST = 24; // pixels, the least that WCAG 2.2 asks for

const problems = [];
const expect = (fine, what) => {
  console.log(`${fine ? "ok     " : "PROBLEM"} ${what}`);
  if (!fine) problems.push(what);
};

rmSync(PICTURES, { recursive: true, force: true });
mkdirSync(PICTURES, { recursive: true });
const server = spawn("node_modules/.bin/vite", ["preview", "--port", "4176", "--strictPort", "--host", "127.0.0.1"], {
  cwd: WEB,
  stdio: "ignore",
});
let browser;

async function open([width, height], beforeIndex) {
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2 });
  const page = await context.newPage();
  page.setDefaultTimeout(5000);
  page.on("pageerror", (error) => expect(false, `an error on the page: ${error.message}`));
  await context.route("**/*", async (route) => {
    const address = route.request().url();
    if (!address.startsWith(PAGE)) {
      expect(false, `the page asked for ${address}`);
      return route.abort();
    }
    if (beforeIndex && address.endsWith("index.json")) await beforeIndex;
    return route.continue();
  });
  await page.goto(PAGE);
  return page;
}

async function look(page, name) {
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: `${PICTURES}${name}-first-screen.png` });
  // One picture for each part: a browser cannot draw a picture as high as the whole page on a phone.
  const parts = { top: page.locator("header"), finding: 0, search: 1, numbers: 2, questions: 3, how: 4 };
  for (const [part, where] of Object.entries(parts)) {
    const box = typeof where === "number" ? page.locator("main > section").nth(where) : where;
    const { y, height } = await box.boundingBox();
    const clip = { x: 0, y: y + (await page.evaluate(() => window.scrollY)), width: page.viewportSize().width, height };
    await page.screenshot({ path: `${PICTURES}${name}-${part}.png`, fullPage: true, clip });
  }
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations.length === 0, `${name}: axe ${violations.map((v) => `${v.id} (${v.nodes.length})`).join(", ")}`);
  const wider = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(wider <= 0, `${name}: nothing sticks out to the side`);
  const small = await page.evaluate(
    (least) =>
      [...document.querySelectorAll("button, input, select")]
        .filter((one) => one.getBoundingClientRect().height < least)
        .map((one) => one.textContent),
    SMALLEST,
  );
  expect(small.length === 0, `${name}: every control is at least ${SMALLEST} pixels high ${small.join(", ")}`);
}

const focus = (page) =>
  page.evaluate(() => {
    const one = document.activeElement;
    const style = getComputedStyle(one);
    return {
      name: (one.getAttribute("aria-label") || one.textContent || one.id).trim().slice(0, 50),
      tag: one.tagName,
      ring: style.outlineStyle !== "none" && Number.parseFloat(style.outlineWidth) >= 2,
    };
  });

try {
  for (let tries = 0; tries < 50; tries += 1) {
    if (
      await fetch(PAGE).then(
        (answer) => answer.ok,
        () => false,
      )
    )
      break;
    await new Promise((done) => setTimeout(done, 100));
  }
  browser = await chromium.launch({ channel: "chrome", headless: true });

  for (const [name, size] of Object.entries(WIDTHS)) {
    const page = await open(size);
    await page.getByRole("combobox").waitFor();
    await look(page, `${name}-1-first-look`);
    await page.getByRole("searchbox").fill("I want to earn money at home with a sewing machine");
    await page.getByRole("button", { name: "Search", exact: true }).click();
    await page
      .getByRole("button", { name: /whole passage/ })
      .first()
      .click();
    const devQuestion = page.locator("optgroup").nth(1).locator("option").nth(1);
    await page.getByRole("combobox").selectOption(await devQuestion.getAttribute("value"));
    await look(page, `${name}-2-after-a-search`);
    await page.context().close();
  }

  // The keyboard alone.
  const page = await open(WIDTHS.desktop);
  await page.getByRole("combobox").waitFor();
  const first = [];
  for (let n = 0; n < 3; n += 1) {
    await page.keyboard.press("Tab");
    first.push(await focus(page));
  }
  expect(
    first.map(({ name, tag }) => (tag === "INPUT" ? tag : name)).join(", ") ===
      "Vaibhav Panchal, See the numbers, INPUT",
    "keyboard: Tab goes to the author, to the numbers, and then to the search box",
  );
  expect(
    first.every(({ ring }) => ring),
    "keyboard: these three show the focus",
  );
  await page.keyboard.type("a free meal for small children");
  await page.keyboard.press("Enter");
  await page.locator("mark").first().waitFor();
  expect(true, "keyboard: Enter searches");
  const controls = await page.locator("a[href], button, input, select").count();
  const reached = new Set(["A 0", "A 1", "INPUT 2"]);
  const without = [];
  for (let n = 3; n < controls; n += 1) {
    await page.keyboard.press("Tab");
    const at = await focus(page);
    reached.add(`${at.tag} ${n}`);
    if (!at.ring || at.tag === "BODY") without.push(`${at.tag} ${at.name}`);
  }
  expect(
    reached.size === controls && without.length === 0,
    `keyboard: Tab reaches all ${controls} controls, each with a ring ${without.join(", ")}`,
  );
  await page.getByRole("button", { name: /^Show \d more/ }).focus();
  await page.keyboard.press("Enter");
  const next = await page.evaluate(() => [...document.querySelectorAll("h3 a")].indexOf(document.activeElement));
  expect(next === 5, "keyboard: after Show 5 more the focus is on the sixth result");
  const before = await page.locator("blockquote").textContent();
  await page.getByRole("button", { name: "Next" }).focus();
  await page.keyboard.press("Enter");
  expect((await page.locator("blockquote").textContent()) !== before, "keyboard: Next shows another question");
  await page.getByRole("link", { name: "See the numbers" }).focus();
  await page.keyboard.press("Enter");
  const top = await page.evaluate(() => document.querySelector("#numbers").getBoundingClientRect().top);
  expect(Math.abs(top) < 5, "keyboard: See the numbers goes to the numbers");
  const column = await page.evaluate(() => {
    const { left, right } = document.querySelector("main").getBoundingClientRect();
    return { width: right - left, left, right: document.documentElement.clientWidth - right };
  });
  expect(
    Math.abs(column.width - 880) < 1 && Math.abs(column.left - column.right) < 1,
    `one centred column: ${column.width} pixels`,
  );
  await page.context().close();

  // The index is held back. The page must be there without it, and answer as soon as it comes.
  let letGo;
  const slow = await open(WIDTHS.phone, new Promise((done) => (letGo = done)));
  await slow.getByRole("table").waitFor();
  expect(
    await slow.getByRole("heading", { level: 1 }).isVisible(),
    "slow index: headline and results are there without it",
  );
  await slow.getByRole("searchbox").fill("boat net");
  await slow.keyboard.press("Enter");
  await slow.getByText("The index is still loading").waitFor();
  await slow.screenshot({ path: `${PICTURES}phone-3-index-still-loading.png` });
  letGo();
  await slow.locator("mark").first().waitFor();
  expect(true, "slow index: the results appear when it comes, without a second click");
} catch (error) {
  expect(false, `stopped: ${error.message.split("\n")[0]}`);
} finally {
  await browser?.close();
  server.kill();
}
console.log(problems.length ? `${problems.length} problems` : `no problem. Pictures: ${PICTURES}`);
process.exit(problems.length ? 1 : 0);
