/* Every fixed word the workbench shows, in one place, so copy.test.ts checks them all against the list of words
   an owner never reads (backend/src/book_to_tree/customer/never_shown.json, D29). Screens take their words from
   here; the server's own sentences (questions, labels, refusals) are checked on the server. */

// ── the frame ──
export const WORDMARK = "book2tree";
export const TAB_TREE = "My tree";
export const TAB_BOOK = "The book";
export const TAB_DOWNLOAD = "Download";
export const FIND_PLACEHOLDER = "Find a person\u2026";
export const TEAM_STRIP = "Team view. What you change here shows to the owner as \u201cOur team fixed \u2026\u201d.";
export const UPDATING = "Updating your tree\u2026";
export const NOT_UPDATED = "We could not update your tree. Your last changes are listed in";
export const MY_CHANGES = "My changes";
export const NARROW = "Please open this on a computer. It needs a wider window.";
export const SOMETHING_WRONG = "Something went wrong. Please try again.";
export const LOADING = "Loading\u2026";

// ── opening a book ──
export const OPEN_FROM_LINK = "Open your book from the link we sent you.";
export const OPENING = "Opening your book\u2026";
export const NOT_REACHED = "We could not reach your book just now. Please try again in a moment.";

// ── people lists ──
export const peopleCalled = (n: number, name: string) => `${n} people called ${name}`;
export const pageOf = (label: string) => `page ${label}`;
export const noMatch = (q: string) => `No one in your book matches \u201c${q}\u201d.`;

// ── Undo ──
export const UNDO = "\u21b6 Undo";
export const undoThis = (label: string) => `Undo: ${label}`;
export const NOTHING_TO_UNDO = "Nothing to undo yet";
export const SEE_ALL_CHANGES = "See all my changes";
export const ALSO_UNDOES = "Undoing this also undoes:";
export const undoAll = (n: number) => `Undo all ${n}`;
export const KEEP_THEM = "Keep them";

/** "he", "his", "him", "he is" and the capital for a recorded sex, "they" when it is not known: the frontend twin
 *  of `words.pronouns`. ``stays`` is the verb that agrees with ``he`` ("he stays", "they stay"). */
export function pronouns(sex: string) {
  const s = (sex || "").trim().toUpperCase();
  if (s === "M") return { he: "he", his: "his", him: "him", heIs: "he is", He: "He", stays: "stays" };
  if (s === "F") return { he: "she", his: "her", him: "her", heIs: "she is", He: "She", stays: "stays" };
  return { he: "they", his: "their", him: "them", heIs: "they are", He: "They", stays: "stay" };
}
