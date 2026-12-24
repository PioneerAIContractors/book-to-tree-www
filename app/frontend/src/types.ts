/* Every JSON shape the customer API sends (api/customer: routers/session.py, views.py, routers/books.py,
   workbench_views.py, routers/workbench.py, routers/changes.py), field for field. */

export interface OpenedBook {
  uid: string;
  title: string;
  team: boolean;
}

export interface CustomerBook {
  uid: string;
  title: string;
  pages: number;
  createdAt: string;
  people: number | null;
}

export interface BuildState {
  building: boolean;
  builtThrough: number;
  latest: number;
  error: string;
}

export interface Change {
  seq: number;
  author: "owner" | "team";
  kind: string;
  label: string;
  page: string;
  at: string;
  undoneAt: string | null;
  failed: boolean;
  canUndo: boolean;
}

export interface Workbench {
  undo: Change | null;
  build: BuildState;
  /** For our team only: the owner's messages still waiting for an answer. */
  messages?: number;
}

export interface PersonRow {
  id: string;
  name: string;
  line: string;
  page: string;
  group: string;
}

export interface PageRef {
  scan: string;
  label: string;
}

export interface Quote {
  scan: string;
  label: string;
  text: string;
  marks: string[];
  /** One entry's own place in ``text``, in characters (code points): the one place to mark. */
  focus?: [number, number] | null;
  caption: { name: string; line: string } | null;
}

export interface Answer {
  key: string;
  label: string;
}

export interface Item {
  key: string;
  kind: string;
  question: string;
  why: string;
  quotes: Quote[];
  answers: Answer[];
  effect: string;
  banner: string;
  people: { id: string; name: string; first: string }[];
  state: "open" | "answered" | "changed";
}

export interface Fact {
  kind: string;
  date: string;
  place: string;
  spouse: string;
  page: PageRef | null;
  /** The line the fact is printed on, its date and place marked: what Fix shows under the fact's boxes. */
  quote?: Quote | null;
}

export interface Relative {
  id: string;
  name: string;
  sex: string;
  printed: boolean;
  workedOut: boolean;
}

export interface Person {
  id: string;
  name: string;
  first: string;
  sex: string;
  life: string;
  facts: Fact[];
  parents: Relative[];
  spouses: Relative[];
  children: Relative[];
  entries: number;
  leftOut: number | null;
  quote: Quote | null;
  questions: { about: string; items: Item[] };
  build: BuildState;
}

export interface PersonBrief {
  id: string;
  name: string;
  first: string;
  sex: string;
}

export interface Place {
  entry: string;
  person: string;
  personName: string;
  personPlaces: number;
  scan: string;
  label: string;
  quote: Quote;
  caption: string;
  ownEntry: { id: string; name: string; sex: string } | null;
}

export interface Entries {
  person: PersonBrief;
  places: Place[];
  build: BuildState;
}

export interface Together {
  people: { id: string; name: string; places: Place[] }[];
  next: string | null;
  build: BuildState;
}

export interface SearchResult {
  total: number;
  people: PersonRow[];
  build: BuildState;
}

export interface PlacesResult {
  total: number;
  places: Place[];
  build: BuildState;
}

export interface Compare extends Item {
  build: BuildState;
}

export interface PagesIndex {
  pages: PageRef[];
  build: BuildState;
}

export interface PageView {
  scan: string;
  label: string;
  lines: string[] | null;
  rows: PersonRow[];
  prev: PageRef | null;
  next: PageRef | null;
  build: BuildState;
}

export interface ChangesList {
  changes: Change[];
  build: BuildState;
}

export interface ChangeResult {
  change: Change;
  build: BuildState;
}

export interface UndoResult {
  undone: number[];
  build: BuildState;
}

export interface MessageResult {
  id: string;
}

/** A message to our team (Tell us), with the person and page it was sent about and our team's answer. A person
 *  no longer in the tree has `id` ""; a page the book no longer has, `scan` "". */
export interface TeamMessage {
  id: string;
  text: string;
  person: { id: string; name: string } | null;
  page: PageRef | null;
  at: string;
  answeredAt: string | null;
  note: string;
}

export interface MessagesList {
  messages: TeamMessage[];
  build: BuildState;
}

export interface AnswerResult {
  message: TeamMessage;
  build: BuildState;
}
