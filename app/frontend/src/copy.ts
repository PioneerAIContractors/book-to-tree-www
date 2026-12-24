/* Every fixed word the workbench shows, in one place, so copy.test.ts checks them all against the list of words
   an owner never reads (backend/src/book_to_tree/customer/never_shown.json, D29). Screens take their words from
   here; the server's own sentences (questions, labels, refusals) are checked on the server. */

// ── the frame ──
export const WORDMARK = "book2tree";
/** The wordmark as the site sets it: "book", the "2" in terracotta, "tree". */
export const WORDMARK_PARTS = ["book", "2", "tree"] as const;
export const TAB_TREE = "My tree";
export const TAB_BOOK = "The book";
export const TAB_DOWNLOAD = "Download";
export const FIND_PLACEHOLDER = "Find a person\u2026";
export const TEAM_STRIP = "Team view. What you change here shows to the owner as \u201cOur team fixed \u2026\u201d.";
export const UPDATING = "Updating your tree\u2026";
export const NOT_UPDATED = "We could not update your tree. Your last changes are listed in";
export const MY_CHANGES = "My changes";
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
/** When the only match is the person the list leaves out. */
export const noOtherMatch = (q: string) => `No one else in your book matches \u201c${q}\u201d.`;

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
export const CLOSER_LOOK_ASK = "Want a closer look?";
export const CLOSER_LOOK = "See how we put people together \u203a";

// ── The book ──
export const PREV_PAGE = "\u2039 Previous page";
export const NEXT_PAGE = "Next page \u203a";
export const PAGE = "Page";
export const noSuchPage = (x: string) => `There is no page ${x} in this book.`;
export const UNREAD_PAGE = "We could not read this page.";
export const SEE_PICTURE = "See the picture of this page";
export const PEOPLE_ON_PAGE = "People on this page";
export const CHOOSE_A_NAME = "Choose a name to open the person.";
export const OPEN_PERSON = "Open \u203a";
export const NO_ONE_ON_PAGE = "We found no one on this page.";

// ── a person ──
export const questionsCount = (n: number) => `${n} quick ${n === 1 ? "question" : "questions"} about this family`;
export const ANSWER_THEM = "Answer them";
export const FACT_LABEL: Record<string, string> = {
  born: "Born", christened: "Christened", married: "Married", died: "Died", buried: "Buried",
};
export const NOT_GIVEN = "not given in the book";
export const PARENTS = "Parents";
export const NOT_KNOWN_YET = "Not known yet";
export const spouseLabel = (sex: string) => ({ F: "Wife", M: "Husband" })[sex.trim().toUpperCase()] ?? "Married to";
export const childLabel = (...sexes: string[]) => {
  const all = new Set(sexes.map((s) => s.trim().toUpperCase()));
  const one = all.size === 1 ? [...all][0] : "";
  if (sexes.length === 1) return ({ F: "Daughter", M: "Son" })[one] ?? "Child";
  return ({ F: "Daughters", M: "Sons" })[one] ?? "Children";
};
export const RELATION_NOUN: Record<string, Record<string, string>> = {
  parent: { M: "father", F: "mother", "": "parent" },
  spouse: { M: "husband", F: "wife", "": "husband or wife" },
  child: { M: "son", F: "daughter", "": "child" },
};
export const noNamePrinted = (noun: string) => `a ${noun}, no name printed`;
export const WORKED_OUT = "worked out, not printed";
export const AND = "and";
export const FIX_BUTTON = "Fix a spelling or date";
export const SAME_BUTTON = "Same person as\u2026";
export const NOT_PART_BUTTON = "Not part of the family";
export const SOMETHING_ELSE = "Something else wrong?";
export const TELL_US_BUTTON = "Tell us";
export const fromPage = (label: string) => `From page ${label} of the book`;
export const SEE_WHOLE_PAGE = "See the whole page \u203a";
export const leftOutLine = (first: string) => `${first} is left out of your tree.`;
export const putBack = (him: string) => `Put ${him} back`;
export const seePlaces = (n: string, first: string) => `See the ${n} places we put ${first} together from \u203a`;

