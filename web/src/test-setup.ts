// Runs before every test file: readable checks such as "toBeVisible", a clean page after each test, and
// one rule. A test never asks the internet.
import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, beforeEach, vi } from "vitest";

beforeEach(() => {
  vi.stubGlobal("fetch", (address: unknown) => {
    throw new Error(`a test asked the internet for ${String(address)}`);
  });
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
