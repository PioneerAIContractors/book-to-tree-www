import type { BuildState, Change, PersonRow, TeamMessage, Workbench } from "../types";

export const UID = "a".repeat(32);
export const TITLE = "The Fenwick Family History";

export const BUILT: BuildState = { building: false, builtThrough: 2, latest: 2, error: "" };

export const CHANGE: Change = {
  seq: 2, author: "owner", kind: "leave_out", label: "You left out Ada Kemp.", page: "047",
  at: "2026-12-23T10:00:00+00:00", undoneAt: null, failed: false, canUndo: true,
};

export const WORKBENCH: Workbench = { undo: CHANGE, build: BUILT };

export const ROWS: PersonRow[] = [
  { id: "G1", name: "Oscar Fenwick", line: "1801 – 1870 · child of Abraham Fenwick", page: "47", group: "oscar fenwick" },
  { id: "G2", name: "Oscar Fenwick", line: "born 1840 · child of Oscar Fenwick", page: "50", group: "oscar fenwick" },
  { id: "GL", name: "Oscar Thornbury", line: "born 1850 · married to Eliza Kemp", page: "244", group: "oscar thornbury" },
];

/** Two messages to our team: one waiting, about Oscar Fenwick on page 47; one answered, about nothing. */
export const WAITING_MESSAGE: TeamMessage = {
  id: "m1", text: "Oscar's mother was Ada Moss, not Ada Kemp.", person: { id: "G1", name: "Oscar Fenwick" },
  page: { scan: "047", label: "47" }, at: "2026-12-24T09:00:00Z", answeredAt: null, note: "",
};
export const ANSWERED_MESSAGE: TeamMessage = {
  id: "m2", text: "Please add my aunt Nell.", person: null, page: null, at: "2026-12-20T09:00:00Z",
  answeredAt: "2026-12-21T09:00:00Z", note: "Added Nell Pell as Ada's daughter.",
};
