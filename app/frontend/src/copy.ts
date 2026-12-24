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

// ── My tree: your family tree is ready ──
export const TREE_READY = "Your family tree is ready";
export const TREE_READY_SUB = "Everyone in your book is in it, put into families and checked by our team.";
export const WHO_LOOKING = "Who are you looking for?";
export const FIND = "Find";
export const SHOW_MORE = "Show more";
export const CARD_BOOK = "Read the book";
export const CARD_BOOK_TEXT = "Turn the pages, and see who we found on each one.";
export const CARD_DOWNLOAD = "Download your tree";
export const CARD_DOWNLOAD_TEXT = "One file for your family tree program.";
export const HOME_FOOT = "See a mistake? Open the person and fix it. You don't need to check everything.";
export const CLOSER_LOOK = "Want a closer look? See how we put people together \u203a";

// ── The book ──
export const PREV_PAGE = "\u2039 Previous page";
export const NEXT_PAGE = "Next page \u203a";
export const PAGE = "Page";
export const noSuchPage = (x: string) => `There is no page ${x} in this book.`;
export const UNREAD_PAGE = "We could not read this page.";
export const SEE_PICTURE = "See the picture of this page";
export const PEOPLE_ON_PAGE = "People on this page";
export const CLICK_A_NAME = "Click a name to open the person.";
export const OPEN_PERSON = "Open \u203a";
export const NO_ONE_ON_PAGE = "We found no one on this page.";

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
