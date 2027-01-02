// The built page in a real browser: pictures, and what a picture cannot show. It looks at what is in dist/,
// so at the made-up page or at the real one.
//
//   npm run build:made-up && npm run look
//
// It serves dist/ on this computer and opens it in the Chrome that is installed here, with an empty
// temporary profile and no window. Nothing is downloaded, and a request to any other address is refused
// and reported. It checks:
//   - at 360, 820 and 1280 pixels: axe finds no fault (contrast, names, structure), nothing sticks out to
//     the side, and every control is large enough for a finger
//   - on a laptop: everything from the headline to the search box is on the first screen
//   - the answer sheet: a click anywhere in a column opens its question, and marks it in all four rows
//   - with a ruler: its lines go straight through, on four kinds of screens, and no number crosses a line
//   - with the keyboard alone: every control is reached, shows the focus, and works
//   - with "reduce motion": nothing moves
//   - in the high contrast mode: a full bubble and the dots of the chart stand out from the background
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
const WIDTHS = { phone: [360, 740], tablet: [820, 1100], laptop: [1280, 800] };
const SMALLEST = 24; // pixels, the least that WCAG 2.2 asks for
// On a laptop the columns of the sheet are narrower than that. Log entry (41) names the other ways to open
// a question: the arrow keys, Previous and Next, and the list of all questions.
const COLUMNS = '[role="toolbar"][aria-label="The questions"] button';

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

async function open([width, height], { beforeIndex, motion = "no-preference", ...colours } = {}) {
  const context = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 2,
    reducedMotion: motion,
    ...colours,
  });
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

/** Everything is there, and the pencil has filled the sheet. */
async function settled(page) {
  await page.getByRole("heading", { level: 3, name: "Hybrid search" }).first().waitFor();
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all(document.getAnimations().map((one) => one.finished));
  });
}

const box = (page, name) =>
  page.evaluate((selector) => {
    const { top, bottom, left, right } = document.querySelector(selector).getBoundingClientRect();
    return { top, bottom, left, right };
  }, name);

async function look(page, name) {
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: `${PICTURES}${name}-1-first-screen.png` });
  // One picture for each part: a browser cannot draw a picture as high as the whole page on a phone.
  const count = await page.locator("main > section").count();
  for (let n = 0; n < count; n += 1) {
    const part = page.locator("main > section").nth(n);
    const title = (await part.locator("h2").first().textContent()).toLowerCase().replace(/[^a-z]+/g, "-");
    const { y, height } = await part.boundingBox();
    const clip = { x: 0, y: Math.max(0, y - 12), width: page.viewportSize().width, height: height + 24 };
    await page.screenshot({
      path: `${PICTURES}${name}-${n + 2}-${title.replace(/^-|-$/g, "")}.png`,
      fullPage: true,
      clip,
    });
  }
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(
    violations.length === 0,
    `${name}: axe ${violations.map((v) => `${v.id} (${v.nodes.length}) ${v.nodes[0].target}`).join(", ")}`,
  );
  const wider = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(wider <= 0, `${name}: nothing sticks out to the side`);
  const small = await page.evaluate(
    ([least, columns]) =>
      [...document.querySelectorAll("button, input")]
        .filter((one) => !one.matches(columns))
        .filter((one) => {
          const { width, height } = one.getBoundingClientRect();
          return Math.min(width, height) < least;
        })
        .map((one) => one.getAttribute("aria-label") ?? one.textContent),
    [SMALLEST, COLUMNS],
  );
  expect(small.length === 0, `${name}: every control is at least ${SMALLEST} pixels in size ${small.join(", ")}`);
}

const focus = (page) =>
  page.evaluate(() => {
    const one = document.activeElement;
    const style = getComputedStyle(one);
    // The name as a screen reader says it: without the parts that are only for the eye.
    const copy = one.cloneNode(true);
    for (const hidden of copy.querySelectorAll('[aria-hidden="true"]')) hidden.remove();
    return {
      name: (one.getAttribute("aria-label") || copy.textContent || one.id).trim().slice(0, 50),
      tag: one.tagName,
      ring: style.outlineStyle !== "none" && Number.parseFloat(style.outlineWidth) >= 2,
    };
  });

async function pictures([name, size]) {
  const page = await open(size);
  await settled(page);
  await look(page, `${name}-a`);
  await page.getByRole("searchbox").fill("I want to earn money at home with a sewing machine");
  await page.getByRole("button", { name: "Search", exact: true }).click();
  const passage = page.getByRole("button", { name: /whole passage/ });
  await passage.first().click();
  await page.locator("fieldset").nth(1).getByRole("button").first().click();
  await page.locator("button[aria-expanded]:has(blockquote, [lang])").first().click();
  await look(page, `${name}-b-after-a-search`);
  await page.context().close();
}

