/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath, URL } from "node:url";

/* The workbench (app.book2tree.com). One page, index.html: Vite's own fallback answers every address with it in
   dev, as Caddy does in production (try_files {path} /index.html). The fonts are the public site's own, in
   assets/fonts/ at the repo root, so the dev server may read the repo root. */
const REPO_ROOT = fileURLToPath(new URL("../..", import.meta.url));

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  build: {
    outDir: "dist",
  },
  server: {
    port: 5174,
    strictPort: true,
    host: true,
    fs: { allow: [REPO_ROOT] },
    proxy: {
      "/api": {
        target: process.env.CUSTOMER_BACKEND_ORIGIN || "http://127.0.0.1:8100",
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["src/test/setup.ts"],
    css: false,
    include: ["src/**/*.test.{ts,tsx}"],
  },
});
