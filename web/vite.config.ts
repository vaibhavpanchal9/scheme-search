import { defineConfig } from "vitest/config";

// So far only the tests. How the page is built comes with the page (SPEC.md, stage 7).
export default defineConfig({
  test: { include: ["src/**/*.test.ts"] },
});
