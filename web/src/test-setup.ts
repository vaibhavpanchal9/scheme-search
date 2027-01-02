// Runs before every test file: readable checks such as "toBeVisible", a clean page after each test, and
// one rule. A test never asks the internet.
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

beforeEach(() => {
  // The tests have no screen. The page thinks it is a wide one, and a test can say that it is not.
  vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener: () => {}, removeEventListener: () => {} }));
  vi.stubGlobal("fetch", (address: unknown) => {
    throw new Error(`a test asked the internet for ${String(address)}`);
  });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
