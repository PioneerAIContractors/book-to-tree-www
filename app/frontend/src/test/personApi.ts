import { vi } from "vitest";
import { api } from "../api";
import type { Person } from "../types";
import { BUILT, CHANGE, WORKBENCH } from "./fixtures";
import { ELIZA, OSCAR, JASPER } from "./people";

/** The api a person's screen reads, answering for the people in test/people.ts (and `extra`). */
export function personApi(extra: Record<string, Person> = {}) {
  const people: Record<string, Person> = { G1: OSCAR, EK: ELIZA, JASPER, ...extra };
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
  vi.spyOn(api, "search").mockResolvedValue({ total: 0, people: [], build: BUILT });
  const person = vi.spyOn(api, "person").mockImplementation((_u, pid) => Promise.resolve(people[pid]));
  const change = vi.spyOn(api, "change").mockImplementation((_u, kind) =>
    Promise.resolve({ change: { ...CHANGE, seq: 9, kind }, build: BUILT }));
  return { person, change };
}
