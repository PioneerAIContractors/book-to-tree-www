import { vi } from "vitest";
import { api } from "../api";
import type { Entries, Person, PersonRow, Place } from "../types";
import { BUILT, CHANGE, WORKBENCH } from "./fixtures";
import { JASPER, place } from "./people";

/** Screen 8's people: Jasper, put together from seven places (page 244 is Jasper Reed Hollis's own entry),
 *  Clara from five, Michael from four (on the second page of the list), and Emma from one. */
export const JASPER_LABELS = ["141", "244", "312", "568", "612", "844", "964"];
export const J244 = place("J244", "244", {
  caption: "a child of Jasper Otis Hollis and Nora Belle Quist",
  ownEntry: { id: "HOLLIS", name: "Jasper Reed Hollis", sex: "M" },
});
export const JASPER_PLACES: Place[] = JASPER_LABELS.map((l) => (l === "244" ? J244 : place(`W${l}`, l)));

const placesOf = (person: string, personName: string, labels: string[]) =>
  labels.map((l) => place(`${person}${l}`, l, { person, personName, personPlaces: labels.length }));
export const CATH_PLACES = placesOf("CATH", "Clara Thornbury", ["101", "202", "303", "404", "505"]);
export const MICHAEL_PLACES = placesOf("MICHAEL", "Michael Thornbury", ["111", "222", "333", "444"]);
export const EMMA_PLACES = placesOf("EMMA", "Emma Candler", ["77"]);

export const ENTRIES: Record<string, Entries> = {
  JASPER: { person: { id: "JASPER", name: "Jasper", first: "Jasper", sex: "M" }, places: JASPER_PLACES, build: BUILT },
  CATH: { person: { id: "CATH", name: "Clara Thornbury", first: "Clara", sex: "F" }, places: CATH_PLACES,
    build: BUILT },
  MICHAEL: { person: { id: "MICHAEL", name: "Michael Thornbury", first: "Michael", sex: "M" },
    places: MICHAEL_PLACES, build: BUILT },
  EMMA: { person: { id: "EMMA", name: "Emma Candler", first: "Emma", sex: "F" }, places: EMMA_PLACES, build: BUILT },
};

export const HOLLIS_LINE = "9. Jasper Reed Hollis, b Lima, O., May 24, 1920, d June 17, 1920.";
export const HOLLIS: Person = {
  ...JASPER, id: "HOLLIS", name: "Jasper Reed Hollis", entries: 1,
  quote: { scan: "244", label: "244", marks: ["Jasper"], caption: null, text: HOLLIS_LINE },
};

export const MOVE_ROWS: PersonRow[] = [
  { id: "JASPER", name: "Jasper", line: "born 1850", page: "141", group: "jasper" },
  { id: "WA", name: "Jasper Otis Hollis", line: "born 1900 \u00b7 husband of Nora Belle Quist", page: "235",
    group: "jasper otis hollis" },
  { id: "HOLLIS", name: "Jasper Reed Hollis",
    line: "1920 to 1920 \u00b7 son of Jasper Otis Hollis and Nora Belle Quist", page: "244",
    group: "jasper reed hollis" },
];

export const X820 = place("X820", "820", {
  person: "WL", personName: "Jasper Thornbury", personPlaces: 2,
  quote: { scan: "820", label: "820", text: "C: Jasper, Frank, Nellie.", marks: ["Jasper"], caption: null },
});

/** The api screen 8 reads. */
export function togetherApi() {
  vi.spyOn(api, "workbench").mockResolvedValue(WORKBENCH);
  const search = vi.spyOn(api, "search").mockResolvedValue({ total: 3, people: MOVE_ROWS, build: BUILT });
  const together = vi.spyOn(api, "together").mockImplementation((_u, opts = {}) => Promise.resolve(opts.after
    ? { people: [{ id: "MICHAEL", name: "Michael Thornbury", places: MICHAEL_PLACES }], next: null, build: BUILT }
    : { people: [{ id: "JASPER", name: "Jasper", places: JASPER_PLACES },
      { id: "CATH", name: "Clara Thornbury", places: CATH_PLACES }], next: "2", build: BUILT }));
  const entries = vi.spyOn(api, "entries").mockImplementation((_u, pid) => Promise.resolve(ENTRIES[pid]));
  const places = vi.spyOn(api, "places").mockResolvedValue({ total: 2, places: [JASPER_PLACES[0], X820], build: BUILT });
  const person = vi.spyOn(api, "person").mockResolvedValue(HOLLIS);
  const change = vi.spyOn(api, "change").mockImplementation((_u, kind) =>
    Promise.resolve({ change: { ...CHANGE, seq: 9, kind }, build: BUILT }));
  return { search, together, entries, places, person, change };
}

/** A matcher for the line a Quote shows: its words are split around the marked names, so no one node holds it. */
export const quoteText = (text: string) => (_: string, el: Element | null) =>
  el?.tagName === "BLOCKQUOTE" && el.textContent === text;
