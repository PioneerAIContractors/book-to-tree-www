# book2tree workbench: More tools Implementation Plan (Release 2)

> **Public copy (24 December 2026).** The plan for the workbench's next release, More tools, written on
> 24 December and not started: it starts after Release 1 (PR #2) has merged. The first customer and the real
> books are not named, the people in its example tests are made up, and local folder paths are placeholders. The
> design specs it cites are in `docs/specs/`, renamed the same way. The Release 1 plan it builds on is `docs/workbench-plan.md`.

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans, in this session. No subagents: the
> user's standing rule is no Agent calls unless they ask for them. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** an owner who wants to go further can open More tools and get every tool the full-tools spec shows:
- the whole book's questions, one at a time ("Things to check"), with six new kinds;
- My tree as a family chart with check marks and "Check this family";
- a person's three buttons, with all seven "Something's wrong?" choices;
- a page with everyone read from it, Edit, Fix, "Add someone we missed" and "This page looks right";
- "Go back to our first version";
- other downloads and a choice of who goes in the file.

The beginner view stays exactly as Release 1 built it, and More tools is one link away from it.

**Architecture:** the same app, the same history and the same rebuild as Release 1. Nothing new is stored but
four kinds of change line (`page_checked`, `restart`, the owner's relative kinds moved over, `leave_out` with a
reason) and two files written when a workbench book is made:
- `_whole-book.json`: every question for the whole book;
- `_draft/first-version.ged`: the tree as we first made it.

The new questions come from six code rules over the pages and the tree (`checks/pages.py`, `checks/tree.py`).
`core/whole_book.py` orders them, words them and says when each one is done. More tools is a mode of the frontend,
kept per book in the browser. It changes the tabs and the buttons, never the data.

**Tech Stack:** as Release 1: Python 3.13 in the pinned pipeline's environment (FastAPI, pytest, ruff); React 18,
react-router 7, Vite 6, vitest, TypeScript 5, Node 22. Nothing is added.

**Spec:** `specs/2026-12-22-book2tree-workbench-design-full-tools.html` (in `docs/specs/`), the full-tools version of
23 December 2026. Its eight screens, its six rules
and its words table win. The detailed spec (`…-design-detailed.html`) stays the reference for what each check looks
for ("Everything on the list, and where it comes from"). The Release 1 plan
(`docs/workbench-plan.md`) is the base: its decisions D1 to D38 hold unless this plan changes one
by name.

**Starts after Release 1 has merged.** Work on a new branch `feat/workbench-more-tools`, off an up-to-date
`origin/main`, in a new worktree (`<more-tools worktree>`), with its own issue ("Workbench: More tools")
and its own PR. If PR #2 is still open when this plan starts, stop and ask: never stack one PR on another.

**What this plan does not build** (each stays in "After More tools" in the Release 1 plan):
- "The book is not sure. Keep this?" (pipeline change 4) and passages from the book as notes (change 7). The
  Download's Choices offer only who goes in the file.
- "Text, but no people", "The foot of the page may be missing", "In the index, not in the tree".
- The same answer for many after a look, beyond what one card already covers.
- The answer key on the first customer's corrected file.

"Read this page again" is Task 13. It is gated on the model keys, which are parked; until its gate opens, no screen
shows it.

---

## Global Constraints

Release 1's global constraints all hold: words, the owner's work stays theirs, look, keys, models, isolation,
layers, the pinned pipeline, this repo is public, the Python and frontend commands, and commits. On top of them:

- **Width:** every screen works from a phone (360 px) up. Two quotes side by side stack on a phone. A dialog fills
  the screen on a phone.
- **Words: the full-tools words table.** Use "Is this the same person?", "Separate them", "Not in the book,
  remove", "Things to check", "Your family tree file", "The page", "Shows up twice" and "Only mentioned". Never
  show duplicate, merge, join, dedupe, split, unmerge, delete, hallucinated, warnings, flags, errors, issues,
  GEDCOM, export, scan, image, OCR, extraction, pieces, disconnected, printed twice, role filter or uncertain.
  - "Things to check" is allowed in More tools only. The beginner screens keep their own words, held by a beginner
    list (Task 6).
- **Copy fixed by the spec, verbatim** (`{…}` is filled in; numbers one to ten inside a sentence are words):
  - Screen 1:
    - "Your family tree is ready"
    - "We found {n} people in your book."
    - "Our computer reads books well, but it makes mistakes when it puts families together. The most common one:
      the same person shows up twice."
    - "We found {total} things for you to look at. Each one is a short question with the page from your book
      beside it."
    - "Start checking" or "Carry on checking"
    - "Stop whenever you like. Your answers are saved as you go."
    - "{done} of {total} done"
    - "Or"
    - "Look at my tree", "See your family. Click anyone to check them or fix them."
    - "Download it now", "You can download any time, checked or not, and again later."
  - Screen 2: "Question {n} of {total}", "Stop for now", and the answers "Yes, same person", "No, two people" and
    "Not sure, skip".
  - Screen 3: every card's question and answers, as Task 4 lists them.
  - Screen 4:
    - "{name}'s family"
    - "up to {his} parents"
    - "This family has {n} things to check"
    - "Check this family"
    - "See {first}"
    - "Something's wrong?"
  - Screen 5:
    - the buttons "Edit", "See page {p}" and "Something's wrong?"
    - the dialog's title "What's wrong?"
    - the seven choices of Task 8
  - Screen 6:
    - "Everyone we read from page {p}"
    - "{n} people. {k} things to check on this page."
    - "Add someone we missed"
    - "This page looks right"
    - "Read this page again" (Task 13 only)
  - Screen 7:
    - "Everything you changed"
    - "Undo any of them, in any order."
    - "Want to start again?"
    - "You can always go back to the tree exactly as we first made it. Your list of changes is kept, so you can
      bring them back."
    - "Go back to our first version"
  - Screen 8:
    - "Download your family tree"
    - "You have checked {done} of {total} things. You can download now, and download again later. Your changes
      are kept."
    - "Download my family tree"
    - "A .ged file. It works with most family tree programs and websites, such as Ancestry, MyHeritage and
      RootsMagic."
    - "Other downloads"
    - "A spreadsheet of everyone in the book"
    - "The book's full text"
    - "A list of what you checked and what you decided"
    - "Your tree exactly as we first made it"
    - "Choices"
  - The download tip stays Release 1's, verbatim: "**Tip:** open it in a new, empty tree first. Look it over
    before you add it to a tree you already keep."
- **One question at a time:** no screen lists the questions. Counts are shown, and one card.
- **Everything can be undone,** going back to our first version included, in any order (D22).
- **No model is asked anything** outside Task 13.
- **Test data is made up.** Every name, line and page in a test or in the made-up book is invented. The spec's
  examples (its families, presidents and page numbers) shape the expected sentences, never the test data.
- **Before every commit,** grep the added lines for the real books' names and the first customer's name (the list
  is kept outside this repo). The count must be 0.
  Read every hit's whole line; never cut lines short when looking.

## Decisions (settled; M for More tools)

| # | decision | why |
|---|---|---|
| M1 | **More tools is a mode of the frontend, per book.** It is kept in `localStorage` under `cw-more:<uid>` (`"1"` on). "More tools ›" sits on the beginner's Home, Download and My changes; "Back to the simple view" sits at the foot of every More tools screen. The team's link has the same switch. The server serves both modes the same data. | The R1 plan: "behind a link a beginner never has to open". A mode changes what is shown, not what is true, so a session's author and the history are untouched. |
| M2 | **The More tools frame has three tabs: "Things to check {open}", "My tree", "Download".** The book's root shows screen 1. Things to check is `check`. My tree is `tree/:pid?`, the family chart. The Book tab goes away: a page opens from a person ("See page {p}"), a question, or a row of the chart, at `book/:scan` as before, and in More tools it carries the page tools. "Find a person…" and "↶ Undo" stay on every screen. | The spec's screens 1 to 8 all show these three tabs and say: "Any page opens from See page on a person, or from a question." |
| M3 | **One list for the whole book, made once with the draft.** `make_draft` writes `_whole-book.json` (version 1): every Release 1 question plus the six new kinds, in M4's order. `_to-check.json` is unchanged and still feeds the beginner's three-a-family. A question has one key in both, so an answer counts in both views.<br>• **Done** means answered by a line in force, or **settled**: its condition no longer holds (M6).<br>• The total is fixed; done only climbs, except by Undo.<br>• "Not sure, skip" writes nothing, as in Release 1. | The spec: "Question 12 of 2,387", "11 of 2,387 done". D23 already fixes the questions at make so they do not change under an owner. |
| M4 | **The order.** First, pages we could not read (`unread_page`) and families the book does not print (`not_printed`). Then people who show up twice (`printed_twice`, `numbered_under`, `over_the_page`, `same_name_nearby`). Then the rest: only mentioned (`only_mentioned`), a page turn (`page_turn`), dates (`impossible_date`), one person or more (`two_in_one`) and connected to no one (`alone`). Within a kind the bigger effect comes first (`size`), then the key. | The spec's screen 3: "pages we could not read and families the book does not print first, then people who appear twice, then the rest". The rest follow the detailed spec's order. Where the two differ, the screens win. |
| M5 | **The walk is a cursor, not a list.** `GET /check/next?after=<key>` gives the first open question after `after` in M4's order, wrapping to the start. A skip moves the cursor on, so skipped questions come back once the end is passed. The cursor is kept in `localStorage` (`cw-walk:<uid>`), so "Carry on checking" resumes. "Check this family" is the same walk limited to the family (`&family=<pid>`, the person's `shape.circle`). | The spec: "The next one comes by itself. Skipped ones come back at the end, and a no is remembered." A cursor needs no skip list on the server, which Release 1 keeps writing nothing for a skip. |
| M6 | **Each new kind says when it is settled,** from the current view: <br>• `unread_page`: someone now cites the page;<br>• `not_printed`: Release 1's rule (anyone of it left out or gone);<br>• `page_turn`: any of the children now has parents;<br>• `impossible_date`: the years now pass the rule;<br>• `two_in_one`: the person now has one entry, or their entries are no longer far apart;<br>• `alone`: the person now has a parent, a husband or wife, or a child.<br>Release 1's kinds keep `item_state`. | A fix made anywhere (a page, a person, another question) ends the questions it answers, so the owner is never asked what they already fixed. |
| M7 | **The owner may change relatives and add people.** `set_parents`, `set_spouse`, `remove_marriage` and `add_person` move into `OWNER_KINDS`, with labels in the owner's words. `TEAM_KINDS` stays `OWNER_KINDS` plus nothing new. D33 is changed by this. | The spec's Something's wrong? holds "A parent, child, husband or wife is wrong" and "Someone in her family is missing", and the R1 plan put both in More tools ("so an owner can change a relative or add someone without Tell us"). |
| M8 | **"Not in the book" is `leave_out` with `why: "not_in_book"`.** The person stays out of the tree and of every download, the spreadsheet included. "Only mentioned" stays plain `leave_out`; it is kept in the spreadsheet as "No, only mentioned". An optional `about` names the family the people were made for, for the label. | The detailed spec's decision 13: what the page does not print goes from the tree and the downloads; only-mentioned people stay in the spreadsheet. One kind keeps undo and dependents as they are. |
| M9 | **"Go back to our first version" is a `restart` line.** The compile takes only the lines after the newest restart in force (`history.in_force`). The lines before it are kept, greyed in My changes as "Set aside when you went back to our first version." with no Undo of their own. Undoing the restart brings them all back. Questions answered before it are open again. | The spec: "Your list of changes is kept, so you can bring them back." One line, undone like any other, needs no new storage. |
| M10 | **"This page looks right" is a `page_checked` line** (`{page}`). It changes nothing in the tree (`NO_BUILD`), is undoable, and the page then says "You checked this page." | The detailed spec's "Page done". It records what the owner did, in My changes, and settles nothing else. |
| M11 | **Other downloads are made on request,** like the family tree file (D13), except the first version.<br>• "A spreadsheet of everyone in the book": a CSV, one row per person.<br>• "The book's full text": a TXT, page by page.<br>• "A list of what you checked and what you decided": a CSV, one row per question, then one per change with no question.<br>• "Your tree exactly as we first made it": the `.ged` written by `make_draft` before any change, kept as `_draft/first-version.ged`.<br>No workbench book exists outside local runs (Release 1 was never deployed), so nothing is migrated: a local book is made again. | The spec's screen 8. The first version cannot be rebuilt later without disturbing the live tree, and costs one small file to keep. |
| M12 | **Choices offer only who goes in the file:** "Everyone in your tree" (the usual choice) or "Only people in a family" ("Leaves out {n} people connected to no one. They stay in the spreadsheet."). The choice is kept in `localStorage` (`cw-who:<uid>`) and sent as `?who=family`. The usual choice writes what Release 1 writes. | The beginner's one button and More tools' button must give the same file unless the owner chooses otherwise. Passages as notes wait for pipeline change 7, so the spec's line is cut to "Most people never need this: who goes in the file. The usual choice is already made." **Confirmed by the user on 24 December:** "Everyone in your tree" stays the default, over the detailed spec's decision 5 ("only people in a family"). |
| M13 | **Something's wrong? keeps "None of these? Tell us"** as one line under the seven choices. | Tell us and the team's inbox already work. An owner with a problem the seven do not name must still have a way to say it. |
| M14 | **The new checks are code over what the draft already holds.** They run in `make_draft` on the reviewed tree and its pages. `impossible_date` skips a person when our team's review answered the pipeline's impossible-date finding for them (`answers.answers_for` over `answers.merge_review_answers(draft overlay)`). | The spec: "The same checks find the questions." Our team already looked at those dates, and the owner should not meet them again. |