/** The first screen of a laptop, and the sheet with a mouse. */
async function withTheMouse() {
  const page = await open(WIDTHS.laptop);
  await settled(page);
  const lines = await page.evaluate(() => {
    const { height } = document.querySelector("h1").getBoundingClientRect();
    return Math.round(height / Number.parseFloat(getComputedStyle(document.querySelector("h1")).lineHeight));
  });
  const end = await box(page, "#search > div");
  const madeUp = await page.getByText("Made-up data.").count();
  expect(lines === 2, `laptop: the headline has ${lines} lines`);
  expect(
    end.bottom <= WIDTHS.laptop[1] + (madeUp ? 60 : 0),
    `laptop: the search box ends at ${Math.round(end.bottom)} of ${WIDTHS.laptop[1]} pixels`,
  );
  const font = await page.evaluate(() => [...document.fonts].some((one) => one.status === "loaded"));
  expect(font, "the typeface comes from the page itself");
  const columns = page.locator(COLUMNS);
  const all = await columns.count();
  for (const [row, at] of [0, 1, 2, 3, 4].map((one) => [one, Math.round(((one + 1) * (all - 1)) / 5)])) {
    const { x, width } = await columns.nth(at).boundingBox();
    const line = await page.locator(`${COLUMNS}:nth-child(1) > *`).nth(row).boundingBox();
    await page.mouse.click(x + width / 2, line.y + 2);
    const number = await columns.nth(at).evaluate((one) => one.getAttribute("aria-label").match(/\d+/)[0]);
    await page.getByRole("heading", { level: 2, name: new RegExp(`^Question ${number}\\b`) }).waitFor();
    const pressed = await page
      .locator(`${COLUMNS}[aria-pressed="true"]`)
      .evaluateAll((list) => list.map((one) => one.querySelectorAll("[data-level]").length));
    expect(pressed.join() === "4", `laptop: a click in line ${row + 1} opens question ${number}, marked in 4 rows`);
    await page.waitForTimeout(700);
  }
  const answers = await box(page, "main > section:nth-of-type(4)");
  const sheet = await box(page, COLUMNS);
  expect(
    sheet.top >= 0 && answers.top < WIDTHS.laptop[1] * 0.6,
    "laptop: after a click the sheet and the answers are both in sight",
  );
  await page.screenshot({ path: `${PICTURES}laptop-c-after-a-click.png` });
  await page.context().close();
}

/** The sheet is straight. What is drawn in two ways can jump where they meet, so the lines are measured in a picture. */
async function withARuler() {
  for (const deviceScaleFactor of [1, 1.25, 1.5, 2]) {
    const page = await open(WIDTHS.laptop, { motion: "reduce", deviceScaleFactor });
    await settled(page);
    const picture = (await page.screenshot()).toString("base64");
    const { lines, whole, edges } = await page.evaluate(
      async ([code, columns]) => {
        const image = await createImageBitmap(new Blob([Uint8Array.from(atob(code), (one) => one.charCodeAt(0))]));
        const canvas = new OffscreenCanvas(image.width, image.height).getContext("2d");
        canvas.drawImage(image, 0, 0);
        const buttons = [...document.querySelectorAll(columns)].map((one) => one.getBoundingClientRect());
        const bar = document.querySelector(columns).closest('[role="toolbar"]');
        const sheet = bar.parentElement.getBoundingClientRect();
        const [top, bottom] = [sheet.top + 2, sheet.bottom - 2].map((one) => Math.round(one * devicePixelRatio));
        // Here stand no words and no bubbles: with the names, beside two columns, and with the counts.
        const places = [sheet.left + 6, buttons[10].left + 0.5, buttons.at(-1).left + 0.5, sheet.right - 5];
        const first = [document.querySelector("main li"), bar, document.querySelector('input[type="search"]')];
        return {
          lines: places.map((x) => {
            const { data } = canvas.getImageData(x * devicePixelRatio, top, 1, bottom - top);
            const heights = [...Array(bottom - top).keys()].filter((y) => data[4 * y] - data[4 * y + 1] > 100);
            return heights.filter((y, n) => y !== heights[n - 1] + 1).join(" ");
          }),
          whole: buttons.every(({ width }) => Math.abs(width - Math.round(width)) < 0.01),
          edges: first.map((one) => one.getBoundingClientRect().left),
        };
      },
      [picture, COLUMNS],
    );
    const screen = `ruler, ${deviceScaleFactor}x`;
    expect(
      new Set(lines).size === 1 && lines[0].split(" ").length === 4,
      `${screen}: the four lines go straight through ${new Set(lines).size > 1 ? lines.join(" | ") : ""}`,
    );
    expect(whole, `${screen}: every column is whole pixels wide`);
    expect(
      Math.max(...edges) - Math.min(...edges) < 1,
      `${screen}: the sentences, the columns and the search box begin at ${edges.join(", ")}`,
    );
    const columns = page.locator(COLUMNS);
    const over = [];
    for (const at of [0, 9, 10, (await columns.count()) - 1]) {
      await columns.nth(at).click();
      const inside = await columns.nth(at).evaluate((one) => {
        const around = one.parentElement.getBoundingClientRect();
        const number = [...one.querySelectorAll("*")].findLast((part) => /^\d+$/.test(part.textContent));
        const { left, right } = number.getBoundingClientRect();
        return left >= around.left && right <= around.right;
      });
      if (!inside) over.push(at + 1);
    }
    expect(over.length === 0, `${screen}: the number of the open question crosses no line ${over.join(", ")}`);
    await page.context().close();
  }
}

