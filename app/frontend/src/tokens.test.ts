import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

/* The workbench wears the public site's look: its 14 colour tokens are the site's own, value for value. A token
   changed on one side and not the other fails here. */
const HERE = dirname(fileURLToPath(import.meta.url));
const SITE = readFileSync(resolve(HERE, "../../../assets/site.css"), "utf8");
const WORKBENCH = readFileSync(resolve(HERE, "styles/workbench.css"), "utf8");

const TOKENS = ["cream", "cream-2", "card", "sage-wash", "sage-pale", "sage", "sage-ink", "terra", "terra-dark",
  "terra-wash", "highlight", "ink", "soft", "rule"];

function rootValue(css: string, token: string): string | undefined {
  const root = css.match(/:root\s*\{([^}]*)\}/)?.[1] ?? "";
  return root.match(new RegExp(`--${token}:\\s*([^;]+);`))?.[1].trim();
}

describe("the site's tokens", () => {
  it.each(TOKENS)("--%s has the site's value", (token) => {
    const site = rootValue(SITE, token);
    expect(site, `--${token} is not in assets/site.css`).toBeDefined();
    expect(rootValue(WORKBENCH, token)).toBe(site);
  });

  it("names the site's fonts, from assets/fonts/", () => {
    const urls = [...WORKBENCH.matchAll(/url\("([^"]+\.woff2)"\)/g)].map((m) => m[1]);
    expect(urls).toHaveLength(4);
    for (const url of urls) expect(url).toMatch(/^\.\.\/\.\.\/\.\.\/\.\.\/assets\/fonts\/[a-z-]+\.woff2$/);
  });
});
