import type { Item, Person, Place } from "../types";
import { BUILT } from "./fixtures";

export const ITEM_SAME: Item = {
  key: "printed_twice:G1:G2", kind: "printed_twice", question: "Is this the same person?",
  why: "Oscar is in his parents' list of children on page 47. A Oscar Fenwick has his own entry on page 50.",
  quotes: [
    { scan: "047", label: "47", text: "Children: Oscar, b. 1801; Mary.", marks: ["Oscar"],
      caption: { name: "Oscar", line: "child of Abraham Fenwick" } },
    { scan: "050", label: "50", text: "OSCAR FENWICK was born 4 July 1801.", marks: ["Oscar"],
      caption: { name: "Oscar Fenwick", line: "married to Eliza Kemp" } },
  ],
  answers: [{ key: "same", label: "Yes, same person" }, { key: "not_same", label: "No, two people" },
    { key: "skip", label: "Not sure, skip" }],
  effect: "If you say yes, they become one person, with everything both pages say. You can undo it.",
  banner: "Oscar may be listed twice in the book.",
  people: [{ id: "G1", name: "Oscar", first: "Oscar" }, { id: "G2", name: "Oscar Fenwick", first: "Oscar" }],
  state: "open",
};

export const ITEM_MENTIONED: Item = {
  key: "only_mentioned:P1:P2:P3", kind: "only_mentioned", question: "Family, or only mentioned?",
  why: "Page 270 mentions three governors in Oscar's entry. We don't think they are part of your family.",
  quotes: [{ scan: "270", label: "270", text: "He voted for Crane, Abbott and Barlow.",
    marks: ["Crane", "Abbott", "Barlow"], caption: null }],
  answers: [{ key: "leave", label: "Only mentioned, leave them out" }, { key: "keep", label: "Family, keep them" },
    { key: "skip", label: "Not sure, skip" }],
  effect: "",
  banner: "Page 270 may only mention three governors.",
  people: [{ id: "P1", name: "Jonas Crane", first: "Jonas" }, { id: "P2", name: "Ezra Abbott", first: "Ezra" },
    { id: "P3", name: "Levi Barlow", first: "Levi" }],
  state: "open",
};

export const OSCAR: Person = {
  id: "G1", name: "Oscar Fenwick", first: "Oscar", sex: "M", life: "1801 \u2013 1870",
  facts: [
    { kind: "born", date: "4 July 1801", place: "Dayton, Ohio", spouse: "", page: { scan: "047", label: "47" } },
    { kind: "married", date: "1825", place: "", spouse: "Eliza Kemp", page: { scan: "050", label: "50" } },
    { kind: "died", date: "1870", place: "Ohio", spouse: "", page: null },
  ],
  parents: [],
  spouses: [{ id: "EK", name: "Eliza Kemp", sex: "F", printed: true, workedOut: false }],
  children: [{ id: "C1", name: "Mary Fenwick", sex: "F", printed: true, workedOut: false }],
  entries: 1, leftOut: null,
  quote: { scan: "050", label: "50", text: "OSCAR FENWICK was born 4 July 1801 in Lancaster.", marks: ["Oscar"],
    caption: null },
  questions: { about: "Oscar Fenwick", items: [ITEM_SAME, ITEM_MENTIONED] },
  build: BUILT,
};

export const ELIZA: Person = {
  ...OSCAR, id: "EK", name: "Eliza Kemp", first: "Eliza", sex: "F", life: "1805 \u2013 1880",
  facts: [{ kind: "born", date: "", place: "", spouse: "", page: null }],
  parents: [{ id: "JK", name: "John Kemp", sex: "M", printed: true, workedOut: false },
    { id: "HO", name: "Ann Kemp", sex: "F", printed: true, workedOut: true }],
  spouses: [{ id: "G1", name: "Oscar Fenwick", sex: "M", printed: true, workedOut: false }],
  children: [
    { id: "C1", name: "Mary Fenwick", sex: "F", printed: true, workedOut: false },
    { id: "C9", name: "Fenwick", sex: "M", printed: false, workedOut: false },
  ],
  quote: { scan: "050", label: "50", text: "He married ELIZA KEMP, daughter of John Kemp.", marks: ["Eliza"], caption: null },
  questions: { about: "Eliza Kemp", items: [] },
};

export const JASPER: Person = {
  ...OSCAR, id: "JASPER", name: "Jasper Hollis", first: "Jasper", sex: "M", life: "1850 \u2013 1920",
  facts: [{ kind: "born", date: "1850", place: "", spouse: "", page: { scan: "244", label: "244" } }],
  parents: [], spouses: [], children: [], entries: 7,
  quote: { scan: "244", label: "244", text: "JASPER HOLLIS, b. 1850.", marks: ["Jasper"], caption: null },
  questions: { about: "Jasper Hollis", items: [] },
};

export function place(entry: string, label: string, over: Partial<Place> = {}): Place {
  return {
    entry, person: "JASPER", personName: "Jasper Hollis", personPlaces: 7, scan: label.padStart(3, "0"), label,
    quote: { scan: label.padStart(3, "0"), label, text: `Jasper, on page ${label}.`, marks: ["Jasper"], caption: null },
    caption: "named on this page", ownEntry: null, ...over,
  };
}
