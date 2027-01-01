import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// How the page is built (Vite) and how its tests run (Vitest).
//
//   npm run dev             the page on this computer, with the made-up files of web/made-up/
//   npm run build:made-up   the same as built files, in dist/
//   npm run build           the real page. It needs index.json, test.json and dev.json in web/public/
export default defineConfig(({ mode }) => ({
  // GitHub Pages serves the page from a folder, so every address in the build is relative.
  base: "./",
  publicDir: mode === "made-up" ? "made-up" : "public",
  plugins: [react()],
  build: { target: "es2022", sourcemap: true },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.{ts,tsx}"],
    setupFiles: ["src/test-setup.ts"],
    restoreMocks: true,
  },
}));
