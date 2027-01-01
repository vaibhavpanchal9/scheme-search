import { expect, test } from "vitest";
import { words } from "./words.ts";

// The same examples stand in tests/test_web_index.py, so both languages are held to one list.
test.each([
  ["The farmer's boat, 2nd Edition!", ["the", "farmer", "s", "boat", "2nd", "edition"]],
  ["Café São Tomé", ["cafe", "sao", "tome"]],
  ["Rs. 6,000 or ₹1,00,000", ["rs", "6000", "or", "100000"]],
  ["17,18 and 2019,2020", ["17", "18", "and", "2019", "2020"]],
  ["नाव boat ६", ["boat"]],
  ["", []],
])("%s", (text, expected) => {
  expect(words(text)).toEqual(expected);
});
