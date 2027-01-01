import { expect, test } from "vitest";
import { day, range, three } from "./numbers.ts";

// The same examples as in tests/test_evaluate.py: a value is cut off, and a range only gets wider.
test("numbers are never made better than they are", () => {
  expect(`${three(0.6669)} (${range(0.4009, 0.8001)})`).toBe("0.666 (0.400 to 0.801)");
  expect(`${three(-0.0456)} (${range(-0.1231, 0)})`).toBe("\u22120.045 (\u22120.124 to 0.000)");
  expect(three(-0.0004)).toBe("0.000");
  expect(`${three(1)} (${range(1, 1)})`).toBe("1.000 (1.000 to 1.000)");
  // 0.29 * 1000 is 290.00000000000006 or 289.99999999999994 for a computer, depending on the way.
  for (let n = 0; n <= 1000; n += 1) {
    const exact = (n / 1000).toFixed(3);
    expect([three(n / 1000), three(n / 1000, "down"), three(n / 1000, "up")]).toEqual([exact, exact, exact]);
  }
});

test("a date does not depend on the time zone of the visitor", () => {
  expect(day("2027-01-01")).toBe("1 January 2027");
});
