import { describe, expect, it } from "vitest";
import * as copy from "./copy";
import { NEVER_SHOWN, ownerWordProblems } from "./test/ownerWords";

// Strings, so a template that takes a number or a sex is called the way the screens call it.
const SAMPLES = ["2", "Oscar Fenwick", "47"];

function texts(value: unknown): string[] {
  if (typeof value === "string") return [value];
  if (typeof value === "function") return texts((value as (...a: unknown[]) => unknown)(...SAMPLES));
  if (value && typeof value === "object") return Object.values(value).flatMap(texts);
  return [];
}

describe("copy", () => {
  it("reads the list of words an owner never sees (a moved file must fail, not pass)", () => {
    expect(NEVER_SHOWN.length).toBeGreaterThanOrEqual(30);
    expect(NEVER_SHOWN).toContain("merge");
  });

  it("finds a listed word as a whole word only", () => {
    expect(ownerWordProblems("We merged them")).toEqual(["merged"]);
    expect(ownerWordProblems("Things to check")).toEqual(["things to check"]);
    expect(ownerWordProblems("They emerge from the record-keeper")).toEqual(["record"]);
    expect(ownerWordProblems("Oscar Fenwick, page 47")).toEqual([]);
  });

  it("every word in copy.ts is an owner's word", () => {
    const all = [
      ...Object.entries(copy).flatMap(([name, v]) => texts(v).map((t) => [name, t] as const)),
      ...["M", "F"].flatMap((sex) => texts(copy.pronouns(sex)).map((t) => ["pronouns", t] as const)),
    ];
    expect(all.length).toBeGreaterThan(20);
    const bad = all.filter(([, t]) => ownerWordProblems(t).length).map(([n, t]) => `${n}: ${t}`);
    expect(bad).toEqual([]);
  });

  it("pronouns follow the recorded sex, and 'they' when it is not known", () => {
    expect(copy.pronouns("M")).toEqual({ he: "he", his: "his", him: "him", heIs: "he is", He: "He", stays: "stays" });
    expect(copy.pronouns("f")).toEqual({ he: "she", his: "her", him: "her", heIs: "she is", He: "She", stays: "stays" });
    expect(copy.pronouns("")).toEqual({ he: "they", his: "their", him: "them", heIs: "they are", He: "They",
      stays: "stay" });
  });
});
