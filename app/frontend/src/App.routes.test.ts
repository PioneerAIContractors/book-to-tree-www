import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const app = readFileSync(resolve(dirname(fileURLToPath(import.meta.url)), "App.tsx"), "utf8");

describe("the customer app's routes", () => {
  it("lazy screens are declared at module scope", () => {
    // Every navigation runs inside React.startTransition (react-router v7), and a lazy() made inside a
    // component suspends a transition that never resolves: the screen never appears.
    const sites = app.split("\n").filter((l) => /=\s*lazy\(/.test(l));
    expect(sites.length, "found no lazy() sites: this lock has gone vacuous").toBeGreaterThanOrEqual(1);
    for (const line of sites) expect(line.trimEnd()).toMatch(/^const \w+ = lazy\(/);
  });
});
