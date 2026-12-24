import type { BuildState, Change, PersonRow, Workbench } from "../types";

export const UID = "a".repeat(32);
export const TITLE = "The Fenwick Family History";

export const BUILT: BuildState = { building: false, builtThrough: 2, latest: 2, error: "" };

export const CHANGE: Change = {
  seq: 2, author: "owner", kind: "leave_out", label: "You left out Ada Kemp.", page: "047",
  at: "2026-12-23T10:00:00+00:00", undoneAt: null, failed: false, canUndo: true,
};

export const WORKBENCH: Workbench = { undo: CHANGE, build: BUILT };

export const ROWS: PersonRow[] = [
  { id: "G1", name: "Oscar Fenwick", line: "1801 – 1870 · child of Abraham Fenwick", page: "47", group: "oscar feninger" },
  { id: "G2", name: "Oscar Fenwick", line: "born 1840 · child of Oscar Fenwick", page: "50", group: "oscar feninger" },
  { id: "GL", name: "Oscar Thornbury", line: "born 1850 · married to Eliza Kemp", page: "244", group: "oscar thornbury" },
];
