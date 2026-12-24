import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { expect } from "vitest";

/** The words an owner never reads (D29), from the one list the backend checks too. */
export const NEVER_SHOWN: string[] = JSON.parse(
  readFileSync(// app/frontend/src/test/ → app/backend/src/book2tree_app/core/, wherever vitest was started
  path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../backend/src/book2tree_app/core/never_shown.json"), "utf8"),
);

const escape = (w: string) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const PATTERNS = NEVER_SHOWN.map(
  (w) => [w, new RegExp(`(?<![\\p{L}\\p{N}_])${escape(w)}(?![\\p{L}\\p{N}_])`, "u")] as const,
);

/** Each listed word or phrase ``text`` holds as whole words, case folded, in the list's order (`words.problems`). */
export function ownerWordProblems(text: string): string[] {
  const folded = text.toLowerCase();
  return PATTERNS.filter(([, p]) => p.test(folded)).map(([w]) => w);
}

export function expectOwnerWords(container: HTMLElement): void {
  expect(ownerWordProblems(container.textContent ?? ""), "words an owner never reads").toEqual([]);
}