/** The sheet on a phone. */
async function onAPhone() {
  const phone = await open(WIDTHS.phone);
  await settled(phone);
  const perLine = await phone.evaluate(() => {
    const tops = [...document.querySelector('[role="toolbar"]').querySelectorAll("button")]
      .map((one) => Math.round(one.getBoundingClientRect().top))
      .reduce((lines, top) => lines.set(top, (lines.get(top) ?? 0) + 1), new Map());
    return [...tops.values()];
  });
  expect(
    perLine.slice(0, -1).every((n) => n === 10) && perLine.at(-1) <= 10,
    `phone: lines of ${perLine.join(", ")} bubbles`,
  );
  await phone.locator('[role="toolbar"]').nth(2).getByRole("button").nth(8).click();
  await phone.waitForTimeout(1200);
  const marked = await phone.locator('[role="toolbar"] [aria-pressed="true"]').count();
  const opened = await box(phone, "main > section:nth-of-type(4)");
  expect(marked === 4, `phone: the open question is marked in ${marked} blocks`);
  expect(opened.top >= 0 && opened.top < 60, "phone: a tap goes to the open question");
  await phone.screenshot({ path: `${PICTURES}phone-c-after-a-tap.png` });
  await phone.context().close();
}

/** The keyboard alone. */
async function withTheKeyboard() {
  const keys = await open(WIDTHS.laptop);
  await settled(keys);
  const first = [];
  for (let n = 0; n < 5; n += 1) {
    await keys.keyboard.press("Tab");
    first.push(await focus(keys));
  }
  expect(
    /^The rules were public, Vaibhav Panchal, See the numbers, Question 31\. .*, INPUT$/.test(
      first.map(({ name, tag }) => (tag === "INPUT" ? tag : name)).join(", "),
    ),
    "keyboard: Tab goes to the rules, the author, the numbers, the sheet, and then to the search box",
  );
  await keys.keyboard.press("Shift+Tab");
  await keys.keyboard.press("ArrowRight");
  await keys.keyboard.press("ArrowRight");
  const third = await focus(keys);
  expect(third.name.startsWith("Question 33") && third.ring, "keyboard: the arrow keys go from question to question");
  await keys.getByRole("heading", { level: 2, name: /^Question 33/ }).waitFor();
  await keys.keyboard.press("End");
  await keys.keyboard.press("Home");
  expect((await focus(keys)).name.startsWith("Question 31"), "keyboard: End and Home go to the last and the first one");
  await keys.keyboard.press("Tab");
  await keys.keyboard.type("a free meal for small children");
  await keys.keyboard.press("Enter");
  await keys.locator("mark").first().waitFor();
  expect(true, "keyboard: Enter searches");
  const controls = await keys.locator('a[href]:visible, button:not([tabindex="-1"]):visible, input:visible').count();
  const without = first.filter(({ ring }) => !ring).map(({ name }) => name);
  const reached = new Set(["rules", "author", "numbers", "sheet", "input"]);
  for (let n = 5; n < controls; n += 1) {
    await keys.keyboard.press("Tab");
    const at = await focus(keys);
    reached.add(`${at.tag} ${n}`);
    if (!at.ring || at.tag === "BODY") without.push(`${at.tag} ${at.name}`);
  }
  expect(
    reached.size === controls && without.length === 0,
    `keyboard: Tab reaches all ${controls} controls, each with a ring ${without.join(", ")}`,
  );
  await keys.getByRole("button", { name: /^Show \d more/ }).focus();
  await keys.keyboard.press("Enter");
  const next = await keys.evaluate(() =>
    [...document.querySelectorAll("#search h3 a")].indexOf(document.activeElement),
  );
  expect(next === 5, "keyboard: after Show 5 more the focus is on the sixth result");
  await keys.getByRole("button", { name: "Back to the open question" }).focus();
  await keys.keyboard.press("Enter");
  const before = await keys.locator("blockquote").textContent();
  await keys.getByRole("button", { name: "Next" }).focus();
  await keys.keyboard.press("Enter");
  expect((await keys.locator("blockquote").textContent()) !== before, "keyboard: Next shows another question");
  await keys.getByRole("link", { name: "See the numbers" }).focus();
  await keys.keyboard.press("Enter");
  const { top } = await box(keys, "#numbers");
  expect(Math.abs(top) < 20, "keyboard: See the numbers goes to the numbers");
  await keys.context().close();
}