// ── Fix a spelling or date ──
export const fixTitle = (first: string) => `Fix ${first}'s details`;
export const NAME = "Name";
export const WHERE = "Where";
export const whereOf = (label: string) => `${label}, where`;
export const THE_BOOK_SAYS = "The book says:";
export const SAVE = "Save";
export const CANCEL = "Cancel";
export const CLOSE = "Close";

// ── Same person as… ──
export const whoElse = (first: string) => `Who else is ${first}?`;
export const PICK_ONE = "Pick one and we show you both pages side by side, so you can be sure.";
export const SHOW_BOTH = "Show me both";

// ── Not part of the family ──
export const leaveTitle = (name: string) => `Leave ${name} out of your tree?`;
export const onlyMentions = (label: string, him: string, He: string, stays: string) =>
  `${label ? `Page ${label}` : "The book"} only mentions ${him}. ${He} ${stays} in the book, but not in your tree `
  + "or your download. You can undo it.";
export const leaveOut = (him: string) => `Leave ${him} out`;
export const keepThem = (him: string) => `Keep ${him}`;

// ── Tell us ──
export const TELL_US_TITLE = "Tell us what's wrong";
export const YOUR_MESSAGE = "Your message";
export const tellUsWith = (name: string, label: string) =>
  `We'll send ${[name, label ? `page ${label}` : ""].filter(Boolean).join(" and ")} with your message. `
  + "Our team fixes it and emails you, and the fix shows in your changes.";
export const TELL_US_PLAIN = "We'll send your message to our team. Our team fixes it and emails you, and the fix shows "
  + "in your changes.";
export const SEND = "Send to our team";
export const SENT = "Sent. Our team will email you when it's fixed.";

// ── messages to our team ──
export const YOUR_MESSAGES = "Your messages to our team";
export const WITH_OUR_TEAM = "Our team has it.";
export const ourTeamAnswered = (time: string) => `Our team answered, ${time}:`;
export const ABOUT = "About";
export const TEAM_MESSAGES = "Messages from the owner";
export const teamMessagesLink = (n: number) => (n ? `${TEAM_MESSAGES} (${n} waiting)` : TEAM_MESSAGES);
export const TEAM_MESSAGES_SUB = "Make each fix in this team view, then say what you did. The owner reads your answer "
  + "under My changes.";
export const WAITING = "Waiting for an answer";
export const ANSWERED = "Answered";
export const NO_MESSAGES = "The owner has not sent a message yet.";
export const NONE_WAITING = "Every message has an answer.";
export const WHAT_WE_DID = "What we did";
export const MARK_ANSWERED = "Mark answered";
export const CHANGE_ANSWER = "Change the answer";

// ── the quick questions ──
export const questionTop = (n: number, total: number, about: string) =>
  `Question ${n} of ${total} \u00b7 about ${about}'s family`;
export const backTo = (first: string) => `\u2039 Back to ${first}`;
export const pageHead = (label: string) => `Page ${label}`;

// ── our team's tools ──
export const TEAM_TOOLS = "Team tools";
export const CHANGE_RELATIVE = "Change a relative";
export const ADD_RELATIVE = "Add a relative";
export const CHANGE = "Change\u2026";
export const REMOVE = "Remove";
export const FATHER = "Father";
export const MOTHER = "Mother";
export const HUSBAND_OR_WIFE = "Husband or wife";
export const CHILD = "Child";
export const SOMEONE_IN_TREE = "Someone in the tree";
export const SOMEONE_NEW = "Someone new";
export const MAN = "Man";
export const WOMAN = "Woman";
export const NOT_KNOWN = "Not known";
export const whoIs = (first: string, noun: string) => `Who is ${first}'s ${noun}?`;