## Review Focus

1. **Undoing "Go back to our first version" when later changes exist.** Every line comes back in force, the tree is
   built with all of them, and a line that no longer applies is marked failed (D21), never silently dropped. A test
   is in Task 11.
2. **A change naming someone only a set-aside line made** (a person split off before the restart) is refused with
   "That person is not in your tree any more." and writes nothing. A test is in Task 11.
3. **The walk when every open question was skipped:** `next` wraps and gives the first skipped one again. When none
   is open, Things to check says so, the tab count is 0, and nothing loops. Tests are in Tasks 4 and 7.
4. **A question settled by a fix made elsewhere** (parents set from a person's dialog for a page-turn child) is
   never shown again, and done climbs by one. A test is in Task 5.
5. **"Only people in a family" when a left-out person was someone's only link:** the file holds no family pointing
   at a person it does not hold. A test is in Task 12.

## File structure

Backend, under `app/backend/src/book2tree_app/`:
- `core/history.py`: owner kinds (M7), `page_checked`, `restart`, `leave_out`'s `why` and `about`, owner
  labels, `in_force`, `SET_ASIDE`.
- `core/compile.py`: compiles `in_force` lines; `page_checked` and `restart` add nothing.
- `checks/pages.py` (new): `unread_pages`, `not_printed`, `page_turn`.
- `checks/tree.py` (new): `impossible_dates`, `far_apart`, `alone`.
- `core/whole_book.py` (new): the kinds, the order, the new kinds' items and words, read and write of
  `_whole-book.json`, `settled`, `state`, `next_open`, `counts`.
- `core/draft.py`: `make_draft` writes the whole-book list and the first version.
- `core/deliverables.py`: `who`, spreadsheet, full text, decisions, first version.
- `core/words.py` and `core/beginner_never_shown.json` (new).
- `workbench_views.py`: the View gains `all_items` and `scan_index`; `whole_item_json`, `family_json`, and the page
  gains its questions and `checked`.
- `routers/workbench.py`: `GET /check/next`, `GET /family/{pid}`, `more` on `GET /workbench`.
- `routers/changes.py`: questions looked up in the whole-book list, `in_force`, and `SET_ASIDE` on undo.
- `routers/books.py`: the file routes.
- `workbench_book.py`: `make` prints the whole-book count of every kind.
- `dev_book.py`: the made-up book gains one case of five of the new kinds.

Frontend, under `app/frontend/src/`:
- `workbench/more.ts` (new): `useMoreTools`, `useWalk`, `useWho`.
- `workbench/WorkbenchLayout.tsx`: tabs by mode.
- `workbench/MoreHome.tsx` (new): screen 1.
- `workbench/Check.tsx` (new): screens 2 and 3, the walk.
- `workbench/answers.ts` (new): `changeFor`.
- `workbench/QuestionCard.tsx`: the new kinds.
- `workbench/SomethingWrong.tsx` (new): screen 5's dialog. `workbench/Person.tsx`: three buttons in More tools.
- `workbench/FamilyChart.tsx` (new): screen 4.
- `workbench/PageTools.tsx` (new) and `workbench/TheBook.tsx`: screen 6.
- `workbench/MyChanges.tsx`: screen 7.
- `workbench/Download.tsx`: screen 8.
- `api.ts`, `types.ts`, `App.tsx`, `test/ownerWords.ts`.

Tests sit beside their Release 1 neighbours: `app/backend/tests/test_*.py`, `app/backend/tests/checks/`, and
`*.test.tsx` beside each screen.

## Tasks at a glance

| # | task | gives |
|---|---|---|
| 1 | The owner's new kinds of change | relatives, adding, removing as not in the book, a checked page |
| 2 | Page rules | `unread_page`, `not_printed`, `page_turn` |
| 3 | Tree rules | `impossible_date`, `two_in_one`, `alone` |
| 4 | The whole-book list | `_whole-book.json`, words for every card, the first version, the made-up book |
| 5 | Routes | the walk, the family, counts, answers to any question |
| 6 | The mode, the frame and screen 1 | More tools ›, three tabs, Your tree is ready |
| 7 | Things to check | screens 2 and 3 |
| 8 | A person and Something's wrong? | screen 5 |
| 9 | My tree | screen 4 and Check this family |
| 10 | A page from the book | screen 6 |
| 11 | Going back to our first version | screen 7 |
| 12 | Download | screen 8 |
| 13 | Read this page again (gated) | re-reading, within its limits |
| 14 | The doc, the whole suite and the PR | |

---

### Task 1: The owner's new kinds of change

**Files:**
- Modify: `app/backend/src/book2tree_app/core/history.py`, `routers/changes.py` (`NO_BUILD`)
- Test: `app/backend/tests/test_history.py`, `app/backend/tests/test_change_routes.py`

**Interfaces:**
- Produces:
  - `OWNER_KINDS = ("edit_person", "join", "not_same", "leave_out", "answer", "move_entry", "split", "set_parents", "set_spouse", "remove_marriage", "add_person", "page_checked", "restart")`
  - `TEAM_KINDS = OWNER_KINDS`
  - `PERSON_KEYS` gains `"about"`.
  - `leave_out` keeps `{"people", "why"?, "about"?}`. `why` is `"not_in_book"` or absent; any other value is
    refused with `CANNOT`.
  - `page_checked` keeps `{"page"}`. `restart` keeps `{}`.
  - `NO_BUILD = ("not_same", "answer", "page_checked")`.

- [ ] **Step 1: Write the failing tests** (made-up people: Ada Moss, Oscar Fenwick, Nora Quist)

```python
def test_owner_may_change_relatives_and_add():
    for kind, params in [("set_parents", {"children": ["c"], "father": "f", "mother": "m"}),
                         ("set_spouse", {"person": "f", "spouse": "m"}),
                         ("remove_marriage", {"a": "f", "b": "m"}),
                         ("add_person", {"page": "p0005", "fields": {"name": "Ada Moss"}, "father": "f"})]:
        assert history.validate(kind, params, author="owner", **WORLD) is not None

def test_owner_labels_say_you():
    assert label("set_parents", {"children": ["c"], "father": "f", "mother": "m"}, author="owner") == \
        "You said Ada Moss is Oscar Fenwick and Nora Quist's child."
    assert label("set_parents", {"children": ["c", "d"], "father": "f", "mother": ""}, author="owner") == \
        "You said Ada Moss and Eli Moss are Oscar Fenwick's children."
    assert label("set_parents", {"children": ["c"], "father": "", "mother": ""}, author="owner") == \
        "You said Ada Moss has no parents in the book."
    assert label("set_spouse", {"person": "f", "spouse": "m"}, author="owner") == \
        "You said Oscar Fenwick was married to Nora Quist."
    assert label("remove_marriage", {"a": "f", "b": "m"}, author="owner") == \
        "You said Oscar Fenwick was not married to Nora Quist."
    assert label("add_person", {"page": "p0005", "fields": {"name": "Ada Moss"}, "father": "f"}, author="owner",
                 page_label="5") == "You added Ada Moss from page 5 to Oscar Fenwick's family."

def test_not_in_book_labels():
    assert label("leave_out", {"people": ["a", "b", "c"], "why": "not_in_book", "about": "g"}, author="owner",
                 page_label="9") == "You removed the three people page 9 does not name from Grace Moss's family."
    assert label("leave_out", {"people": ["a"], "why": "not_in_book"}, author="owner") == \
        "You removed Ada Moss from your tree: not in the book."
    assert label("leave_out", {"people": ["a"], "why": "not_in_book"}, author="team") == \
        "Our team fixed your tree: removed Ada Moss, not in the book."

def test_leave_out_refuses_another_reason():
    with pytest.raises(history.ChangeRefused, match=history.CANNOT):
        history.validate("leave_out", {"people": ["a"], "why": "bored"}, author="owner", **WORLD)

def test_page_checked_is_a_line_with_no_build(client):  # test_change_routes.py
    r = client.post(f"/api/books/{UID}/changes", json={"kind": "page_checked", "params": {"page": "p0005"}},
                    headers=HDR)
    assert r.status_code == 201 and r.json()["change"]["label"] == "You checked page 5: it looks right."
    assert r.json()["build"]["builtThrough"] == r.json()["build"]["latest"]
```

Replace the Release 1 test that refuses an owner's `set_parents`
(`test_owner_session_refuses_team_kinds` in `test_change_routes.py`) with one that refuses an unknown kind
(`"rename_book"`) with "That cannot be changed here." and writes no line. Every new label passes
`words.problems(...) == []`.

- [ ] **Step 2: Run them and see them fail**

Run: `app/py -m pytest app/backend/tests/test_history.py app/backend/tests/test_change_routes.py -q`
Expected: FAIL on the owner kinds, the labels and `page_checked`.

- [ ] **Step 3: Implement the kinds in `core/history.py`**

`label()` takes the owner's branch when `author == "owner"` for the four relative kinds, with the sentences above.
`page_checked`'s label is "You checked page {p}: it looks right." (team: "Our team checked page {p}."). `restart`'s
label is "You went back to our first version." (team: "Our team went back to our first version."). The
`leave_out` sentence with `about` uses `number_word(len(people))` and `page_label`. Add `page_checked` to
`NO_BUILD` in `routers/changes.py`.

- [ ] **Step 4: Run them and see them pass**, then the whole backend suite:
  `app/py -m pytest app/backend/tests -q && app/py -m ruff check app/backend`.

- [ ] **Step 5: Commit** "Let the owner change relatives, add people and mark a page checked".

---

### Task 2: Page rules

**Files:**
- Create: `app/backend/src/book2tree_app/checks/pages.py`
- Test: `app/backend/tests/checks/test_pages.py`

**Interfaces:**
- Consumes: `book_numbers.entry_gen(row)`, `book_numbers._fold(text)`, `shape.Kin` (parents, spouses,
  children), the rows in printed order (`book_numbers.as_printed`).
- Produces:
  - `MIN_CHARS = 40`
  - `unread_pages(scans: Sequence[str], texts: Mapping[str, str | None], cited: Set[str]) -> list[str]`: the
    scans, in book order, from the first cited scan to the last, whose text has fewer than `MIN_CHARS` letters or
    digits and which no row cites.
  - `@dataclass(frozen=True) class NotPrinted: page: str; people: tuple[str, ...]; anchor: str; roles: tuple[str, ...]`
  - `not_printed(records: Sequence[Mapping[str, str]], texts: Mapping[str, str], remap: Mapping[str, str], kin: Mapping[str, Kin], sexes: Mapping[str, str], in_tree: Set[str]) -> list[NotPrinted]`
  - `@dataclass(frozen=True) class PageTurn: page: str; before: str; children: tuple[str, ...]; head: str; spouse: str`
  - `page_turn(printed: Sequence[Mapping[str, str]], kin: Mapping[str, Kin], *, taken: Set[str]) -> list[PageTurn]`

The rules, as the detailed spec words them:
- **`not_printed`:** a record is printed when its given name (the first word of `name`, folded, quotes and
  nicknames stripped) is a whole word of its page's folded text. A person is not printed when no record of theirs
  is printed and they are in the tree. The people not printed on one page are grouped by their anchor: the one
  printed person they are a husband or wife of, or a child of (directly, or through the anchor's husband or wife).
  `roles` is the sorted set of `"husband"`, `"wife"` and `"children"` they fill. A person with no printed relative
  is a group of their own with `anchor=""`.
- **`page_turn`:** on each page, take the rows printed before the page's first entry (`entry_gen` not None) that
  are not entries, have no parents in `kin` and are not in `taken`. When there are any, and the scan before this
  one holds an entry, `head` is the last entry printed on that scan and `spouse` is the head's first husband or
  wife (`""` if none). One `PageTurn` is made per page.

- [ ] **Step 1: Write the failing tests** with a made-up book built in the test.

```python
def test_unread_pages_are_the_empty_ones_between_cited_pages():
    scans = ["p1", "p2", "p3", "p4", "p5"]
    texts = {"p1": "front", "p2": LONG, "p3": "  ", "p4": LONG, "p5": None}
    assert unread_pages(scans, texts, cited={"p2", "p4"}) == ["p3"]   # p1 and p5 lie outside the cited run

def test_a_family_the_page_does_not_name():
    # page 9: "8. Grace Moss, m ——. C: 2." The reading made a husband Tom Pike and children Lula and Ned.
    found = not_printed(RECORDS, {"p9": PAGE_9}, remap={}, kin=KIN, sexes=SEXES, in_tree=ALL)
    assert found == [NotPrinted("p9", ("lula", "ned", "tom"), "grace", ("children", "husband"))]

def test_a_name_printed_in_another_place_of_the_same_person_is_printed():
    remap = {"tom@p12": "tom"}            # Tom's other record, on page 12, is printed there
    assert not_printed(RECORDS + [TOM_ON_12], TEXTS, remap=remap, kin=KIN, sexes=SEXES, in_tree=ALL) == \
        [NotPrinted("p9", ("lula", "ned"), "grace", ("children",))]

def test_children_cut_off_by_a_page_turn():
    # page 11 ends with "6. Sarah Hollis … m Robert Pell"; page 12 opens "C: Kate, John, Mary."
    assert page_turn(PRINTED, KIN, taken=set()) == [PageTurn("p12", "p11", ("kate", "john", "mary"), "sarah", "robert")]

def test_a_page_turn_ignores_children_with_parents_and_taken_people():
    assert page_turn(PRINTED, KIN_JOHN_HAS_PARENTS, taken={"mary"})[0].children == ("kate",)
```

- [ ] **Step 2: Run them and see them fail.** Run: `app/py -m pytest app/backend/tests/checks/test_pages.py -q`

- [ ] **Step 3: Implement `checks/pages.py`** to the interfaces above. No model and no storage. Its callers read
  the files.

- [ ] **Step 4: Run them and see them pass,** then `app/py -m ruff check app/backend`.

- [ ] **Step 5: Commit** "Find pages we could not read, families the page does not name, and page turns".

---

### Task 3: Tree rules

**Files:**
- Create: `app/backend/src/book2tree_app/checks/tree.py`
- Test: `app/backend/tests/checks/test_tree.py`

**Interfaces:**
- Consumes: `export.gedcom.Individual` (`events` with `tag` and `date`), `shape.Kin`.
- Produces:
  - `FAR_SCANS = 40`, `YOUNGEST_PARENT = 12`
  - `@dataclass(frozen=True) class BadDate: rule: str; people: tuple[str, ...]; years: dict[str, int]`, where
    `rule` is one of `"after_death"`, `"before_parent"`, `"young_parent"`, `"marriage_before_birth"` and
    `"marriage_after_death"`. `people[0]` is the one whose date is wrong; a parent is `people[1]`.
  - `years_of(person: Individual) -> dict[str, int]`: keys `"birth"`, `"death"` and `"marriage"` (the first
    marriage year), each only when a four-digit year is in the date.
  - `impossible_dates(individuals: Mapping[str, Individual], kin: Mapping[str, Kin], *, skip: Set[str]) -> list[BadDate]`.
    `skip` is the people our team's review answered (M14).
  - `breaks(rule: str, years: Mapping[str, int], parent_years: Mapping[str, int] | None) -> bool`. It is the one
    test of each rule, which `settled` also uses (Task 4).
  - `@dataclass(frozen=True) class FarApart: person: str; entries: tuple[str, ...]; first: str; last: str; lists_only: bool`
  - `far_apart(entries: Mapping[str, Sequence[str]], records: Mapping[str, Mapping[str, str]], scan_index: Mapping[str, int], *, far: int = FAR_SCANS) -> list[FarApart]`:
    people whose entries' scans span more than `far` scans. `lists_only` is true when no entry is a numbered
    entry (`entry_gen` None for all).
  - `alone(kin: Mapping[str, Kin], people: Iterable[str]) -> list[str]`: people with no parent, husband or wife,
    or child, in the order given.

- [ ] **Step 1: Write the failing tests**

```python
def test_born_after_death():
    assert impossible_dates({"j": person("j", birth="1820", death="1787")}, KIN0, skip=set()) == \
        [BadDate("after_death", ("j",), {"birth": 1820, "death": 1787})]

def test_a_child_before_a_parent_and_a_parent_too_young():
    found = impossible_dates(FAMILY, KIN, skip=set())
    assert BadDate("before_parent", ("kid", "dad"), {"birth": 1801, "parent_birth": 1810}) in found
    assert BadDate("young_parent", ("kid2", "mum"), {"birth": 1830, "parent_birth": 1822}) in found

def test_a_marriage_outside_a_life():
    assert impossible_dates({"m": person("m", birth="1850", marriage="1840")}, KIN0, skip=set())[0].rule == \
        "marriage_before_birth"

def test_people_our_team_answered_are_skipped():
    assert impossible_dates({"j": person("j", birth="1820", death="1787")}, KIN0, skip={"j"}) == []

def test_a_partial_date_with_no_year_is_never_wrong():
    assert impossible_dates({"j": person("j", birth="May", death="1787")}, KIN0, skip=set()) == []

def test_far_apart_needs_more_than_forty_scans():
    idx = {f"p{i}": i for i in range(1, 200)}
    assert [f.person for f in far_apart({"w": ["w@p10", "w@p60"], "v": ["v@p10", "v@p50"]}, RECS, idx)] == ["w"]

def test_alone_has_no_relative():
    assert alone(KIN, ["solo", "kid"]) == ["solo"]
```

- [ ] **Step 2: Run them and see them fail.** Run: `app/py -m pytest app/backend/tests/checks/test_tree.py -q`
- [ ] **Step 3: Implement `checks/tree.py`.** It has no model and no storage.
- [ ] **Step 4: Run them and see them pass,** then run ruff.
- [ ] **Step 5: Commit** "Find dates that cannot be right, people from pages far apart, and people connected to
  no one".

---

### Task 4: The whole-book list

**Files:**
- Create: `app/backend/src/book2tree_app/core/whole_book.py`
- Modify: `core/draft.py` (`make_draft`), `workbench_book.py` (`make`'s printout), `dev_book.py`
- Test: `app/backend/tests/test_whole_book.py`, `test_draft.py`, `test_workbench_book.py`, `test_dev_book.py`

**Interfaces:**
- Consumes: `to_check.Item`, `to_check.ordered`'s tie rule, Release 1's `item_state`, Tasks 2 and 3.
- Produces:
  - `FILENAME = "_whole-book.json"`, `VERSION = 1`, `FIRST_VERSION = "first-version.ged"` (under
    `current.draft_dir`).
  - `ORDER = ("unread_page", "not_printed", "printed_twice", "numbered_under", "over_the_page", "same_name_nearby", "only_mentioned", "page_turn", "impossible_date", "two_in_one", "alone")`
  - `NEW_KINDS = ("unread_page", "not_printed", "page_turn", "impossible_date", "two_in_one", "alone")`
  - `key(kind: str, people: Iterable[str], part: str = "") -> str`, which is `to_check._key` with `:{part}` added
    when `part` is not empty (a page for `unread_page`, a rule for `impossible_date`).
  - `new_items(*, unread, not_printed, turns, dates, far, lonely, scan_index) -> list[Item]`, where each Item's
    `suggestion` holds what its card and its change need:
    - `unread_page`: `{"page"}`;
    - `not_printed`: `{"leave", "anchor", "roles"}`;
    - `page_turn`: `{"children", "head", "spouse", "before"}`;
    - `impossible_date`: `{"rule", "years"}`;
    - `two_in_one`: `{"apart", "first", "last", "lists_only", "n"}`;
    - `alone`: `{}`.
  - `ordered(items) -> list[Item]` (M4).
  - `write(book, items)`, `read(book) -> list[Item] | None` (None for a missing file or another version).
  - `question_text(item, sexes, names, given) -> str`, `why_text(item, names, given, sexes, labels) -> str`,
    `answers_of(item, sexes) -> list[tuple[str, str]]`. They give the new kinds' words and pass Release 1's kinds
    to `to_check`.
  - `settled(view, item) -> bool` (M6), `state(view, item, answered, left) -> str` (`"answered"`, `"settled"`,
    `"open"`).
  - `counts(view, items, changes) -> dict` (`{"total", "done"}`).
  - `next_open(view, items, changes, *, after: str = "", circle: Set[str] | None = None) -> Item | None` (M5).
  - `kind_counts(items) -> dict[str, int]`: every kind of `ORDER`, zeros included.

**The new cards' words,** exactly. `{p}` is a page label, numbers one to ten are words, and pronouns follow the
recorded sex, with they, their and them when it is not known.

| kind | question | why | answers (key, label) |
|---|---|---|---|
| `unread_page` | "We couldn't read page {p}" | "Anyone printed on this page may be missing from your tree." | (`type`, "Type it in myself"), (`blank`, "No names on this page") |
| `not_printed`, a family | "Is this family in your book?" | "Page {p} names no {roles}, but we made {n} people for them." (roles joined with "and": "husband and no children" reads "names no husband and no children") | (`remove`, "Not there, remove them"), (`keep`, "Keep them") |
| `not_printed`, one person | "Is {name} in your book?" | "Page {p} does not name {name}, but we made a person for {him}." | (`remove`, "Not there, remove {him}"), (`keep`, "Keep {him}") |
| `page_turn` | "Are these {head_first} and {spouse_first}'s children?" (one child: "Is {first} {head_first} and {spouse_first}'s {son}?"; no spouse: "{head_first}'s") | "Their parents' entry starts at the foot of page {before}, and the page turn cut them off." (one child: "{His} parents' entry …") | (`yes`, "Yes, their children") or (`yes`, "Yes, their {son}"), (`no`, "No") |
| `impossible_date` | "This date can't be right" | after_death: "{name} on page {p} is born in {birth} and dies in {death}." · before_parent: "{name} on page {p} is born in {birth}, before {his} {father} {parent} was born, in {parent_birth}." · young_parent: "{name} on page {p} is born in {birth}, when {his} {father} {parent} was {age}." · marriage: "{name} on page {p} marries in {marriage} but is born in {birth}." / "… but dies in {death}." | (`fix`, "Fix the date"), (`keep`, "The book says so, keep it") |
| `two_in_one` | "One person, or {n}?" | "We made one {first} from {n} {lists of children / places in the book}, on pages {first_p} to {last_p}." | (`separate`, "{N} people, separate them"), (`one`, "One person") |
| `alone` | "Who does {first} belong to?" | "{He} is on pages {list}, but not connected to anyone in your tree." (one page: "on page {p}") | (`choose`, "Choose {his} family"), (`leave`, "Leave {him} as {he} is") |

Every card adds Release 1's `SKIP` ("Not sure, skip"). The quotes:
- `unread_page` has none; the card shows "Page {p}: we could not read it." and "See the picture of this page".
- `not_printed` quotes the anchor's line, with the anchor marked.
- `page_turn` quotes the children's line on its page, with the children marked (`mention_marks`).
- `impossible_date` quotes the person's own line.
- `two_in_one` quotes the first entry's line and the last one's.
- `alone` quotes the person's first line.

A new card's `effect` is `""`.

- [ ] **Step 1: Write the failing tests**

```python
def test_order_puts_pages_and_families_first_and_alone_last():
    kinds = [i.kind for i in whole_book.ordered(MIXED_ITEMS)]
    assert kinds[:2] == ["unread_page", "not_printed"] and kinds[-1] == "alone"
    assert kinds.index("printed_twice") < kinds.index("only_mentioned") < kinds.index("page_turn")

def test_every_new_card_is_in_the_owners_words():
    for item in NEW_ITEMS_ONE_OF_EACH:
        text = " ".join([whole_book.question_text(item, SEXES, NAMES, GIVEN),
                         whole_book.why_text(item, NAMES, GIVEN, SEXES, LABELS),
                         *[label for _, label in whole_book.answers_of(item, SEXES)]])
        assert words.problems(text) == []

def test_the_spec_sentences():
    assert whole_book.why_text(NOT_PRINTED_GRACE, NAMES, GIVEN, SEXES, {"p9": "9"}) == \
        "Page 9 names no husband and no children, but we made three people for them."
    assert whole_book.question_text(TWO_IN_ONE_SILAS_SEVEN, SEXES, NAMES, GIVEN) == "One person, or seven?"
    assert dict(whole_book.answers_of(TWO_IN_ONE_SILAS_SEVEN, SEXES))["separate"] == "Seven people, separate them"
    assert whole_book.why_text(BORN_AFTER_DEATH, NAMES, GIVEN, SEXES, {"p34": "34"}) == \
        "Jacob Thornbury on page 34 is born in 1820 and dies in 1787."

def test_settled_by_a_fix_made_elsewhere(view_after):
    item = PAGE_TURN_KATE
    assert not whole_book.settled(view_after([]), item)
    assert whole_book.settled(view_after([set_parents(["kate"], "robert", "sarah")]), item)

def test_next_wraps_to_the_skipped_ones():
    items = whole_book.ordered(THREE_ITEMS)
    assert whole_book.next_open(VIEW, items, [], after=items[2].key).key == items[0].key
    assert whole_book.next_open(VIEW, items, ANSWER_ALL_THREE) is None

def test_counts_climb_with_answers_and_settles():
    assert whole_book.counts(VIEW, ITEMS, []) == {"total": 11, "done": 0}
    assert whole_book.counts(VIEW, ITEMS, [answer(ITEMS[0].key, "blank")])["done"] == 1

def test_make_draft_writes_the_whole_book_list_and_the_first_version(made_book):   # test_draft.py
    items = whole_book.read(made_book)
    assert {i.kind for i in items} >= {"printed_twice", "unread_page", "not_printed", "page_turn",
                                         "impossible_date", "alone"}
    assert storage.read_text(current.draft_dir(made_book) / whole_book.FIRST_VERSION).startswith("0 HEAD")

def test_make_prints_every_whole_book_kind(capsys, made_book):   # test_workbench_book.py
    out = capsys.readouterr().out
    assert all(f"{k}:" in out for k in whole_book.ORDER)
```

`test_dev_book.py` adds: the made-up book's whole-book list holds `unread_page`, `not_printed`, `page_turn`,
`impossible_date` and `alone`. Its 14 pages cannot reach 40 scans, so `two_in_one` is tested by the unit tests
only.

- [ ] **Step 2: Run them and see them fail.**
  Run: `app/py -m pytest app/backend/tests/test_whole_book.py app/backend/tests/test_draft.py app/backend/tests/test_workbench_book.py app/backend/tests/test_dev_book.py -q`

- [ ] **Step 3: Implement `core/whole_book.py`, and call it from `make_draft`.** After Release 1's questions:
  - `unread_pages` runs over `guest.guest_scans(dir_name)`, with every scan's text from `current.page_text`.
  - `not_printed` runs over `_extracted(dir_name)`.
  - `page_turn` runs over `printed`, with `taken` = the people of Release 1's pairs.
  - `impossible_dates` gets `skip` = the people of every impossible-date finding our team answered.
    - Run `tree_check.check_tree(rows, records=_extracted(dir_name), effective=remap)`.
    - Keep the answers from `answers.answers_for(report, answers.merge_review_answers(current.draft_overlay(dir_name)))`.
    - Keep only the findings of `tree_check.IMPOSSIBLE_DATE.key`.
  - `far_apart` runs over `workbench_views.entries_by_person`.
  - `alone` runs over the built tree's people.

  `write` the ordered list with Release 1's questions, and write the first version with `ged.ged_text` from
  `built`, with `deliverables.file_note`. `workbench_book make` prints `kind_counts` one line a kind, zeros
  included.

  The made-up book (`dev_book.py`) gains:
  - a blank page between two family pages;
  - "C: 2." under an entry with no husband named, which the rows fill with a made-up husband and two children;
  - a list of children at the top of a page under an entry at the foot of the page before;
  - one person born after their death;
  - one person mentioned once, with no family.

  Keep `SEED` and the Release 1 cases as they are.

- [ ] **Step 4: Run them and see them pass,** then the whole backend suite and ruff. Rebuild the made-up book
  (`dev_book --force`) and read the printed counts.

- [ ] **Step 5: Commit** "Make the whole book's list of questions and keep the first version".

---

### Task 5: Routes

**Files:**
- Modify: `workbench_views.py`, `routers/workbench.py`, `routers/changes.py`
- Test: `app/backend/tests/test_workbench_routes.py`, `test_change_routes.py`, `test_workbench_views.py`

**Interfaces:**
- Consumes: Task 4's `whole_book.*`.
- Produces (JSON shapes the frontend's `types.ts` copies):
  - `View.all_items: list[Item]` (empty when the book has no whole-book file) and
    `View.scan_index: dict[str, int]`.
  - `GET /api/books/{uid}/workbench` adds `"more": {"total": int, "done": int} | null`.
  - `GET /api/books/{uid}/check/next?after=<key>&family=<pid>` →
    `{"item": ItemJson | null, "total": int, "done": int, "familyOpen": int | null}`. `ItemJson` is Release 1's
    `item_json` shape, which `whole_item_json(view, item)` gives for every kind. `familyOpen` is the family's
    open count when `family` is given.
  - `GET /api/books/{uid}/family/{pid}` →
    `{"person": Row, "spouses": [Row & {"married": str}], "children": [Row], "parents": [Row], "checks": {pid: int}, "open": int, "example": str}`.
    `Row` is Release 1's `person_row` plus `"pages": [label]` and `"scan": str`. `checks` counts each shown
    person's open questions. `open` and `example` cover the person's circle; `example` is "For example: {why}"
    of its first open question, or `""`.
  - `GET /api/books/{uid}/pages/{scan}` adds `"questions": [{"key", "text"}]` (the open whole-book questions
    whose pages hold this scan, each as its why) and `"checked": bool` (a `page_checked` line in force).
  - `POST /changes` finds `item` in `view.all_items`, then in `view.items`. The question's text and the answer's
    label in the line's sentence come from `whole_book.question_text` and `whole_book.answers_of`.

- [ ] **Step 1: Write the failing tests**

```python
def test_next_walks_the_whole_book_in_order(client):
    first = client.get(f"/api/books/{UID}/check/next", headers=HDR).json()
    assert first["item"]["kind"] == "unread_page" and first["done"] == 0
    after = client.get(f"/api/books/{UID}/check/next", params={"after": first["item"]["key"]}, headers=HDR).json()
    assert after["item"]["key"] != first["item"]["key"]

def test_answering_counts_in_both_views(client):
    item = next_item(client, kind="printed_twice")
    post_answer(client, item, "not_same")
    assert client.get(f"/api/books/{UID}/workbench", headers=HDR).json()["more"]["done"] == 1
    assert item["key"] not in beginner_question_keys(client)

def test_a_question_settled_by_a_fix_elsewhere_is_not_shown(client):
    turn = next_item(client, kind="page_turn")
    post_change(client, "set_parents", {"children": [turn["people"][0]["id"]], "father": FATHER, "mother": ""})
    wait_built(client)
    keys = walk_all_keys(client)
    assert turn["key"] not in keys

def test_family_check_is_limited_to_the_circle(client):
    r = client.get(f"/api/books/{UID}/check/next", params={"family": HEAD}, headers=HDR).json()
    assert set(p["id"] for p in r["item"]["people"]) & CIRCLE_OF_HEAD

def test_family_json(client):
    fam = client.get(f"/api/books/{UID}/family/{HEAD}", headers=HDR).json()
    assert fam["person"]["id"] == HEAD and fam["children"] and fam["open"] >= 1
    assert fam["example"].startswith("For example: ")

def test_a_book_with_no_whole_book_file_has_no_more(client_r1_book):
    assert client_r1_book.get(f"/api/books/{UID}/workbench", headers=HDR).json()["more"] is None

def test_new_routes_answer_404_for_another_book(client):
    for path in ("check/next", f"family/{HEAD}"):
        assert client.get(f"/api/books/{OTHER}/{path}", headers=HDR).json() == {"detail": "No such book."}
```

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement the routes and views to the shapes above.** The views cache keeps `all_items` with the
  rest of the View.
- [ ] **Step 4: Run them and see them pass,** then the whole backend suite and ruff.
- [ ] **Step 5: Commit** "Serve the whole book's questions, a family and a page's questions".

---

### Task 6: The mode, the frame and screen 1

**Files:**
- Create: `workbench/more.ts`, `workbench/MoreHome.tsx`, `core/beginner_never_shown.json` (backend)
- Modify: `core/never_shown.json` and `core/words.py` (backend), `test/ownerWords.ts`, `WorkbenchLayout.tsx`,
  `Home.tsx`, `Download.tsx`, `MyChanges.tsx`, `App.tsx`, `api.ts`, `types.ts`
- Test: `test_words.py`, `WorkbenchLayout.test.tsx`, `MoreHome.test.tsx`, `Home.test.tsx`

**Interfaces:**
- Produces:
  - `never_shown.json` without `"things to check"`. `beginner_never_shown.json` is `["things to check"]`.
  - `words.problems(text, *, beginner: bool = False)`.
  - `expectOwnerWords(el, { beginner = true } = {})`. Release 1's tests keep the default. Every More tools
    screen's test passes `{ beginner: false }`.
  - `useMoreTools(uid): [boolean, (on: boolean) => void]` (`cw-more:<uid>`),
    `useWalk(uid): [string, (key: string) => void]` (`cw-walk:<uid>`),
    `useWho(uid): ["everyone" | "family", (w) => void]` (`cw-who:<uid>`).
  - `Workbench.more: { total: number; done: number } | null` in `types.ts`.
  - Routes: `check`, `tree/:pid?`. The index route renders `MoreHome` in More tools mode and `Home` otherwise.

- [ ] **Step 1: Write the failing tests**

```tsx
it("shows More tools' three tabs, with the open count", async () => {
  setMore(UID, true); renderAt(`/books/${UID}`, { workbench: { ...WB, more: { total: 14, done: 3 } } });
  expect(await tabNames()).toEqual(["Things to check 11", "My tree", "Download"]);
  expectOwnerWords(document.body, { beginner: false });
});
it("keeps the simple tabs and offers More tools when off", async () => {
  renderAt(`/books/${UID}`, { workbench: { ...WB, more: { total: 14, done: 3 } } });
  expect(await tabNames()).toEqual(["My tree", "The book", "Download"]);
  await user.click(screen.getByRole("link", { name: "More tools ›" }));
  expect(localStorage.getItem(`cw-more:${UID}`)).toBe("1");
});
it("hides More tools for a book with no whole-book list", async () => {
  renderAt(`/books/${UID}`, { workbench: { ...WB, more: null } });
  expect(screen.queryByRole("link", { name: "More tools ›" })).toBeNull();
});
it("screen 1 says Start checking first and Carry on checking after", async () => {
  setMore(UID, true); renderAt(`/books/${UID}`, { workbench: { ...WB, more: { total: 14, done: 0 } } });
  expect(await screen.findByRole("heading", { name: "Your family tree is ready" })).toBeInTheDocument();
  expect(screen.getByText("We found 14 things for you to look at. Each one is a short question with the page from your book beside it.")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Start checking" })).toHaveAttribute("href", `/books/${UID}/check`);
  setWalk(UID, "k1"); rerenderAt(`/books/${UID}`, { workbench: { ...WB, more: { total: 14, done: 3 } } });
  expect(await screen.findByRole("link", { name: "Carry on checking" })).toBeInTheDocument();
  expect(screen.getByText("3 of 14 done")).toBeInTheDocument();
});
it("says so when nothing is left", async () => {
  setMore(UID, true); renderAt(`/books/${UID}`, { workbench: { ...WB, more: { total: 14, done: 14 } } });
  expect(await screen.findByText("14 of 14 done. Nothing is left to look at.")).toBeInTheDocument();
  expect(screen.queryByRole("link", { name: /checking/ })).toBeNull();
});
```

```python
def test_things_to_check_is_for_more_tools_only():
    assert words.problems("Things to check 11") == []
    assert words.problems("Things to check 11", beginner=True) == ["things to check"]
```

Also add a phone test: at 360 px the tabs fit on one line, and nothing is wider than the screen (Release 1's
`useMedia` pattern).

- [ ] **Step 2: Run them and see them fail.** Run (in `app/frontend`):
  `npx vitest run src/workbench/WorkbenchLayout.test.tsx src/workbench/MoreHome.test.tsx src/workbench/Home.test.tsx`,
  and then `app/py -m pytest app/backend/tests/test_words.py -q`.
- [ ] **Step 3: Implement** the mode, the tabs, "More tools ›" and "Back to the simple view", and `MoreHome` with
  screen 1's copy (Global Constraints) and the counts from `workbench.more`.
- [ ] **Step 4: Run them and see them pass,** then `npx vitest run && npx tsc -b --noEmit && npm run lint`.
- [ ] **Step 5: Commit** "Add More tools: the switch, three tabs and Your tree is ready".

---

### Task 7: Things to check (screens 2 and 3)

**Files:**
- Create: `workbench/Check.tsx`, `workbench/answers.ts`
- Modify: `workbench/QuestionCard.tsx`, `workbench/Relatives.tsx` (a `"parents"` mode), `workbench/FixDialog.tsx`,
  `api.ts` (`checkNext(uid, after, family?)`)
- Test: `Check.test.tsx`, `answers.test.ts`, `QuestionCard.test.tsx`, `Relatives.test.tsx`, `FixDialog.test.tsx`

**Interfaces:**
- Consumes: `GET /check/next` (Task 5); `FixDialog`, `Relatives` and Release 1's posting of a change with `item`
  and `answer`.
- Changes: `Relatives`' `mode` becomes `"change" | "add" | "parents"`. `"parents"` opens straight on choosing
  the person's parents and posts `set_parents`. `FixDialog` and `Relatives` take an optional
  `item?: { key: string; answer: string }`, which they post with their change.
- Produces:
  - `changeFor(item: ItemJson, answer: string): { kind: string; params: object } | { open: "fix" | "parents" | "page"; person?: string; scan?: string } | null`.
    The mapping:
    - Release 1's kinds: as Release 1 posts them.
    - `unread_page`: `type` → `{open: "page", scan}` (the page opens with Add someone we missed); `blank` →
      `answer`.
    - `not_printed`: `remove` → `leave_out {people, why: "not_in_book", about: anchor}`; `keep` → `answer`.
    - `page_turn`: `yes` → `set_parents {children, father, mother}`, with father and mother taken from the head
      and spouse by sex (one unknown fills the empty slot); `no` → `answer`.
    - `impossible_date`: `fix` → `{open: "fix", person}`; `keep` → `answer`.
    - `two_in_one`: `separate` → `split {person, apart}`; `one` → `answer`.
    - `alone`: `choose` → `{open: "parents", person}`; `leave` → `answer`.
    - `skip` → `null` (nothing is written, the walk moves on).

    A dialog opened by `{open}` posts its own change with the same `item` and `answer`, so the question is done
    when that change is made.
  - `Check` reads `?family=<pid>` for Check this family, and keeps the cursor in `useWalk` (family walks keep no
    cursor).

- [ ] **Step 1: Write the failing tests**

```tsx
it("asks one question with its count and moves on by itself", async () => {
  mockNext([CARD_SAME, CARD_TURN]); renderAt(`/books/${UID}/check`);
  expect(await screen.findByText("Question 1 of 14")).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "No, two people" }));
  expect(await screen.findByRole("heading", { name: "Are these Sarah and Robert's children?" })).toBeInTheDocument();
  expectOwnerWords(document.body, { beginner: false });
});
it("skips with S and writes nothing", async () => { /* no POST; checkNext called with after=CARD_SAME.key */ });
it("Y and N answer, Z undoes, and keys do nothing in an input", async () => { /* Release 1's keys */ });
it("Stop for now goes back to screen 1", async () => { /* link to /books/UID */ });
it("Fix the date opens the fix dialog and the edit carries the question", async () => {
  // POST body: { kind: "edit_person", item: CARD_DATE.key, params: { ..., answer: "fix" } }
});
it("Type it in myself opens the page with Add someone we missed", async () => {
  // navigates to /books/UID/book/<scan>?add=1
});
it("says when nothing is left", async () => {
  mockNext([]); renderAt(`/books/${UID}/check`);
  expect(await screen.findByText("You have looked at everything we found.")).toBeInTheDocument();
});
it("stacks the two quotes on a phone", async () => { setWidth(360); /* the quotes' container is one column */ });
```

`answers.test.ts` holds one case per row of `changeFor`'s mapping, with made-up ids.

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** `Check`, `changeFor` and the new kinds in `QuestionCard`:
  - `unread_page` has no quote and shows "Page {p}: we could not read it.";
  - `two_in_one` has two quotes;
  - a card with an empty `effect` shows no effect line.
- [ ] **Step 4: Run them and see them pass,** then the whole frontend check.
- [ ] **Step 5: Commit** "Ask the whole book's questions one at a time".

---

### Task 8: A person and Something's wrong? (screen 5)

**Files:**
- Create: `workbench/SomethingWrong.tsx`
- Modify: `workbench/Person.tsx`, `workbench/Relatives.tsx` (owner use), `workbench/TeamTools.tsx` (the team's
  panel goes: the team has Something's wrong? like the owner)
- Test: `SomethingWrong.test.tsx`, `Person.test.tsx`, `TeamTools.test.tsx` (removed with its component)

**Interfaces:**
- Consumes: `FixDialog`, `SamePersonAs` (route `people/:pid/same-as`), `Together` (route `together/:pid`),
  `Relatives` (`mode: "change" | "add" | "parents"`), `NotPartDialog`, `TellUs`, and Task 1's kinds.
- Produces: `SomethingWrong({ uid, person, family?: { people: string[]; head: string }, onDone })`.

The seven choices, in order. `{She}`/`{her}` follow the sex, with "They are" and "them" when it is not known.

| choice | line under it | opens |
|---|---|---|
| "A name, date or place is wrong" | "Type the right one." | `FixDialog` |
| "{She} is the same person as someone else" | "Pick who, and we put them together." | Same person as… |
| "Two different people are mixed up here" | "See what {she} is made from, and pull them apart." | How we put people together, for this person |
| "A parent, child, husband or wife is wrong" | "Change, remove or add a relative." | `Relatives mode="change"` |
| "Someone in {her} family is missing" | "Add them, with the page they are on." | `Relatives mode="add"` |
| "{She} is only mentioned, not family" | "Leave {her} out of the tree." | `NotPartDialog` |
| "{She} is not in the book" | "Remove {her}. You can undo it." | a confirm, then `leave_out {people: [pid], why: "not_in_book"}` |

On a family (`family` given), the last choice is "This family is not in the book", with "Remove them all. You can
undo it.": `leave_out {people: family.people, why: "not_in_book", about: family.head}`. Under the seven sits "None
of these? Tell us" (M13).

In More tools, a person shows three buttons: "Edit" (`FixDialog`), "See page {p}" (their first page) and
"Something's wrong?". In the simple view the person is as Release 1 built it.

- [ ] **Step 1: Write the failing tests**

```tsx
it("offers the seven choices in her words", async () => {
  openWrong(PERSON_F);
  expect(choiceNames()).toEqual(["A name, date or place is wrong", "She is the same person as someone else",
    "Two different people are mixed up here", "A parent, child, husband or wife is wrong",
    "Someone in her family is missing", "She is only mentioned, not family", "She is not in the book"]);
  expectOwnerWords(document.body, { beginner: false });
});
it("says they when the sex is not known", async () => {
  openWrong(PERSON_U); expect(choiceNames()[1]).toBe("They are the same person as someone else");
});
it("not in the book confirms, then removes her", async () => {
  // POST { kind: "leave_out", params: { people: [F], why: "not_in_book" } }
});
it("a family's last choice removes the whole family", async () => { /* params.people == family.people */ });
it("Someone in her family is missing adds a person from a page", async () => { /* add_person, author owner */ });
it("a person in More tools has Edit, See page and Something's wrong?", async () => {
  setMore(UID, true); renderPerson(F);
  expect(buttonNames()).toEqual(["Edit", "See page 5", "Something's wrong?"]);
});
it("fills the screen on a phone", async () => { setWidth(360); /* dialog has the full-screen class */ });
```

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** `SomethingWrong` and the three buttons. `Relatives` takes the owner's session as it
  takes the team's.
- [ ] **Step 4: Run them and see them pass,** then the whole frontend check.
- [ ] **Step 5: Commit** "Give a person Something's wrong? with all seven choices".

---

### Task 9: My tree (screen 4)

**Files:**
- Create: `workbench/FamilyChart.tsx`
- Modify: `api.ts` (`family(uid, pid)`), `App.tsx` (`tree/:pid?`)
- Test: `FamilyChart.test.tsx`

**Interfaces:**
- Consumes: `GET /family/{pid}` (Task 5), `SomethingWrong` with `family` (Task 8).
- Produces: `FamilyChart`. Without a `pid` it opens on the last family viewed (`localStorage` `cw-tree:<uid>`),
  else on `workbench.start`. `start` is a field added to `GET /workbench` in this task: the person with no
  parents, in the largest connected group, with the most descendants; ties go to the earliest page, then the id.

The chart is a list, not a drawing, so it reads on a phone:
- "{name}'s family" with "up to {his} parents" (a link to the parents' family, shown when there are parents);
- the person's row, then each husband or wife ("married {name}");
- each child's row, indented. A row shows the name, `life`, "page {p}" or "pages {p}, {q}", and a check mark when
  `checks[pid] > 0`.

Pressing a row opens a card at the foot: name, relation line, page, "See {first}" and "Something's wrong?". Under
the family sits "This family has {n} things to check", `example`, and "Check this family" (`check?family=<pid>`).
The family's own "Something's wrong?" passes `family`.

- [ ] **Step 1: Write the failing tests**

```tsx
it("shows the family with check marks and its count", async () => {
  mockFamily(FAMILY_OSCAR); renderAt(`/books/${UID}/tree/${OSCAR}`);
  expect(await screen.findByRole("heading", { name: "Oscar Fenwick's family" })).toBeInTheDocument();
  expect(screen.getByText("This family has 4 things to check")).toBeInTheDocument();
  expect(checkMarked()).toEqual(["Henry", "Ada"]);
  expect(screen.getByRole("link", { name: "Check this family" })).toHaveAttribute("href", `/books/${UID}/check?family=${OSCAR}`);
  expectOwnerWords(document.body, { beginner: false });
});
it("goes up to his parents", async () => { /* link to /tree/<father> */ });
it("opens a child's card with See and Something's wrong?", async () => { /* "See Henry" → /people/<id> */ });
it("opens on the last family viewed", async () => { /* cw-tree:<uid> */ });
it("fits a phone", async () => { setWidth(360); /* no row wider than the screen */ });
```

```python
def test_start_is_the_top_of_the_largest_family(client):   # test_workbench_routes.py
    assert client.get(f"/api/books/{UID}/workbench", headers=HDR).json()["start"] == MADE_UP_TOP
```

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** `FamilyChart` and `start`.
- [ ] **Step 4: Run them and see them pass,** then the whole check, backend and frontend.
- [ ] **Step 5: Commit** "Show My tree as a family with check marks and Check this family".

---

### Task 10: A page from the book (screen 6)

**Files:**
- Create: `workbench/PageTools.tsx`
- Modify: `workbench/TheBook.tsx`
- Test: `PageTools.test.tsx`, `TheBook.test.tsx`

**Interfaces:**
- Consumes: `GET /pages/{scan}` with `questions` and `checked` (Task 5), `FixDialog`, `Relatives mode="add"`
  with a fixed page, `page_checked` (Task 1).
- Produces: in More tools the page shows "‹ Page {p} · Page {p} · Page {p} ›", the text with names marked, and
  `PageTools`:
  - "Everyone we read from page {p}"
  - "{n} people. {k} things to check on this page." (k as a word up to ten; "Nothing to check on this page." when
    0)
  - each person: name, life or relation, and "Edit"
  - each open question: its why and "Fix" (opens the card in the walk: `check?after=<previous key>`)
  - "Add someone we missed", which opens on `?add=1` too
  - "This page looks right", which becomes "You checked this page." once checked

  Pointing at a person's row marks the name in the text, as the book does.

- [ ] **Step 1: Write the failing tests**

```tsx
it("lists everyone read from the page with Edit, and the page's questions with Fix", async () => {
  setMore(UID, true); mockPage(PAGE_12); renderAt(`/books/${UID}/book/p12`);
  expect(await screen.findByRole("heading", { name: "Everyone we read from page 12" })).toBeInTheDocument();
  expect(screen.getByText("9 people. Two things to check on this page.")).toBeInTheDocument();
  expect(screen.getAllByRole("button", { name: "Edit" })).toHaveLength(9);
  expect(screen.getAllByRole("link", { name: "Fix" })).toHaveLength(2);
  expectOwnerWords(document.body, { beginner: false });
});
it("Add someone we missed adds from this page", async () => { /* add_person params.page == "p12" */ });
it("opens Add someone we missed from ?add=1", async () => { /* dialog open on load */ });
it("This page looks right marks the page", async () => { /* page_checked → "You checked this page." */ });
it("the simple view's page is unchanged", async () => { /* no PageTools when More tools is off */ });
```

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** `PageTools` and its place in `TheBook`. Page by page with ‹ ›, as Release 1's book
  already does.
- [ ] **Step 4: Run them and see them pass,** then the whole frontend check.
- [ ] **Step 5: Commit** "Fix a page in one place: everyone on it, its questions and Add someone we missed".

---

### Task 11: Going back to our first version (screen 7)

**Files:**
- Modify: `core/history.py` (`in_force`, `SET_ASIDE`), `core/compile.py`, `rebuild_one.py`, `routers/changes.py`,
  `workbench_views.py` (`change_json` adds `setAside`), `workbench/MyChanges.tsx`
- Test: `test_history.py`, `test_compile.py`, `test_change_routes.py`, `test_rebuild_one.py`, `MyChanges.test.tsx`

**Interfaces:**
- Produces:
  - `history.in_force(changes) -> list[Change]`: the active lines after the newest active `restart`, by seq.
  - `history.set_aside(changes) -> set[int]`: the seqs of the active lines before it.
  - `SET_ASIDE = "That change was set aside when you went back to our first version. Undo that first."`, added
    to `REFUSALS`.
  - `answered`, `left_out` and the `made` ids of `POST /changes` read `in_force`. So does `compile_overlay`,
    which leaves `restart` and `page_checked` out of the overlay. `rebuild_one`'s `_made` pass reads `in_force`.
  - `POST /changes/{seq}/undo` on a set-aside line answers 400 with `SET_ASIDE`.

- [ ] **Step 1: Write the failing tests**

```python
def test_compile_after_a_restart_is_the_draft(draft, lines):
    assert compile_overlay(draft, lines + [restart(seq=9)], **KW) == compile_overlay(draft, [], **KW)

def test_undoing_the_restart_brings_every_line_back(draft, lines):
    undone = [*lines, restart(seq=9, undone=True)]
    assert compile_overlay(draft, undone, **KW) == compile_overlay(draft, lines, **KW)

def test_lines_after_a_restart_are_in_force():
    assert [c.seq for c in history.in_force([edit(1), restart(2), edit(3)])] == [3]

def test_a_set_aside_line_cannot_be_undone(client):
    post_change(client, "edit_person", EDIT); post_change(client, "restart", {})
    r = client.post(f"/api/books/{UID}/changes/1/undo", headers=HDR)
    assert r.status_code == 400 and r.json()["detail"] == history.SET_ASIDE

def test_a_person_only_a_set_aside_line_made_is_refused(client):         # Review Focus 2
    made = split_and_build(client)
    post_change(client, "restart", {}); wait_built(client)
    r = post_change(client, "edit_person", {"person": made, "fields": {"name": "Ada Moss"}})
    assert r.status_code == 400 and r.json()["detail"] == history.NOT_IN_TREE

def test_undoing_a_restart_with_later_lines_builds_all_and_marks_what_fails(client):   # Review Focus 1
    join_then_restart_then_conflicting_join(client)
    undo_restart(client); wait_built(client)
    lines = client.get(f"/api/books/{UID}/changes", headers=HDR).json()["changes"]
    assert all(l["failed"] or not l["undone"] for l in lines)   # nothing silently dropped
    assert client.get(f"/api/books/{UID}/workbench", headers=HDR).json()["build"]["builtThrough"] == latest(client)

def test_questions_open_again_after_a_restart(client):
    answer_one(client); post_change(client, "restart", {}); wait_built(client)
    assert client.get(f"/api/books/{UID}/workbench", headers=HDR).json()["more"]["done"] == 0
```

```tsx
it("offers Go back to our first version, with the spec's words", async () => {
  setMore(UID, true); renderChanges(LINES);
  expect(screen.getByRole("heading", { name: "Want to start again?" })).toBeInTheDocument();
  await user.click(screen.getByRole("button", { name: "Go back to our first version" }));
  await user.click(screen.getByRole("button", { name: "Go back" }));   // the confirm
  expect(lastPost()).toMatchObject({ kind: "restart", params: {} });
});
it("greys set-aside lines with no Undo", async () => {
  renderChanges(LINES_WITH_RESTART);
  expect(screen.getAllByText("Set aside when you went back to our first version.")).toHaveLength(2);
});
```

The confirm reads "Go back to our first version?", then "Your tree goes back to exactly how we first made it.
Your list of changes is kept, so you can bring them back.", with the buttons "Go back" and "Keep my changes". The
start-again box shows in More tools only.

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** `in_force` and `set_aside`, their readers, the undo refusal, and the My changes box and
  greying.
- [ ] **Step 4: Run them and see them pass,** then the whole suite, backend and frontend.
- [ ] **Step 5: Commit** "Go back to our first version, and bring the changes back with Undo".

---

### Task 12: Download (screen 8)

**Files:**
- Modify: `core/deliverables.py`, `routers/books.py`, `workbench/Download.tsx`, `api.ts` (`fileUrl(uid, what, who?)`)
- Test: `test_deliverables.py`, `test_book_routes.py`, `Download.test.tsx`

**Interfaces:**
- Produces:
  - `gedcom_text(book, *, title, today, who="everyone")`. With `who == "family"`, it leaves out every person in
    no family, and every family left with no member it holds (Review Focus 5).
  - `spreadsheet_csv(book, view, changes) -> str`. Its columns:
    "Name, Born, Birthplace, Died, Place of death, Father, Mother, Married to, Pages, In your tree". Rows are
    everyone in the tree ("Yes"), then everyone left out as only mentioned ("No, only mentioned") or by our
    team's review ("No, left out"), from the draft rows. People removed as not in the book are not in it (M8).
  - `full_text(book, title) -> str`. It starts with "{title}" and a blank line. Then, for each page in book order,
    "Page {p}" and the page's text, or "We could not read this page."
  - `decisions_csv(view, items, changes) -> str`. Its columns: "When, Question, Pages, What you decided". There
    is one row per whole-book question: the answer's label and its time; "No longer needed" when settled; "Not
    checked yet" when open. Then one row per change in force with no question: its label in "What you decided"
    and "" in "Question".
  - `first_version(book) -> str`: the stored `_draft/first-version.ged`.
  - Routes, each with the book check first and `Content-Disposition` naming the file:
    - `GET /files/gedcom?who=family|everyone` → `{slug}.ged`
    - `GET /files/spreadsheet` → `{slug}-people.csv`
    - `GET /files/text` → `{slug}-text.txt`
    - `GET /files/decisions` → `{slug}-decisions.csv`
    - `GET /files/first` → `{slug}-first-version.ged`
  - Every fixed word in every file passes `words.problems`.

- [ ] **Step 1: Write the failing tests**

```python
def test_only_people_in_a_family(book_with_a_lone_person):
    ged = deliverables.gedcom_text(BOOK, title=T, today=D, who="family")
    assert "Solo Pike" not in ged and "Oscar Fenwick" in ged
    assert every_family_pointer_resolves(ged)                     # Review Focus 5

def test_the_spreadsheet_keeps_only_mentioned_and_drops_not_in_the_book(client):
    leave_out(client, [MENTIONED]); leave_out(client, [INVENTED], why="not_in_book"); wait_built(client)
    rows = csv_rows(client.get(f"/api/books/{UID}/files/spreadsheet", headers=HDR).text)
    assert row_for(rows, MENTIONED)["In your tree"] == "No, only mentioned"
    assert row_for(rows, INVENTED) is None

def test_full_text_is_page_by_page(client):
    text = client.get(f"/api/books/{UID}/files/text", headers=HDR).text
    assert text.startswith("The Fenwick Family of Ohio\n\nPage 1\n") and "We could not read this page." in text

def test_decisions_list_every_question(client):
    rows = csv_rows(client.get(f"/api/books/{UID}/files/decisions", headers=HDR).text)
    assert {r["What you decided"] for r in rows} >= {"Not checked yet"}

def test_first_version_never_changes(client):
    before = client.get(f"/api/books/{UID}/files/first", headers=HDR).text
    make_a_join(client); wait_built(client)
    assert client.get(f"/api/books/{UID}/files/first", headers=HDR).text == before

def test_file_routes_answer_404_for_another_book(client):
    for what in ("spreadsheet", "text", "decisions", "first"):
        assert client.get(f"/api/books/{OTHER}/files/{what}", headers=HDR).status_code == 404
```

```tsx
it("shows one button, with other downloads and choices folded away", async () => {
  setMore(UID, true); renderDownload({ more: { total: 14, done: 3 } });
  expect(screen.getByText("You have checked 3 of 14 things. You can download now, and download again later. Your changes are kept.")).toBeInTheDocument();
  expect(screen.getByRole("link", { name: "Download my family tree" })).toHaveAttribute("href", fileUrl(UID, "gedcom", "everyone"));
  await user.click(screen.getByText("Other downloads"));
  expect(linkNames()).toEqual(expect.arrayContaining(["A spreadsheet of everyone in the book", "The book's full text",
    "A list of what you checked and what you decided", "Your tree exactly as we first made it"]));
  expectOwnerWords(document.body, { beginner: false });
});
it("remembers the choice and sends it", async () => {
  await user.click(screen.getByText("Choices")); await user.click(screen.getByLabelText("Only people in a family"));
  expect(screen.getByRole("link", { name: "Download my family tree" })).toHaveAttribute("href", fileUrl(UID, "gedcom", "family"));
});
```

- [ ] **Step 2: Run them and see them fail.**
- [ ] **Step 3: Implement** the files, the routes and the screen. The simple view's Download is unchanged except
  for "More tools ›" (Task 6).
- [ ] **Step 4: Run them and see them pass,** then the whole suite.
- [ ] **Step 5: Commit** "Download the spreadsheet, the full text, the decisions and the first version".

---

### Task 13: Read this page again (gated)

**Gate:** start only when the user gives the go on the model keys for the app box. Until then nothing of this
task is built, and no screen shows "Read this page again". When the gate opens, this task becomes the next commit
on the same PR if it is still open, else its own PR.

**Settled now, so the gate needs no new design:**
- **Limits:** 3 times a page and 50 times a book, counting every read, undone or not, by the owner or our team.
  - The refusals are "This page has been read again three times already. Tell us if it still looks wrong." and
    "This book has been read again 50 times already. Tell us if a page still looks wrong."
- **A read only adds.** The page's image is read again (the pipeline's OCR backend, then extraction's
  `run_page`), in a child process, as a build is.
  - Each person the new reading finds whose folded name is not already on the page becomes part of one `reread`
    line, `{page, people: [fields…]}`. It compiles to `adds`, as `add_person` does, with the label "You read page
    {p} again: we added {n} people." Its undo takes them all back.
  - People already on the page, and every fix made to them, are untouched. That is how "keeps every fix already
    made on the page" holds.
  - When the new text is longer, it is kept as the page's readable text (`_rereads/{scan}.txt`, which
    `current.page_text` prefers).
- **Where it shows:** "Read this page again" in `PageTools`, and "Read it again" on an `unread_page` card, both
  only when `workbench.canReread` is true. That is when the setting `REREAD_PAGES=on` and the model keys are
  present.
- **Isolation:** the model is asked only in the child process. The guard of Release 1's Task 1d that refuses a
  model client in `book2tree_app` gains one exception: the module `book2tree_app.reread_one`.

**Files:**
- Create: `reread_one.py`
- Modify: `core/history.py` (`reread`), `core/compile.py`, `core/current.py`, `routers/workbench.py`
  (`POST /pages/{scan}/read-again`), `settings.py`, `PageTools.tsx`, `QuestionCard.tsx`
- Test: `test_reread.py` (with a fake reader; no model is called in any test), `PageTools.test.tsx`

- [ ] **Step 1:** Write the tests for the limits, adds only, the fixes kept, undo, the button hidden when off,
  and 404 for another book.
- [ ] **Step 2:** Run them and see them fail.
- [ ] **Step 3:** Implement the task to the rules above.
- [ ] **Step 4:** Run them and see them pass, then the whole suite.
- [ ] **Step 5:** Commit "Read a page again, within three a page and 50 a book".

---

### Task 14: The doc, the whole suite and the PR

- [ ] **Step 1:** `app/README.md` gets a "More tools" section: the mode, the whole-book list and its kinds, the
  walk, going back to our first version, the files, and the gate on reading a page again. Mention
  `_whole-book.json` and `first-version.ged` where the Release 1 files are listed.
- [ ] **Step 2:** Run the whole suite. Every line must pass:
  - `app/py -m pytest app/backend/tests -q`
  - `app/py -m ruff check app/backend`
  - in `app/frontend`: `npx vitest run && npx tsc -b --noEmit && npm run build && npm run lint`
  - `git -C app/pipeline status --porcelain` prints nothing
- [ ] **Step 3:** Look at every screen on the made-up book, at 360 px and on a computer:
  - screen 1;
  - a walk through one card of each kind, with a skip and an undo;
  - My tree and Check this family;
  - a person's Something's wrong?;
  - a page's tools;
  - going back to our first version and bringing the changes back;
  - each download.
- [ ] **Step 4:** Grep the added lines for the book's names (Global Constraints); the count must be 0. Then:
  - check `git diff origin/main --stat` shows nothing outside `app/`;
  - push with `gh auth git-credential`;
  - open the PR, its body saying `Closes #N`, the checks run and the gate left;
  - never merge it.

## Done when

- An owner can switch to More tools and back. More tools has the three tabs with the open count, and screen 1.
- The whole book's questions come one at a time in M4's order: skips come back at the end, a "no" is never asked
  again, and a fix made elsewhere ends its question.
- All eleven kinds have their cards, in the owner's words, with "Not sure, skip".
- My tree shows a family with check marks, "This family has {n} things to check" and Check this family.
- A person has Edit, See page and Something's wrong? with seven choices, and a family's variant removes the
  family.
- A page lists everyone read from it with Edit, its questions with Fix, Add someone we missed and This page looks
  right.
- Going back to our first version works and is undone by Undo.
- The download has the four other files and the choice of who goes in the file.
- The beginner view is as Release 1 left it, except the "More tools ›" link.
- The whole suite passes, every screen works at 360 px, and the PR is open and not merged.
- Read this page again waits on its gate.