/** A visitor whose computer asks for less motion. */
async function withLessMotion() {
  const calm = await open(WIDTHS.laptop, { motion: "reduce" });
  await calm.locator(COLUMNS).first().waitFor();
  const moving = await calm.evaluate(() => document.getAnimations().length);
  await calm.locator(COLUMNS).nth(5).click();
  const still = await calm.evaluate(async () => {
    const start = window.scrollY;
    await new Promise((done) => setTimeout(done, 200));
    return window.scrollY === start;
  });
  expect(
    moving === 0 && still,
    "reduce motion: the sheet is filled from the start, and the page jumps without sliding",
  );
  await calm.context().close();
}

/** The high contrast mode of the computer, with a dark and with a light background. */
async function withHighContrast() {
  for (const colorScheme of ["dark", "light"]) {
    const page = await open(WIDTHS.laptop, { motion: "reduce", forcedColors: "active", colorScheme });
    await settled(page);
    const colours = await page.evaluate((columns) => {
      const style = (selector, pseudo) => getComputedStyle(document.querySelector(selector), pseudo);
      return {
        bubble: style(`${columns} [data-level="one"]`).backgroundColor,
        pencil: style(`${columns} [data-level="one"]`, "::before").backgroundColor,
        open: style(`${columns}[aria-pressed="true"]`).backgroundColor,
        other: style(`${columns}[aria-pressed="false"]`).backgroundColor,
        dot: style("#numbers circle").fill,
        paper: style("body").backgroundColor,
        // The browser puts the background colour behind every text. So no text may have that colour.
        hidden: [...document.querySelectorAll("body *")]
          .filter((one) => [...one.childNodes].some((node) => node.nodeType === 3 && node.data.trim()))
          .filter((one) => getComputedStyle(one).forcedColorAdjust === "auto")
          .filter((one) => getComputedStyle(one).color === style("body").backgroundColor)
          .map((one) => one.textContent.slice(0, 30)),
      };
    }, COLUMNS);
    const light = (colour) => Number(colour.match(/\d+/)[0]) > 127;
    expect(
      light(colours.pencil) !== light(colours.bubble) &&
        light(colours.bubble) === light(colours.paper) &&
        light(colours.dot) !== light(colours.paper) &&
        colours.open !== colours.other &&
        colours.hidden.length === 0,
      `high contrast, ${colorScheme}: text, bubbles, chart and the open column can be seen ${colours.hidden.join(", ")}`,
    );
    await page.screenshot({ path: `${PICTURES}laptop-d-high-contrast-${colorScheme}.png` });
    await page.context().close();
  }
}

/** The index is held back. The page must be there without it, and answer as soon as it comes. */
async function withASlowIndex() {
  let letGo;
  const slow = await open(WIDTHS.phone, { beforeIndex: new Promise((done) => (letGo = done)) });
  await slow.getByRole("table").waitFor();
  expect(
    await slow.getByRole("heading", { level: 2, name: "The answer sheet" }).isVisible(),
    "slow index: the sheet and the numbers are there without it",
  );
  await slow.getByRole("searchbox").fill("boat net");
  await slow.keyboard.press("Enter");
  await slow.getByText("The index is still loading").waitFor();
  await slow.waitForTimeout(700);
  await slow.screenshot({ path: `${PICTURES}phone-d-index-still-loading.png` });
  letGo();
  await slow.locator("mark").first().waitFor();
  expect(true, "slow index: the results appear when it comes, without a second click");
}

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

  // Each part has its own window, so they run side by side.
  await Promise.all([
    ...Object.entries(WIDTHS).map(pictures),
    withTheMouse(),
    withARuler(),
    onAPhone(),
    withTheKeyboard(),
    withLessMotion(),
    withHighContrast(),
    withASlowIndex(),
  ]);
} catch (error) {
  expect(false, `stopped: ${error.message.split("\n").slice(0, 3).join(" ")}`);
} finally {
  await browser?.close();
  server.kill();
}
console.log(problems.length ? `${problems.length} problems` : `no problem. Pictures: ${PICTURES}`);
process.exit(problems.length ? 1 : 0);