// ── My changes ──
export const EVERY_CHANGE = "Every change to your tree";
export const UNDO_ANY = "Undo any of them, in any order.";
export const UNDO_ONE = "Undo";
export const undoneAt = (time: string) => `Undone at ${time}`;
export const COULD_NOT_MAKE = "This change could not be made.";
export const NO_CHANGES_YET = "You have not changed anything yet.";
export const CHANGES_FOOT = "The Undo button at the top of every screen takes back the last change. "
  + "This list is for anything older.";

// ── Download ──
export const DOWNLOAD_TITLE = "Download your family tree";
export const DOWNLOAD_SUB = "One file with everyone in your book. It opens in Ancestry, MyHeritage, RootsMagic and "
  + "most family tree programs.";
export const DOWNLOAD_BUTTON = "Download my family tree";
export const DOWNLOAD_UNDER = "A .ged file. Your changes are in it, and you can download again any time.";
export const TIP = "Tip:";
export const TIP_TEXT = "open it in a new, empty tree first. Look it over before you add it to a tree you already keep.";
export const GOOD_TO_KNOW = "Good to know";
export const MAY_STILL_BE = "Our team checked your tree, but a few mistakes may still be there:";
export const MISTAKES = ["Someone may show up twice.", "A child may be missing their parents where a page turned.",
  "Someone the book only mentions may be in the tree."];
export const FOUND_ONE = "Found one? Open the person and fix it, or";
export const TELL_US_LINK = "tell us";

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

// ── How we put people together (screen 8) ───────────────────────────────────────────────────
export const TOGETHER_LIST_HEAD = "People we put together from more than one place in the book";
export const LOOK_UP_ANYONE = "Look up anyone in the book\u2026";
export const placesCount = (n: string) => `${n} places`;
export const SHOW_MORE_PEOPLE = "Show more people";
export const MORE_PEOPLE_BELOW = "More people further down \u2193";
export const PREV_PERSON = "\u2039 Previous";
export const NEXT_PERSON = "Next person \u203a";
export const NO_ONE_TOGETHER = "Everyone in your tree comes from one place in the book.";
export const putTogetherFrom = (him: string, n: string) =>
  `We put ${him} together from ${n} places in the book. If a place is about someone else, move it to the right person.`;
export const foundOnce = (first: string, him: string) =>
  `We found ${first} in one place in the book. If another place is about ${him}, add it.`;
export const foundNowhere = (first: string, him: string) =>
  `We did not find ${first} in the book. If a place is about ${him}, add it.`;
export const MOVE = "Move\u2026";
export const ownEntryHere = (name: string, his: string) => `${name} has an entry of ${his} own on this page.`;
export const moveTheOne = (first: string, label: string) => `Move the ${first} on page ${label} to\u2026`;
export const NEW_PERSON = "A new person of their own";
export const newPersonWhen = (first: string) => `if this ${first} is no one else in the book`;
export const bookSaysOn = (label: string) => `The book says, on page ${label}:`;
export const MOVE_HERE = "Move here";
export const becomesPartOf = (first: string, to: string) => `This ${first} becomes part of ${to}`;
export const becomesOwn = (first: string) => `This ${first} becomes a person of their own`;
export const othersStay = (n: string) => `, and the other ${n} places stay together. You can undo it.`;
export const keepsTheOther = (first: string) => `, and ${first} keeps the other place. You can undo it.`;
export const YOU_CAN_UNDO = ". You can undo it.";
export const addPlaceTo = (first: string) => `+ Add a place from the book to ${first}`;
export const addPlaceHead = (first: string) => `Add a place to ${first}`;
export const nowPartOf = (name: string) => `now part of ${name}`;
export const moveInto = (first: string) => `Move into ${first}`;
export const NO_PLACE_MATCHES = "No place in your book matches that.";
export const ALL_DIFFERENT = "These are all different people";
export const makeEachOwn = (n: string) => `Make each of these ${n} places a person of their own? You can undo it.`;
export const YES_ALL_DIFFERENT = "Yes, all different people";
