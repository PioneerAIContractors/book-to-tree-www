# book2tree workbench: Release 1 Implementation Plan (the beginner version)

> **Public copy (24 December 2026).** The workbench plan as it stands, cleaned for this public repo: the customer
> and their book are not named, the people in its example tests are the made-up ones the built tests use, and
> folder paths, storage and server names are placeholders (`<app checkout>`, `<customer bucket>`). The design specs
> it cites are in `docs/specs/`, renamed the same way (a few names differ from this plan's). Release 1 is built on PR #2, and "As built" below says what changed on the way.
> Upload, payment and emails join the workbench at the four places in **"Where the site plan meets this one"**,
> near the end.

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans, in this session. No subagents: the
> user's standing rule is no Agent calls unless they ask for them. Steps use checkbox (`- [ ]`) syntax for tracking.

**Built in this repo, `book-to-tree-www`** (revision of 24 December 2026). The workbench is part of the book2tree.com
website, so it is built here, under `app/`, beside the coming-soon page. `book-to-tree`, the pipeline's repo, stays
the pipeline that reads the books: the app runs it at one pinned commit (D35) and changes nothing in it. The first
version of this plan was written for `book-to-tree` and built there before the work moved; "This revision", below,
says what moved and folds in what that first build found.

**Goal:** Our team reviews every site book first, the way every book is reviewed under the plan in force. The
owner then opens the reviewed tree from a private link and takes a beginner's look. The tabs are My tree, The book
and Download.
- **My tree** opens on "Your family tree is ready" and the question "Who are you looking for?". Search finds a
  person, with people of one name listed together.
- **A person** shows their facts, each with its page, the line from the book, and links to their parents, husband
  or wife and children. It has three buttons: "Fix a spelling or date", "Same person as…" and "Not part of the
  family". Under them is "Something else wrong? Tell us".
- **Quick questions:** a banner on a person offers at most three, only about that family. There are only two
  kinds, "Is this the same person?" and "Family, or only mentioned?".
- **The book** is for reading, one page at a time, with the people on each page.
- **Download** is one button, a tip and "Good to know".
- **How we put people together** is merge review's bucket screen for the owner, one link away. It shows each
  person made from two or more places in the book, with the line from each place, and "Move…" puts a place with
  anyone in the book or makes it a person of their own.

Every screen has "Find a person…" and "↶ Undo". Any change can be undone, in any order. Tell us sends a message
to our team, who make the fix through a team link to the same book. The owner sees each fix as "Our team fixed …"
and can undo it too. The download is the tree rebuilt with every change.

**What this plan does not build:**
- **The rest of book2tree.com** is its own plan (`plans/2026-12-22-book2tree-self-serve-site.md`, beside this one):
  accounts and sign-in, upload (spec screen 1, "Before you upload"), payment, the worker that reads whole books,
  emails, My books and the deletion sweep. The project lead's three parts of the website are upload, payment and
  download; this plan builds what the owner meets after payment, through the download, and needs none of the rest.
  When the site is built:
  - its run makes workbench books where this plan's ops script does;
  - its sign-in replaces the private link in the one function that checks who may open a book (D8);
  - its emails replace the team's hand-written replies to Tell us (D31).

  That plan was written on 22 December for an earlier design (owners checking the whole book, no review by our
  team) and must be redone before anyone builds it ("Where the site plan meets this one", at the end).
- **Our team's review** is the console's flow, in `book-to-tree`, and is not changed here. A book reaches the
  workbench only after that review has approved it (D6).
- **The coming-soon page** (`index.html`, `assets/`, `sample/`) is not changed, and GitHub Pages publishes nothing
  of the app (D36).
- **More tools**, the later release, is designed in `specs/2026-12-22-book2tree-workbench-design-full-tools.html`
  and is out of this plan ("Later releases", at the end).

**Architecture:** five pieces, all under `app/` in this repo. They share the pipeline's library and none of the
console's data.
1. `app/backend/src/book2tree_app/`: a FastAPI app (`book2tree_app.app:app`), served as its own process on a new box
   behind `app.book2tree.com`, with the workbench's library beside it (`book2tree_app.core`, `book2tree_app.checks`).
2. `book2tree_app.workbench_book` (`workbench_book` below): an ops script. It makes a workbench book from a book our
   team's review has approved. It copies the book into the workbench's own bucket, runs the owner's checks on the
   reviewed tree, and prints the owner's link and the team's link.
3. `app/frontend/`: the workbench's own Vite and React build.
4. The workbench's history. Every change, the owner's or our team's, is a line in a table. A child process:
   - compiles the reviewed overlay plus every line still in force into the overlay keys the console's tree review
     writes;
   - rebuilds the tree with the pipeline's own `tree_build.build`, asking no model.
5. The pipeline: `book-to-tree` at the commit named in `app/PIPELINE_COMMIT`, checked out into `app/pipeline/` and
   never committed here. The app runs in that checkout's own environment (D35).

Workbench books live in their own S3 bucket and their own Postgres database, so the console cannot list them and
the console's credentials cannot read them.

**Tech Stack:** Python 3.13 in the pinned pipeline's own environment: FastAPI, psycopg 3, boto3, python-dotenv,
pytest, moto and ruff are all the pipeline's dependencies already, and the app adds none. React 18, react-router 7,
Vite 6, vitest 5, TypeScript 5, ESLint, Node 22.

**Spec:** `specs/2026-12-22-book2tree-workbench-design.html` (beside this plan, in
`book2tree-workbench-plan/book2tree-workbench-plan/`, which stays out of git: D37), the beginner version of
23 December 2026, also at https://claude.ai/artifact/AN1YteAgiiAHPuAhW69L7a. Its screens and words win. From it
this plan builds:
- screens 2 to 8: Your tree is ready, a person, what the three buttons and Tell us open, a quick question, The
  book, Download, How we put people together (screen 1 is the site plan's);
- the six rules and the words table;
- "Where the full tools went": every row it keeps "in this version", except My books (the site plan's);
- "For the team building it": the review gate, which questions reach the owner, Tell us, every change saved.

The detailed version, `specs/2026-12-22-book2tree-workbench-design-detailed.html`, stays the technical reference for
how changes are stored and what each check looks for. Where this plan cites a spec section or decision by number, it
means the detailed version. Read both specs before Task 1. None of the three specs names a repo, a path or a host,
so the move changed none of them.

**For the project lead to confirm (the spec's flag):** our review is a change from the first brief, which skipped
it for site books. It adds a reviewer's and a lead's time to every site book, and the time a book waits for review.
The price ($120 per 1,000 pages, rounded up to the whole dollar) and the time to a finished tree need confirming.
Nothing this plan builds depends on the answer.


---

## This revision (24 December 2026): built in this repo, with the first build's fixes

**What this repo is.** `book-to-tree-www` (`PioneerAIContractors/book-to-tree-www`, **public**) is
https://book2tree.com: a static coming-soon page (`index.html`, `assets/site.css`, self-hosted fonts in
`assets/fonts/`, a sample book in `sample/`), served by GitHub Pages through Jekyll from `main`, with no build step
(`README.md`, `BRIEF.md`). The project lead made the workbench part of the website, so it is built here. GitHub
Pages serves static files only, so the app runs on its own box at `app.book2tree.com`, and book2tree.com stays on
Pages.

**What moved, and why.**

| first version (in `book-to-tree`) | this revision (in this repo) | why |
|---|---|---|
| `backend/api/customer/` | `app/backend/src/book2tree_app/` | the app's own package. A package named `api` would clash with the pipeline's `api` package, which the app imports for page images |
| `backend/src/book_to_tree/customer/` and `…/checks/` | `book2tree_app/core/` and `book2tree_app/checks/` | nothing is added to the pipeline |
| Task 4a changed the pipeline: `export/stored_tree_ged.py`, `serialize(head_note=)`, `run_publish.write_ged` | `book2tree_app/core/ged.py` calls the pipeline's own functions in the publish job's order, and inserts the note itself | the pipeline and its publish job stay untouched |
| `scripts/90_db_init.py --dir --url-env` | `book2tree_app/db_init.py` | the pipeline's script stays untouched |
| `scripts/92_workbench_book.py` | `python -m book2tree_app.workbench_book` | |
| `frontend/src/customer/`, a second Vite build, the console's `ApiError` and `lib/types` | `app/frontend/`, its own Vite project, its own `ApiError` and types | the console's frontend is in the other repo |
| `deploy/deploy.sh` gaining `DEPLOY_FRONTEND_APP` and a customer migration block | `app/deploy/deploy.sh`, the app's own | the console's deploy is not touched |
| `docs/customer/workbench.md` and a CLAUDE.md index row | `app/README.md`, pointed to from this repo's `README.md` and `BRIEF.md` | this repo has no CLAUDE.md |
| `book-to-tree`'s gates: `make test-all`, `make regress-map`, `make regress-check`, and its dead-code, `.env.example`, CLAUDE.md-index and model-facing guards | the app's own: pytest, ruff, vitest, tsc and ESLint, the guards of Tasks 1a, 1b, 1d and 9, and CI | those gates belong to the pipeline's repo |
| a dedicated checkout whose `backend/.env` held the workbench's settings (the old D4) | `app/backend/.env`, loaded by the app; the pipeline loads no `.env` | D4 |
| tests built on lines and names from the first customer's book | made-up people and lines | this repo is public (D37) |

**What the first build found.** Tasks 1 to 9 were built in `book-to-tree` on 23–24 December (25 commits), then
removed when the work moved. The code is kept in a local bundle,
`removed-code-feat-book2tree-workbench.bundle` (branch
`feat/book2tree-workbench`, head `5bfa3ac12`, on top of `book-to-tree` commit `0845a1f8c`). Each fix is now in the
task it belongs to:

| # | what went wrong | the fix, now in this plan | where |
|---|---|---|---|
| F1 | "No, two people" and "Family, keep them" ask for no build but still move `edits`, so a current book read as behind for ever: "Updating your tree…" and polling without end | `BuildQueue.unchanged(uid)`: a book built through the line before is marked built through this one; a book already behind gets one more build | D21, Tasks 3b and 6c |
| F2 | stage 49's place answers (`OUTPUT_DIR/<book>/places-standardized.csv`) were not copied. The approved version's digest covers them, so every book was refused as not the approved version | `draft.book_files(dir)` names them, and `make` copies them with the CSVs, before the review is asked. Its cleanup and `remove` delete them too, and the tests now say so | D6, D15, D18 and Task 5 |
| F3 | page labels taken from the console (`data.page_title` through `guest.guest_scans`, "Page 47") made "on page Page 47" | `labels.page_label(scan)`: the bare number (`book_to_tree.page_number`), or the scan itself when it holds no number | D38, Tasks 2b, 5, 6a and 6b |
| F4 | moving `serialize` behind `ged_text` hid the publish job's `.ged` from the pipeline's review-first guard | does not arise: nothing in the pipeline changes | Task 4a |
| F5 | the owner's dates and the file's note each typed out the month names | both read `book_to_tree.months` (`MONTH_ABBRS`, `MONTH_FORMS`) through `words.MONTH_NAMES` | Tasks 2b and 4b |
| F6 | a search that failed read as "No one in your book matches …" | Find a person, Move… and Add a place say "Something went wrong. Please try again." (`role="alert"`) | Tasks 7a and 8e |
| F7 | a developer could not open a local book: `make` asks a review store a laptop does not have | `book2tree_app.dev_serve` opens every local book from a fixed link, with local storage and the memory store only | Task 9 |
| F8 | `title_slug` keeps the title's case | the test asserts its real output (`The-Fenwick-Family-History.ged`) | Task 4b |

**What this revision checked** (24 December, on `book-to-tree` at `9056167c4`, five commits past the first build's
base, none of them touching a file this plan uses):
- every pipeline function and constant this plan names exists there;
- an editable install of a pinned copy, into a separate project, imports every pipeline module the first build used
  (`review.*`, `export.*`, `dedup.*`, `storage`, `ocr.render`, `months`, `page_number`,
  `extract_catch_all.role_person_filter`, `batch.*`, and the console's `api.data`, `api.guest`, `api.store` and
  `api.routers.books`), with `config.PROJECT_ROOT` at the copy;
- with `PYTHON_DOTENV_DISABLED=1`, the pipeline loads no `.env` and takes `S3_BUCKET` from the app's environment;
- the pipeline's `scripts/run_publish.py` loads by path from `config.SCRIPTS_DIR`, once the module is put in
  `sys.modules` before it runs (its dataclasses need that).

**Porting the first build.** A part may port the first build's code and tests for that part, moved to this layout
and changed as this revision says, instead of writing them fresh. The tests still run red first here (nothing
exists yet), then green. To read the first build without touching the shared `book-to-tree` checkout:

```bash
FB=<your scratchpad>/first-build
git clone -q --shared --no-checkout <your book-to-tree checkout> "$FB"
git -C "$FB" fetch -q <the plan folder>/removed-code-feat-book2tree-workbench.bundle \
  feat/book2tree-workbench:first-build
git -C "$FB" show first-build:backend/api/customer/builds.py
```

**As built (24 December 2026), where it differs from the text below.** Tasks 1–9 are on `feat/workbench-r1`, one
commit per part (issue #1). The differences, each small:
- **Shared test helpers** live in `tests/books.py` (a module), not in `conftest.py`, so tests import them by name.
- **Made-up people.** The first build's tests used the real book's people; every name and page was replaced with
  made-up ones (the Fenwicks, the Hollises, the Pells; governors Abbott, Barlow and Crane), and the made-up book is
  "The Fenwick Family History", because "record" is on the never-shown list.
- **`to_check.article(name)`** gives "An Oscar Fenwick…", and `current.is_workbench_book` is the draft check
  `deliverables` and `dev_serve` share.
- **Task 2a measured 921** `printed_twice` pairs (76 `numbered_under`), outside 636–776; see the Done-when row.
- **Task 6a** asks the console's book list nowhere, instead of a `cache_forget` retry (the Task 6a text says so).
- **Tasks 7–8, the frontend,** were ported from the first build's own commits, part by part, into a standalone
  project; its failed-search fix (F6) is its own commit after 8e, and My tree's search was moved onto `NoMatch` then.
- **Task 9's `deploy.sh`** restarts the API and passes its health check *before* it swaps `dist.new` in, so a
  failed start never publishes the new page. The unit uses `Restart=on-failure`, `MemoryMax=3G` and the console's
  start limits.
- **The PR** is #2 (24 December), not merged. **The rollout was taken out of the plan** the same day (see
  Standing gates); the database and the server checkout made for it were removed again.
- **The screens checked against the spec (24 December).** A walk-through on a local book (`dev_serve`), each
  screen beside the spec's mockups, gave three commits on the PR:
  - *Quotes* (`adecc24`): a scan named for its image (`0006.jpg`) found no text (`0006.txt`), so real books quoted
    nothing and the draft's page-text questions were dropped; text is now found by page number. A line no longer
    repeats "page N". A quote marks the name as printed (whole, else its first word), as the mockups do, so a
    fixed name still finds its line.
  - *Local builds* (`684c899`): on the memory store the child process saw an empty store, so no change built on a
    laptop. The memory store builds in the API's thread (`builds.in_process`), and `dev_serve` rebuilds from the
    draft a book whose files kept changes a restart forgot (`forgotten_builds`). A local book needs its
    `merge-audit.csv`, or joins, Together and Move change nothing.
  - *Restyle* (`07f33b2`): the spec's tokens, buttons, chips, paper quotes, banner, dialogs (with their button's
    label), one-column Fix, and Together's list in its own scroll box. An empty quote draws no paper.
  - Then the three gaps left: each entry quotes its own place on its page, marked once (`b9e60d6`); Married takes
    the page that pairs the couple when the book gives no marriage (`c7021f7`); Fix shows the line of the fact
    whose box is in focus, its date and place marked as printed (`63d82be`).
- **Phones, tablets and feel (24 December).** Every screen works from a phone (~360 px) up (see Width). On the PR:
  - *Tablets and phones* (`389fabf`): a three-row bar on a phone, one column everywhere, full-screen dialogs with
    their buttons at the foot, Move under its own card below 1024 px, 40 px touch targets, hover styles behind
    `@media (hover: hover)`, and a tap that darkens the button briefly. "Click a name" became "Choose a name".
  - *Dialogs* (`9e5e6bd`): focus taken, held on Tab and given back; the page behind locked; Escape from anywhere;
    `useKeys` waits while a dialog is open.
  - *"Updating your tree…" in sight* (`5afaf0a`): bar, team strip and status line sticky together (`.cw-top`); on a
    phone the line floats at the foot. It sits in a `role="status"` region that is always there.
  - *Busy buttons* (`2ffb808`): `useSending` keeps the second-tap guard and marks the row `aria-busy`; the
    buttons dim after 0.25 s.
  - *Smaller gaps*: an address for a page the book lacks opens the first page and says so, and a printed number
    opens its page (`d4573fb`); "No one else in your book matches" when the only match is the person left out
    (`653156e`); the team's tools fit a phone and have a Close (`e17544b`); the browser's tab names the person or
    page, then the book (`88eec2e`, `useScreenName`).
  - *Back* (`72c2502`, `useScrollMemory`): Back returns to the place on the page, kept per history entry in
    sessionStorage, waiting for a page still loading; a scroll or tap stops it.
- **Behind the screens (24 December).** The backend does the screens' work, not placeholders. On the PR:
  - *Search* (`fae1247`, `finding.py`): spelling slips within 1 or 2 letters by length, first name with surname,
    years, places and page numbers, ranked best first.
  - *Team inbox* (`c7465e3`): `GET /messages` and `POST /messages/{id}/answered` (team only); the team's Messages
    page; the count on the team strip; the owner reads the answers in My changes.
  - *Mentions* (`684cf8e`): the anchor climbs from a husband, wife or their parent to the person of the numbered
    entry, so the question no longer goes to the wife's mother; plural offices count.
  - *Made-up book* (`76b8478`, `dev_book`): "The Fenwick Family of Ohio", invented, written as the pipeline leaves
    a book and merged and built by the pipeline itself; `dev_serve` opens it under `dev-title.txt`.
  - *Book numbers after the merge* (`be364ea`, `book_numbers.as_printed`): a joined entry kept its list line's
    place, so the Task 2a readings took it as printed there. `make_draft` now gives them every row in the place
    extraction read it (`extracted.csv`), a joined entry where its entry is printed (`overlay.effective_remap`).
  - *County names* (`e72d123`): a name followed by Co., County, Twp. or Township is passed over when a quote finds
    a person's place (`_as_a_name` on the server, `PLACE_AFTER` in `Quote.tsx`), unless it is the only one.

---

## How today's code fits (read once)

**This repo** (public; GitHub Pages serves its root at https://book2tree.com):

| piece | where | what this plan does with it |
|---|---|---|
| the coming-soon page | `index.html`, `assets/site.css`, `assets/fonts.css`, `assets/sample.js`, `assets/social-card.png`, `assets/fonts/` (self-hosted woff2 with their OFL licenses), `favicon.svg`, `sample/` (a real book processed end to end), `CNAME` (keeps the domain) | untouched. The app copies the page's colour tokens, held equal by a test (Task 7a), and its fonts are the page's own files in `assets/fonts/` |
| publishing | GitHub Pages builds `main` / `(root)` with Jekyll on every push. Jekyll skips folders that start with `_` or `.` and what `_config.yml` excludes (today `BRIEF.md`, `README.md`, `DESIGN.md`, `CLAUDE.md`); everything else is published. Pages also checks out submodules, and can read public ones only | `_config.yml` excludes `app/` and `book2tree-workbench-plan/` (D36). The app uses no submodule (D35) |
| internal notes | `BRIEF.md` (what the page says and why: audience, look, privacy, hosting), `README.md` (preview and publish), `_src/` (the scripts for the art and the fonts) | `README.md` and `BRIEF.md` each gain a short paragraph pointing to `app/README.md` (Task 9) |
| the plan and specs | `book2tree-workbench-plan/book2tree-workbench-plan/` (`plans/`, `specs/`, the screen images), untracked | stay out of git: `.gitignore` names the folder (D37) |

**The pipeline** (`book-to-tree`, private), at `app/PIPELINE_COMMIT`, checked out into `app/pipeline/` (D35). Its code
is under `app/pipeline/backend/` (`src/book_to_tree/…`, `api/…`, `scripts/…`, `tests/…`), its docs under
`app/pipeline/docs/`, and its rules in `app/pipeline/CLAUDE.md`. "The console" in this plan means its review console.
Nothing in it is changed.

| piece | where | what this plan does with it |
|---|---|---|
| a reviewed book | `EXTRACTED_DIR/<book>/`: `extracted.csv`, `extracted-merged.csv`, `merge-audit.csv`, `review-overlay.json` (with `mergeReview` and `treeReview`), the tree stored with the book (`review/tree_build.py::stored`, since #1538); `OCR_OUTPUT_DIR/<book>/` (the readable text); `IMAGES_DIR/<book>/` | copied, whole, into the workbench's bucket; the copy is the draft |
| the upload gate | `review/upload_gate.py`: `book_overlay(dir)` (strict), `approval_refusals(ov, *, same_person)` (a reviewer and a lead, two people, approved merge review; a lead who is not the merge reviewer approved tree review), `hold_refusal(batch.machine_hold.read(dir))`, `tree_version(dir, built)`, `approved_version(ov)`, `version_refusals(approved, current)` (the stored tree is the approved digest). `scripts/run_publish.py::_same_person` hands in `api.store.same_person` | the workbench asks the same rules before a book is made. It skips only the FamilySearch ledger, since nothing is uploaded |
| storage keys | `storage/keys.py::key_for(path)` (a `DATA_DIR` path → its S3 key); the facade's `list_keys`, `delete_prefix`, `exists` | the copy script maps paths to keys with it, so both buckets use the pipeline's own layout |
| the review overlay | `review/overlay.py`: `load`, `save`, `overlay_path`, `empty`, `people_csv`, `effective_remap(extracted_dir)` (record id → person id), `person_records(remap, person)`. The keys a tree is built from: `entries` (`{id: {"edits": {column: value}, "deleted": bool}}`, applied by `apply_to_rows`), `adds` (`[{"addId", "id", …columns}]`, `added_as_rows`), `merges` (`[{"mergeId", "member_ids"}]`, `forced_merges`), `unmerges` (`{person id: [record ids]}`), `regroups` (`{record id: group key}`: the absolute partition merge review's bucket screen writes through `api/review_state/merges.py::save_bucket`, which also takes those records out of `merges` and `unmerges` (`_evict_legacy`); `_clustering` lets it win over both for every record it names), `droppedMarriages` (`dropped_marriages`), `treeExcludes` (`tree_excludes`; each record needs a non-empty `by`) | the history compiles into exactly these keys; nothing in `overlay.py` changes |
| the tree build | `review/tree_build.py`: `build(extracted_dir)` (asks no model inside `export.gedcom.without_a_model()`), `store`, `stored`, `read`, `path`; `TreeBuild.rows` lives in memory only. `export/tree_source.py::tree_rows(csv_path)` applies the overlay: a join or split is re-derived through the merge's own collapse, then picks, dropped marriages, edits and deletes, then left-out people | rebuilds the tree after each change. `stored` and `read` return the last stored tree with no staleness check, so reads keep working while a rebuild runs. Measured on a book of 10,938 people: build 2.86 s, store 1.34 s; one console splice 8.4 s at a 333 MB peak; the slowest tree-review build 272.5 s (`docs/console/tree-review-build.md`, `docs/console/tree-review.md`) |
| the merge's ids | `dedup/pipeline.py::merge_records`, `merge_record_ids`, `MERGE_AUDIT_FILENAME = "merge-audit.csv"` | the entries a person is made from are read the merge's way (the pipeline's CLAUDE.md: a reused printed id is read the merge's way, everywhere) |
| the role filter | `extract_catch_all/role_person_filter.py`: its audit `AUDIT_FILENAME = "_role-persons.csv"` beside the book's CSVs, with `action` (`ACTION_TAGGED`, `ACTION_KEPT`) and `id` columns (`docs/pipeline/role-filter.md`) | a row the filter matched but kept is one trigger of the only-mentioned question |
| a family tree file from a stored tree | `scripts/run_publish.py::write_ged`: `gedcom.with_standard_places(…, place_standardize.standard_place_names(book))`, then `gedcom.serialize(…, source_title=title, source_author=citations.author_text(authors))`, then the warnings of `gedcom.validate_gedcom`. `place_standardize.audit_path(book)` is `OUTPUT_DIR/<book>/places-standardized.csv`, stage 49's answers, which the approved version's digest covers | the app's `core/ged.py` calls the same functions in the same order and adds its note; a test holds its text equal to `write_ged`'s (Task 4a). The place answers are copied with the book (F2) |
| page numbers and images | `book_to_tree/page_number.py::page_number(scan)`; `api/guest.py::guest_scans(dir)` (every scan in page order, each titled "Page N" by `api/data.py::page_title`); `api/data.py::page_image_variant_path`, `page_image_url`; `api/routers/books.py::get_page_image`: after its auth check, a 302 to a short-lived presigned URL on S3, `FileResponse` locally | a page's label is its bare number (D38, F3), and `guest_scans` gives only the scans' order. Images reuse the console's helpers, after the workbench's own book check |
| page text | `ocr/render.py` (`readable_lines`), `config.ocr_readable_dir(book)` | read by The book and by every quote |
| settings | `config.py` loads the first `.env` found walking up from `config.py` (`find_dotenv`), with `override=True`, unless `PYTHON_DOTENV_DISABLED` is on (then `DOTENV_PATH` is `""`). `PROJECT_ROOT` is three folders above `config.py`. `DATA_DIR` is `PROJECT_ROOT/data` unless `BOOK_TO_TREE_DATA_DIR` is set, which also forces local storage. `SCRIPTS_DIR` is `PROJECT_ROOT/scripts`. `S3_BUCKET`, `STORAGE_BACKEND`. `database_url()` reads `DATABASE_URL`, and only console modules call it (`session_store`, `locks`, `login_store_db`, `review_store_db`, `review_hours`, `batch/db.py`) | the app switches the pipeline's `.env` loading off and loads its own `app/backend/.env` first (D4). Local runs set `BOOK_TO_TREE_DATA_DIR=app/backend/data-dev`, so nothing is written inside `app/pipeline/` |
| deploy | the console's `deploy/deploy.sh`: `npm run build -- --outDir dist.new`, then checks `dist.new/index.html` and swaps it to `dist` | not used. `app/deploy/deploy.sh` is the app's own, on the same pattern (Task 9) |

---

## Global Constraints

- **Words on screen are the owner's, not ours** (the spec's words table, held by D29's check). Use:
  - "Is this the same person?", "Yes, same person", "No, two people", "Not sure, skip"
  - "Same person as…", "become part of"
  - "Not part of the family", "leave out"
  - "Family, or only mentioned?", "Only mentioned"
  - "Quick questions"
  - "Tell us"
  - "Checked by our team"
  - "Put into families"
  - "Your family tree file"
  - "The page"
  - "Shows up twice", "listed twice"
  - "Worked out, not printed", for a link the pipeline worked out
  - "Updating your tree…"

  Nothing an owner reads (a screen, a question, a change's sentence, a refusal, the downloaded file's note) holds a
  word from `never_shown.json` (D29): merge, duplicate, join, delete, warning, things to check, ticket, merge
  review, verdict, GEDCOM, export, scan, OCR, printed twice, role filter, record, inferred and the rest. Pronouns
  and relation words follow the person's recorded sex, with "they", "child", "parent" and "married to" when it is
  not known. Counters are digits, as the spec writes them ("2 quick questions", "Question 1 of 2", "2 people
  called Oscar Fenwick"). Inside a sentence, numbers one to ten are words ("Page 262 mentions three presidents").
- **The owner's work stays theirs:** nothing changed in the workbench reaches the console, our corpus, a
  publish job or a model's training. Removing a workbench book deletes its copy, its history and its messages at
  once (D15).
- **The download tip, verbatim:** "**Tip:** open it in a new, empty tree first. Look it over before you add it to
  a tree you already keep."
- **Look:** the public site's tokens, from this repo's `assets/site.css`:
  - `--cream #faf5ea`, `--cream-2 #f4eddf`, `--card #fffdf8`;
  - `--sage-wash #eef2e6`, `--sage-pale #e1e9d6`, `--sage #8fa984`, `--sage-ink #46603f`;
  - `--terra #a5482a`, `--terra-dark #8c3b21`, `--terra-wash #f8ebe2`;
  - `--highlight #d3e3a6`, `--ink #2b2620`, `--soft #4e463c`, `--rule #e6ddcc`.

  Fraunces 600 for headings and Nunito Sans 400/700 for text, from the page's own files in `assets/fonts/` (latin and
  latin-ext). One light theme. A name in a quote is marked green (`--highlight`). A test holds all 14 tokens equal to
  `assets/site.css` (Task 7a).
- **Width:** every screen works from a phone (360 px) up: on a tablet the panels narrow, on a phone they stack and a
  dialog fills the screen. *(24 December, the owner's call; this was "desktop first, from 1024 px", with "Please open
  this on a computer" below. Owners get their link by email and many open it first on a phone or tablet.)*
- **Keys, never needed** (every one has a button): `/` Find a person, `Z` undo the newest change. On a question:
  `Y` the first answer, `N` the second, `S` skip. No key acts while focus is in an input.
- **Models:** every check in this plan is code. No model is asked anything: the rebuild runs inside
  `gedcom.without_a_model()`, and Task 1d's guard fails any import of a model client in `book2tree_app`.
- **Isolation:** workbench data never enters the internal bucket or the console's database, and
  console routes are never mounted in the app. The only process that reads the internal bucket is
  `workbench_book make`, through a named ops profile, and it only reads. Nothing the app runs writes inside
  `app/pipeline/`: tests use `tmp_path`, and local runs set `BOOK_TO_TREE_DATA_DIR=app/backend/data-dev`.
- **Layers:** `book2tree_app.core` and `book2tree_app.checks` are the library. They import the pipeline, the standard
  library and each other, never the app's web modules or the console's `api` package; a function there that needs a
  store method or `api.store.same_person` takes it as a parameter. The console's `api` package is used only through
  `api.data`, `api.guest`, `api.store` and `api.routers.books`, each imported by its full name
  (`from api.data import page_image_url`, never `from api import data`). Task 1d adds the guards.
- **The pipeline is pinned:** the app runs on `book-to-tree` at the commit in `app/PIPELINE_COMMIT`, checked out into
  `app/pipeline/` by `app/scripts/get_pipeline.sh` (D35). Never edit a file under `app/pipeline/`. Moving the pin is a
  commit of its own, with the whole suite green on the new commit.
- **This repo is public (D37):**
  - no secret, key, token, password, `.env`, customer data or page of a real book goes into it;
  - tests use made-up people, pages and lines (the Fenwicks, the Pells, the Hollises and the others below); a test
    built on a real book's case keeps the case's shape with invented names;
  - commit messages, the issue and the PR are public too: they name no customer and no book, and give no price and
    no internal host.
- **Python:** from the repo root, with the pinned pipeline's interpreter: `app/py -m pytest app/backend/tests …` and
  `app/py -m ruff check app/backend`. Never `-p no:logging`; never `--basetemp`.
- **Frontend:** in `app/frontend/`, with Node 22 on `PATH`:
  `export PATH="$HOME/.nvm/versions/node/v22.23.2/bin:$PATH"`.
- **Commits:** commit after every part (each task's parts end in their own commit); each message ends with the
  session's attribution line.
- **The PR:** the workbench is one issue and one PR in this repo, on its own branch off `origin/main`, in a worktree.
  - The PR body says `Closes #N`.
  - Before `gh pr create`, the whole suite runs green (Task 9).
  - Never merge it. Merging rebuilds book2tree.com from `main`, and D36 keeps the app off it.

## Decisions (settled; none is open)

D9, D10, D11, D24, D28 and D30 belonged to the full-tools version and are retired: their work went to our team's
review or to More tools. Their numbers are not reused.

| # | decision | why |
|---|---|---|
| D1 | The workbench is one issue and one PR. Each part of a task is one commit, so the history reads part by part. | The user's rules: one PR per issue, never stacked. A screen with no route and a route with no store are half a feature, so the pieces land together. |
| D2 | The workbench's code lives in `app/` in this repo. Its API is the package `book2tree_app` (`app/backend/src/book2tree_app/`), served on its own (`uvicorn book2tree_app.app:app --port 8100`). It never includes a console router. | The project lead put the workbench inside the website, and this repo is the website's. `app/` keeps it apart from the static page, which Pages keeps publishing as it is (D36). The package is not called `api`, which would clash with the pipeline's own `api` package. The site plan adds its routes to this same app. |
| D3 | Workbench data lives in its own bucket (set by `S3_BUCKET`), and its own Postgres database (set by `CUSTOMER_DATABASE_URL`). At startup each customer process refuses three things: the internal bucket; a set `DATABASE_URL`; and a database that holds the console's `books` table. | The console lists every book directory in its bucket, and the spec promises "only you". With separate credentials, a bug in the console cannot read an owner's book. With no `DATABASE_URL`, the console modules the customer code imports for reads take their no-database paths, which the console already supports. |
| D4 | The app's settings are `app/backend/.env` (on a box, written from `app/backend/.env.example`). `book2tree_app/__init__.py` loads it and sets `PYTHON_DOTENV_DISABLED=1` before anything imports the pipeline, and refuses to load after the pipeline's `config`. The app refuses to start when `config.DOTENV_PATH` is not empty. | The pipeline's `config.py` loads the first `.env` it finds walking up from itself, with `override=True`, so a stray file in `app/pipeline/backend/` or above it would silently win over the app's settings: the internal bucket, `DATABASE_URL`. Probed on 24 December: with the switch on, `DOTENV_PATH` is empty and `S3_BUCKET` is the app's. |
| D5 | `app.book2tree.com` runs on its own box, from a checkout of this repo (`<app checkout>` below). Caddy serves `app/frontend/dist/` and proxies `/api/*` to `127.0.0.1:8100` on the same origin. `workbench_book` is run by hand on the processor box, from its own checkout of this repo at the same path. | The www site is GitHub Pages and cannot host the app. Same origin means no CORS and a cookie session. The app box rebuilds trees (D21): one splice peaked at 333 MB on a book of 10,938 people, and the first customer's book is 2.4 times its size. The processor box holds the ops profile that may read the internal bucket. |
| D6 | **A workbench book is made only from a book our team's review has approved.** `workbench_book make` copies the book's `EXTRACTED_DIR` prefix and its place answers (`draft.book_files`: stage 49's `OUTPUT_DIR/<book>/places-standardized.csv`) from the internal bucket into the customer bucket with server-side `copy_object`, under the same directory name, and asks the upload gate's rules of the copy (`draft.review_refusals`): a reviewer and a lead, two people, approved its merge review; a lead who is not the merge reviewer approved its tree review; it is not held; and the stored tree is the approved version. It skips only the FamilySearch ledger. Any refusal deletes the copy and names every reason. Only then are `OCR_OUTPUT_DIR` and `IMAGES_DIR` copied, the owner's checks run on the reviewed tree, and the links printed. The source is never written. | The spec: "Our review comes first … Instead of publishing to FamilySearch, the reviewed tree goes to the owner." The publish job's own rules are the definition of "reviewed", so the two cannot drift. The approved version's digest covers the place answers, so a copy without them is refused as not the approved version (F2). Copying the small prefix first means a book that fails the gate costs no image copy. A copy keeps the owner's history away from the console's overlay for the same book. |
| D7 | URLs carry a random `uid` (`uuid4().hex`) and a person's id; the directory name never leaves the server. | The directory name is the book's name in our corpus; nothing in a URL should say which book it is. The spec's addresses show the book's and the person's names; D7 keeps ids instead. |
| D8 | A book opens from its private link, `https://app.book2tree.com/open#<key>`.<br>• The key (`secrets.token_urlsafe(32)`) sits in the URL's fragment, so it never reaches a server log or a `Referer`. The page posts it to `/api/open`, which keeps only its SHA-256.<br>• Opening starts a 30-day session for that one book, in an `HttpOnly`, `Secure`, `SameSite=Lax` cookie named `b2t_session`.<br>• A new link (`workbench_book link`) ends the old one and every session it opened.<br>• Every non-GET request must carry `X-Book2tree: 1`. | No accounts to build for the first owners. One function, `deps.owned_book`, decides who may open a book, so the site's sign-in replaces only it. The custom header forces a CORS preflight, which stops cross-site writes. |
| D12 | The download is one family tree file, written from the current stored tree. People left out (`leave_out`) are already absent from it, because the compile writes them to `treeExcludes`. | The spec's screen 7: one button, and "Your changes are in it". Other files and choices are in More tools. |
| D13 | The family tree file is built on each request and not stored. | One serialize takes seconds, and the owner downloads rarely. |
| D14 | Page images use the console's pattern. After the book check the route answers a 302 to a presigned URL (15 minutes, `Cache-Control: no-store` on the redirect); locally it serves the file. Nothing is public, and no URL is minted before the book check. | It is the reviewed path, and a small app box does not carry every 1 MB scan. A leaked URL exposes one page for at most 15 minutes, the same as the console. |
| D15 | `workbench_book remove` deletes the book's copy in the customer bucket (its three prefixes and `draft.book_files`), then its row. Its changes, messages and sessions go with the row (`ON DELETE CASCADE`). | The owner's book must not outlive its use, and nothing of it may be left behind. |
| D16 | Workbench screens are a React app of their own in `app/frontend/`, with its own `ApiError` and types. Nothing is imported from the console's frontend. Each tool is rebuilt on the customer API with the console screen it comes from as the model (read in `app/pipeline/frontend/`); Tasks 7 and 8 name the screen, part by part. | The console's frontend lives in the other repo, and its screens are bound to its `AppStore`, to roles and to verdicts. |
| D17 | **Two kinds of question reach the owner, and only on a family they open.** The kinds, strongest first: `printed_twice`, `numbered_under`, `over_the_page` (the book's own numbers, Task 2a), `only_mentioned` (Task 2b), `same_name_nearby`. Within a kind the bigger effect comes first (`size`), then the key. A person's page shows the open questions that name the person or anyone in their families (their parents, husbands or wives, children, and their parents' other children), at most `FAMILY_MAX = 3`, strongest first. There is no list of questions for the whole book. "Not sure, skip" writes nothing, so a skipped question is asked again next time. `workbench_book make` prints the count of every kind, zeros included, and every question, one line each, for the team to read before the owner's link is sent. | The spec: "Only two kinds ever reach the owner … A question shows only on the page of a family it names, at most three a family, strongest first, and never as a list." The owner never sees a table of kinds, so the count of each kind is printed where the team reads it: zero is a real finding. Two people with one name is the weakest reason to think they are one, so it comes last. |
| D18 | `make` refuses a source without `extracted-merged.csv`, `merge-audit.csv` or a stored tree, and a source the review gate refuses (D6), naming what is missing. A failure after the copy starts deletes the copy, the place answers included, and adds no book. | The workbench must open on a tree our team approved, and nobody may be handed a link to a half-made book. |
| D19 | Execution is in this session (executing-plans), task by task, with no subagents. | The user's standing rule. |
| D20 | Every change is one line in `customer_changes`: who made it (`owner` or `team`), its kind, parameters, a label in the owner's words, its page, the question it answers, when it was made, when it was undone, and the ids it made. The tree is never edited directly. A child process starts from the draft's overlay (`_draft/review-overlay.json`, copied from the reviewed book and never altered) and adds every line in force, writing the keys the console writes (`entries`, `adds`, `regroups`, `droppedMarriages`, `treeExcludes`, and taking out of `merges` and `unmerges` every entry a written group now holds, as merge review's bucket screen does) to the book's `review-overlay.json`. It then builds the tree with `tree_build.build` inside `without_a_model()` and stores it. | One rule for an edit, a join, a split and a move, for our reviewers, our team's fixes and the owner. A join, a split and a move are written as the bucket screen writes them (D34), so they hold over our team's own regroups, and they go through the merge's own collapse, which the pipeline's CLAUDE.md makes the one reader of a reused printed id. Undo of any line is a compile without it. |
| D21 | Builds run on the app box, one at a time, in a child process (`python -m book2tree_app.rebuild_one --uid …`, with the API's own interpreter, `sys.executable`) started from a thread in the API.<br>• Requests for one book are coalesced: a build takes every line in force when it starts and records `built_seq` (the newest line it took) and `built_edits`. The book's `edits` counter moves on every change, every undo and every failed line, because an undo adds no line; if it moved meanwhile, one more build follows.<br>• A line that changes nothing in the tree (`not_same` and `answer`) still moves `edits`. `BuildQueue.unchanged(uid)` marks a book that was built through the line before it as built through this one, with no build, and gives a book already behind one more build, which takes the line in (F1).<br>• On API start, every book whose `built_edits` is below its `edits` is queued again.<br>• Reads serve the last stored tree. Each workbench response carries `{building, builtThrough, latest}` (`built_edits` and `edits`), and the screens say "Updating your tree…" until the two match.<br>• A build that fails keeps the previous tree. Every line after `built_seq` is marked failed ("This change could not be made."), the build runs again without them, and the error is logged at ERROR with the book's uid. | Measured: a whole-tree build is 2.86 s on a book of 10,938 people, one console splice 8.4 s. A child process keeps a 333 MB build and any crash out of the API. A change that could not be made must be seen, not silently dropped (the pipeline's CLAUDE.md: a shipped gap must stay findable). |
| D22 | Any line can be undone, in any order, by the owner or the team, whoever made it.<br>• A later line depends on it when it names a person the line made: someone added, a person split off, or the id a join left them under. That id is `made`, recorded after the line's first build.<br>• Undo with dependents answers 409 naming them. Confirmed, it undoes the line and its dependents as one step.<br>• Undone lines stay in My changes, greyed, with the time.<br>• A change naming a person left out is refused: "That person was left out of your tree. Undo that first." | Spec: "When a later change depends on an earlier one, Undo offers to take back both." |
| D23 | The questions are made once, when the workbench book is made, from the reviewed tree (`_to-check.json`), and answered through the history. Nothing applies itself: a suggestion waits for a yes. An item whose people have since been left out, or are no longer in the tree under those ids, counts as done and is not shown. | Spec principle 6 and decision 6: an owner part-way through must not find the questions changed under them. |
| D25 | A join is one group of the people's entries, written to `regroups` (D34) and collapsed by the merge's own code. A person our team added is not an entry, so joining one moves what was added onto the other person: empty fields are filled, the page is added to `source_images`, links are re-pointed, and the addition is removed. Moving a place and "These are all different people" (screen 8) are offered only for a person made from two or more entries. | The merge's collapse is the single source of truth for joining entries; an addition has nothing for it to collapse. |
| D26 | Our OCR keeps no word positions, so a name is marked in the page's text, never on the picture. The book shows a page's text; "See the picture of this page" opens the picture. | The spec's quotes need positions on the image that the pipeline does not produce. |
| D27 | The tab bar is the spec's: My tree, The book, Download. Every screen also has "Find a person…" and "↶ Undo". A person, a quick question and My changes are screens but not tabs: a person opens from search, a relative's link or The book; a quick question from a person's banner or Same person as…; My changes from Undo's "See all my changes"; How we put people together from My tree's "See how we put people together ›" and from a person made from two or more places. My books joins the bar with the site plan's accounts. | The spec: three tabs, and a tool met only when it is needed. |
| D29 | The words an owner never sees are one list, `book2tree_app/core/never_shown.json`, read by a Python check and a frontend check. `words.problems(text)` names every listed word or phrase in a text, as whole words, case folded. Python tests run it over every string the API sends for a screen (questions, whys, answers, effects, captions, banner lines, change sentences, refusals, the file's note), and every screen test ends with `expectOwnerWords` over what it rendered. Pronouns and relation words follow the recorded sex (he, his, son, husband; she, her, daughter, wife), and they, their, child, parent and married to stand in when it is not known. | The spec's "Everyday words" rule and its words table, held by a test rather than by care. One list means the two checks cannot drift apart, and the anti-vacuity checks (at least 30 entries, read from the one path) mean a moved file fails rather than passes. |
| D31 | **Tell us** is a message to our team: its text, the person and page it was sent from (both may be empty), and when. `POST /api/books/{uid}/messages` keeps it in `customer_messages`, at most 2,000 characters and 20 a book a day. Our team reads them with `workbench_book messages`, makes the fix through the team link, and records it with `answered <id> --note`. In R1 our team replies to the owner by hand, through the person who corresponds with them; the site plan's emails replace that. | The spec: "Tell us sends a message to our team with the person and the page attached. Our team makes the fix and emails the owner." Everything the three buttons cannot fix comes here, so the owner's screens stay small. |
| D32 | **Our team fixes a book through its team link**, a second private link made with the book (`customer_books.team_link_hash`), which opens the same workbench with `author='team'` on the session. A team session has everything the owner has, screen 8 included, and on a person a "Team tools" panel: Change a relative and Add a relative. Every line it writes carries `author='team'` and reads "Our team fixed …" in the owner's My changes, where the owner can undo it. `link --team` replaces the team link and ends its sessions alone. | The fix happens where the owner will see it, through the same history and undo, with no console change and no workbench data in the console. One app keeps one set of isolation tests. |
| D33 | The kinds of change, by who may make them. The owner: `edit_person`, `join`, `not_same`, `leave_out`, `answer`, `move_entry`, `split`. Our team, in addition: `set_parents`, `set_spouse`, `remove_marriage`, `add_person`. An owner session sending a team kind is refused with "That cannot be changed here." and writes nothing. | The spec's three buttons and screen 8 (Move… and "These are all different people"), plus what Tell us asks our team to do ("Changing a relative or adding someone is Tell us now"). |
| D34 | **How we put people together (spec screen 8)** is merge review's bucket screen, rebuilt on the customer API for the owner and our team.<br>• A group is a person in the current tree made from two or more entries (`overlay.person_records(effective_remap(dir), pid)`). `GET /together` lists them, most entries first, then by folded name, then id, 50 at a time and with no total. The screen never says how many there are, and nothing on it has to be done.<br>• A group shows each entry's page, its paragraph with the given name marked, and a caption ("a child of {father} and {mother}").<br>• "Move…" searches the whole book (`/search`) and sends `move_entry {person, entries, to}`, where `to` is a person or `""` for "A new person of their own". "+ Add a place from the book to {first}" searches every entry in the book (`/places`) and sends `move_entry` from that place's person to this one. "These are all different people" sends `split` with every entry but the earliest-page one apart. All three are owner kinds (D33).<br>• A join, a split and a move are written as `regroups`, the bucket screen's own key: every entry of a group gets the group's earliest-page entry as its key (`dedup.merge._page_pos`, the anchor `save_bucket` uses; a group of one keys on itself), and those entries are taken out of `merges` and `unmerges` as `_evict_legacy` does. | The user asked for the console's merge review for the owner, with a search of the whole book and a move to any person. Our team's review writes `regroups`, and `overlay._clustering` lets a regroup win over `merges` and `unmerges`, so a join or a split written to those keys would be silently ignored for every entry our team regrouped. Writing the bucket screen's own key makes the owner's move and our team's review one kind of edit. The list is one link away and never counted, which keeps the spec's first rule. |
| D35 | **The pipeline is a pinned checkout, and the app runs in its environment.** `app/PIPELINE_COMMIT` names one `book-to-tree` commit. `app/scripts/get_pipeline.sh` makes `app/pipeline/` a checkout of exactly that commit, runs `uv sync --extra dev --frozen` there (the pipeline's own lock), and installs this app into that environment with `--no-deps -e`. `app/py` runs that environment's Python. `app/pipeline/` is ignored by git, and nothing writes inside it. Moving the pin is a commit of its own, with the whole suite green on the new commit. | The app is a thin layer over the pipeline (tree build, overlay, upload gate, merge, GEDCOM writer), so it must run the pipeline as the pipeline is tested: its own lock, and an editable install, because `config.PROJECT_ROOT` is three folders above `config.py` and the pipeline reads its tracked data (285 files under `backend/data/`) from there; a built wheel would point it into the virtualenv. A git submodule would break book2tree.com: Pages checks out submodules when it builds the site, and cannot read a private repo. The app adds no dependency, so one lock serves both. Probed on 24 December at `9056167c4`: from a pinned copy, every pipeline module the first build used imports. |
| D36 | **GitHub Pages publishes nothing of the app.** `_config.yml`'s `exclude` gains `app/` and `book2tree-workbench-plan/`, and `.gitignore` names the app's local files (`app/pipeline/`, `app/backend/.env`, `app/backend/data-dev/`, `node_modules`, `dist`) and the plan folder. A test fails unless both exclusions stand. The coming-soon page's files are not changed. | Pages builds `main` with Jekyll on every push and publishes every folder not starting with `_` or `.` unless it is excluded, so the app's source, its tests and a built `dist/` would otherwise be served at book2tree.com. |
| D37 | **This repo is public.** The app's code is public; nothing else is. Every key, token and URL with a password lives in `app/backend/.env` on a box, and `.env.example` holds placeholders only. Tests use made-up people and lines. Commit messages, the issue and the PR name no customer and no book. The working plan and the specs stay out of git (`.gitignore`); this cleaned copy is the one exception. CI reads the private pipeline only through a read-only deploy key held as a repository secret (`PIPELINE_DEPLOY_KEY`), which a pull request from a fork never receives. | The user chose this repo for the workbench (24 December). Public code is fine; a customer's data, pages of a real book, our team's process and a secret are not. The working plan and the specs hold the customer's name and his audit, and pages of his book. |
| D38 | **A page is named by its number.** `labels.page_label(scan)` is `str(page_number(scan))` (`book_to_tree.page_number`), or the scan itself when it holds no number; `labels.page_labels(scans)` maps several. Every sentence that names a page says "page {label}" or "Page {label}". `guest.guest_scans` gives only the order of the scans. | The console titles a scan "Page 47" (`data.page_title`), so its titles made "on page Page 47" in the first build (F3). |

## Review Focus

1. **Another book's `uid` on any book or workbench route, read or write,** with a session for one book, answers
   the same `404 {"detail": "No such book."}` as a `uid` that never existed. Tests in Tasks 6a, 6b and 6c, over
   every route.
2. **Undoing an older change that a later one depends on** (a place moved to a new person of its own, then the
   owner's fix to that new person) names the later change and undoes nothing until confirmed. Confirmed, both go, and the overlay equals
   one compiled without either. Test in Task 3a.
3. **Changes made while a rebuild is running** are none of them lost: the next build includes all of them and
   `builtThrough` reaches `latest`, an undo included. A change the rows cannot take leaves the previous tree
   served and that change marked failed. Test in Task 3b.
4. **A link replaced, or a book removed, while someone has it open:** the next request answers
   `401 {"detail": "Open your book from its link."}` and writes nothing. Replacing the owner's link leaves the team's
   sessions open, and the other way round. Tests in Tasks 1c and 1d.
5. **An owner session sending a team kind** (`set_parents`, `add_person`, `remove_marriage`, …) is refused with
   "That cannot be changed here." and writes no line. Test in Task 6c.
6. **An answer that changes nothing** ("No, two people", "Family, keep them") on a current book leaves it current:
   `builtThrough` equals `latest` at once, with no build. On a book already behind, one more build takes it in. Tests
   in Tasks 3b and 6c (F1).
7. **The app's settings are the app's:** the pipeline loads no `.env` once `book2tree_app` is imported, importing
   the pipeline first is refused, and a process whose pipeline loaded a `.env` refuses to start. Tests in Tasks 1b
   and 1d.
8. **Nothing of the app is published:** `_config.yml` excludes `app/` and the plan folder, and the coming-soon
   page's files are unchanged. Tests in Task 1a; the `git diff` in Task 9.

## Standing gates (each needs the owner's go when it is reached; none blocks writing the code)

- A read-only deploy key on `book-to-tree` for this repo's CI (the repository secret `PIPELINE_DEPLOY_KEY`). Until
  the key exists, CI's backend job cannot run; the suite runs locally. *(24 December: parked, the owner's call:
  "anything concerning keys and stuff should not be done now". The work is the interface and how it feels to the
  owner.)*

**No rollout in this plan (24 December 2026, the owner's call).** The work requested is the workbench's interface.
Putting it in front of customers (the customer bucket and its IAM user, the customer database, the
`app.book2tree.com` box and DNS, deploys, making a real customer's book and sending its link) is out of this plan
for now. The code keeps its deploy files and settings, unused; the workbench runs locally with `dev_serve`.

---

## File structure

```
app/                                          the workbench; Jekyll never publishes it (D36)
  PIPELINE_COMMIT                             the book-to-tree commit the app runs on (D35)
  py                                          runs the pinned pipeline's Python
  scripts/get_pipeline.sh                     app/pipeline/ at PIPELINE_COMMIT, its environment, this app installed in it
  pipeline/                                   (ignored by git) the book-to-tree checkout
  README.md                                   the subsystem's one home
  backend/
    pyproject.toml                            the book2tree_app package, pytest and ruff settings; no dependency of its own
    .env.example                              every setting, commented, with its default
    sql/0001_workbench_core.sql               workbench tables (own database)
    src/book2tree_app/
      __init__.py                             loads app/backend/.env; the pipeline loads none (D4)
      settings.py                             CustomerSettings, the environment guard
      db_init.py                              applies sql/*.sql to CUSTOMER_DATABASE_URL
      model.py                                CustomerBook, Message
      store.py                                CustomerStore protocol, open_store()
      store_memory.py                         MemoryCustomerStore (tests, local dev)
      store_pg.py                             PgCustomerStore, assert_customer_database()
      links.py                                private links, the team link and sessions (D8, D32)
      app.py                                  the app, startup guards, router list, the build queue
      deps.py                                 require_session, require_write_header, owned_book
      views.py                                a book's JSON
      workbench_views.py                      JSON of people, rows, questions, pages, changes, groups, places
      builds.py                               BuildQueue (D21)
      rebuild_one.py                          the child process that builds one book's tree
      routers/{__init__,session,books,workbench,changes}.py
      workbench_book.py                       make, link, messages, answered, remove, list
      dev_serve.py                            DEV ONLY: every local book open from a fixed link (F7)
      checks/__init__.py
      checks/book_numbers.py                  the book's own numbers (pipeline change 1, as suggestions)
      checks/only_mentioned.py                people a page only mentions
      core/__init__.py
      core/labels.py                          a scan's page label (D38)
      core/shape.py                           connected groups, a person's families
      core/to_check.py                        the owner's questions: kinds, items, order, their words
      core/words.py                           the words an owner never sees (D29), pronouns, owner dates
      core/never_shown.json                   the one list the Python and frontend checks read
      core/history.py                         Change (Task 1c); kinds, validation, labels, dependents (Task 3a)
      core/compile.py                         history → overlay (D20)
      core/current.py                         the draft copies, current rows, counts, page texts
      core/ged.py                             the family tree file's text, from the pipeline's own functions
      core/deliverables.py                    the family tree file, its note and its name
      core/draft.py                           the review gate, the source check, the draft (D6, D18)
    tests/                                    conftest.py: local storage under tmp_path, the memory store
    tests/checks/
  frontend/
    package.json  package-lock.json  index.html  vite.config.ts  tsconfig.json  tsconfig.node.json
    eslint.config.js  .gitignore
    src/{main.tsx,App.tsx,api.ts,ApiError.ts,types.ts,session.tsx,format.ts,copy.ts}
    src/test/setup.ts  src/test/ownerWords.ts  the owner-words check every screen test runs (D29)
    src/styles/workbench.css                  the site's tokens; the fonts are ../../../../assets/fonts/
    src/screens/Open.tsx
    src/workbench/{WorkbenchLayout,FindBox,PeopleResults,NoMatch,UndoButton,Quote}.tsx
    src/workbench/{Home,TheBook,Person,FixDialog,SamePersonAs,NotPartDialog,TellUs}.tsx
    src/workbench/{QuestionCard,Questions,SamePair,TeamTools,Relatives,PersonPicker,PersonForm}.tsx
    src/workbench/{Together,PlaceCard,MovePlace,AddPlace}.tsx
    src/workbench/{MyChanges,Download}.tsx
    src/workbench/{keys.ts,useBuildState.ts}
  deploy/
    Caddyfile  book2tree-app.service  customer-policy.json  deploy.sh
.github/workflows/app-tests.yml               the app's backend and frontend tests, on changes under app/
_config.yml                                   + exclude app/ and book2tree-workbench-plan/ (D36)
.gitignore                                    + the app's local files and the plan folder (D36, D37)
README.md, BRIEF.md                           + a short paragraph on the workbench
```

Nothing outside `app/`, `.github/`, `_config.yml`, `.gitignore`, `README.md` and `BRIEF.md` changes.

In the tasks below, a path that starts `book2tree_app/` is under `app/backend/src/`, and one that starts `tests/`
is under `app/backend/`. In Tasks 7 and 8, a path that starts `src/`, `workbench/` or `screens/` is under
`app/frontend/` (`workbench/…` and `screens/…` inside `src/`).

---

## Tasks at a glance

Each task delivers something that is tested on its own. Its parts keep their own files, interfaces, tests and
steps, and each part ends in its own commit.

| task | parts | delivers |
|---|---|---|
| 1. The foundation: the app's home, settings, links and the app | 1a, 1b, 1c, 1d | the app's home in this repo on the pinned pipeline, kept off the Pages site; an app that opens a book from its owner's link or its team link, with its own settings, database, stores and messages table, and the guards that keep it apart from the console |
| 2. The owner's questions | 2a, 2b | for a reviewed tree: the suggestions from the book's own numbers, the people a page only mentions, and the questions in the owner's words, grouped by family, with the check that holds those words |
| 3. Fixing, undo and the rebuild | 3a, 3b | every change, the owner's or our team's, kept as a history that compiles onto the reviewed overlay, a tree rebuilt from it in a child process, and undo of any change in any order |
| 4. The download | 4a, 4b | the family tree file, built from the current tree with the publish job's own GEDCOM functions, plus a note |
| 5. Making a workbench book | one | the ops script: the review gate, the copy, the owner's questions, the two links, Tell us messages, removal |
| 6. The routes | 6a, 6b, 6c | every route the screens call: the book, its images and its file; people, search, questions, pages, changes, the people put together and their places; changes, undo and Tell us |
| 7. The frame, My tree and The book | 7a, 7b, 7c | the workbench's frontend build, opening a book from its link, the frame (three tabs, Find a person, Undo, keys, the owner-words check), "Your family tree is ready", and The book |
| 8. A person, the questions, team tools, changes, Download, and how we put people together | 8a, 8b, 8c, 8d, 8e | a person with the three buttons and Tell us, the quick questions, our team's tools, My changes, Download, and How we put people together |
| 9. The doc, local runs, the deploy files, CI, the gates and the PR | one | `app/README.md` and the pointers to it, the local dev server, the deploy files, CI, the full gates and the PR |
| 10. Going live **(dropped)** | — | **Dropped on 24 December, the owner's call.** The work asked for was the workbench's screens and how they feel to an owner, not a launch to customers. Going live needs AWS set up first: a storage bucket and an access user for customers' books, a server and the `app.book2tree.com` address, and a database. None of that was needed to build and try the screens, which run on a local computer. It comes back as its own task when the launch is decided. |

Tasks 1 to 9 go into the one PR. Task 10 was dropped (see "No rollout in this plan", under Standing gates).

---

### Task 1: The foundation: the app's home, settings, links and the app

**Delivers:** the app's home in this repo, on the pinned pipeline and kept off the Pages site, and an app that opens a book from its owner's link or its team link, with its own database, its stores, its messages table, and the guards that keep it apart from the console.

**Parts:** Task 1a, Task 1b, Task 1c, Task 1d, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL`.

#### Task 1a: The app's home, the pinned pipeline, and the workbench database

**Files:**
- Create:
  - `app/PIPELINE_COMMIT`, `app/py`, `app/scripts/get_pipeline.sh`;
  - `app/backend/pyproject.toml`, `app/backend/src/book2tree_app/__init__.py` (empty until Task 1b),
    `app/backend/src/book2tree_app/db_init.py`, `app/backend/sql/0001_workbench_core.sql`.
- Modify: `_config.yml` (`exclude` gains `app/` and `book2tree-workbench-plan/`), `.gitignore` (below).
- Test: `app/backend/tests/conftest.py`, `app/backend/tests/test_home.py`, `app/backend/tests/test_customer_sql.py`

**Interfaces:**
- `app/PIPELINE_COMMIT`: one line, the full SHA of `book-to-tree`'s `origin/main` on the day the work starts.
- `app/scripts/get_pipeline.sh [--from <local clone>]`, with `set -euo pipefail`, run from the repo root:
  1. reads the commit from `app/PIPELINE_COMMIT`;
  2. when `app/pipeline/` is missing, clones it with `--no-checkout`: `--shared` from `--from` when given, else from
     `${PIPELINE_REPO:-git@github.com:PioneerAIContractors/book-to-tree.git}`. It fetches when the commit is missing;
  3. refuses, naming the files, when `git -C app/pipeline status --porcelain` is not empty; then
     `git -C app/pipeline checkout --detach <commit>`;
  4. `uv sync --extra dev --frozen` in `app/pipeline/backend` (the pipeline's own lock);
  5. `uv pip install --python app/pipeline/backend/.venv/bin/python --no-deps -e app/backend`;
  6. prints the commit, then runs `app/py -c "import book2tree_app, book_to_tree"`.
- `app/py`: `#!/bin/sh` and `exec "$(dirname "$0")/pipeline/backend/.venv/bin/python" "$@"`, executable.
- `pyproject.toml`: project `book2tree-app`, `requires-python = ">=3.13"`, `dependencies = ["book-to-tree"]` (installed
  with `--no-deps`: the pipeline's environment already holds it and its dependencies). Hatchling with
  `packages = ["src/book2tree_app"]`; `[tool.pytest.ini_options] testpaths = ["tests"]`; ruff with line length 120
  and the pipeline's rule set (`E`, `F`, `I`, `W`, `BLE001`).
- `.gitignore` gains `app/pipeline/`, `app/backend/.env`, `app/backend/data-dev/`, `app/frontend/node_modules/`,
  `app/frontend/dist/`, `app/frontend/dist.new/`, `app/frontend/dist.prev/`, `__pycache__/`, `.pytest_cache/`,
  `.ruff_cache/` and `book2tree-workbench-plan/`.
- The tables, in `sql/0001_workbench_core.sql`. Every one is `CREATE … IF NOT EXISTS`, and every timestamp is
  `TIMESTAMPTZ`.
  - `customer_books(uid TEXT PK, dir_name TEXT UNIQUE NOT NULL, title TEXT NOT NULL, pages INT NOT NULL, link_hash TEXT UNIQUE NOT NULL, team_link_hash TEXT UNIQUE NOT NULL, created_at TIMESTAMPTZ NOT NULL, edits INT NOT NULL DEFAULT 0, built_seq INT NOT NULL DEFAULT 0, built_edits INT NOT NULL DEFAULT 0, build_error TEXT NOT NULL DEFAULT '')`. The last four columns are the rebuild's (D21);
  - `customer_sessions(token_hash TEXT PK, book_uid TEXT NOT NULL REFERENCES customer_books ON DELETE CASCADE, author TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ NOT NULL)`, with `author` checked `IN ('owner', 'team')` (D8, D32);
  - `customer_changes(book_uid TEXT NOT NULL REFERENCES customer_books ON DELETE CASCADE, seq INT NOT NULL, author TEXT NOT NULL, kind TEXT NOT NULL, params JSONB NOT NULL, label TEXT NOT NULL, page TEXT NOT NULL DEFAULT '', item TEXT NOT NULL DEFAULT '', made TEXT[] NOT NULL DEFAULT '{}', created_at TIMESTAMPTZ NOT NULL, undone_at TIMESTAMPTZ, failed TEXT NOT NULL DEFAULT '', PRIMARY KEY (book_uid, seq))`: the history (D20);
  - `customer_messages(id TEXT PK, book_uid TEXT NOT NULL REFERENCES customer_books ON DELETE CASCADE, person TEXT NOT NULL DEFAULT '', page TEXT NOT NULL DEFAULT '', text TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL, answered_at TIMESTAMPTZ, note TEXT NOT NULL DEFAULT '')`, with an index on `(book_uid, created_at)`: Tell us (D31);
  - `customer_attempts(kind TEXT NOT NULL, key TEXT NOT NULL, at TIMESTAMPTZ NOT NULL)`, with an index on `(kind, key, at)`.

  The site plan adds its own tables in later files of `sql/`.
- Produces (`db_init.py`), run as `app/py -m book2tree_app.db_init`:
```python
SQL_DIR: Path                                   # Path(__file__).resolve().parents[2] / "sql"
def sql_files(directory: Path = SQL_DIR) -> list[Path]   # sorted(directory.glob("*.sql"))
def init_db(path: Path, url: str) -> None      # one file, one transaction (psycopg)
def main(argv=None) -> int                      # --url-env (default CUSTOMER_DATABASE_URL)
```
  `main` refuses `--url-env DATABASE_URL` (exit 2, "The workbench never uses DATABASE_URL; use
  CUSTOMER_DATABASE_URL.") and an empty URL (exit 2, naming the variable), then applies every file in order. Every
  statement is `IF NOT EXISTS`, so a second run changes nothing.

- [ ] **Step 0: Branch, worktree, issue**

```bash
cd <this repo> && git fetch origin main
git worktree add ../b2t-www-workbench -b feat/workbench-r1 origin/main
gh issue create --repo PioneerAIContractors/book-to-tree-www --title "Workbench, Release 1" \
  --body "The workbench at app.book2tree.com, built under app/ and kept off the Pages site."
```
All later paths are inside `../b2t-www-workbench`. The plan and the specs stay where they are, outside git (D37),
and are read from there. The issue is public: it names no customer and no book.

- [ ] **Step 1: Make the app's home.** Write `app/PIPELINE_COMMIT`, `app/py`, `app/scripts/get_pipeline.sh`,
  `pyproject.toml` and an empty `book2tree_app/__init__.py`, then run
  `app/scripts/get_pipeline.sh --from <your book-to-tree checkout>`. Expected: it prints the commit, and the import
  line succeeds. (A setup script, so it has no test of its own; `test_home.py` checks what it made.)

- [ ] **Step 2: Write the failing tests**

`tests/conftest.py`, at the top before any other import: `os.environ["PYTHON_DOTENV_DISABLED"] = "1"`, so no
developer's `.env` reaches a test (D4), then `import book2tree_app`. Then an autouse fixture that sets
`config.STORAGE_BACKEND` to `"local"`, points `config.DATA_DIR`, `EXTRACTED_DIR`, `OCR_OUTPUT_DIR`, `IMAGES_DIR` and
`OUTPUT_DIR` under `tmp_path`, and sets `CUSTOMER_STORE=memory`.

```python
REPO = Path(__file__).resolve().parents[3]

def _excluded():
    text = (REPO / "_config.yml").read_text()
    return {ln.strip()[2:].strip() for ln in text.splitlines() if ln.strip().startswith("- ")}

def test_pages_never_publishes_the_app_or_the_plan():
    assert {"BRIEF.md", "README.md", "DESIGN.md", "CLAUDE.md"} <= _excluded()      # anti-vacuity: the list was read
    assert {"app/", "book2tree-workbench-plan/"} <= _excluded()

def test_git_never_holds_the_pipeline_the_settings_or_the_plan():
    ignored = set((REPO / ".gitignore").read_text().split())
    assert {"app/pipeline/", "app/backend/.env", "book2tree-workbench-plan/"} <= ignored

def test_the_pipeline_is_the_pinned_commit():
    pin = (REPO / "app" / "PIPELINE_COMMIT").read_text().strip()
    assert re.fullmatch(r"[0-9a-f]{40}", pin)
    head = subprocess.run(["git", "-C", str(REPO / "app" / "pipeline"), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    assert head == pin

def test_the_pipeline_runs_from_its_checkout():
    from book_to_tree import config
    assert Path(config.PROJECT_ROOT) == (REPO / "app" / "pipeline" / "backend").resolve()

def test_the_schema_is_the_one_file():
    assert [p.name for p in db_init.sql_files()] == ["0001_workbench_core.sql"]

def test_url_env_reads_the_named_variable(monkeypatch):
    monkeypatch.setenv("CUSTOMER_DATABASE_URL", "postgresql://customer")
    seen = []
    monkeypatch.setattr(db_init, "init_db", lambda path, url: seen.append(url))
    assert db_init.main([]) == 0 and seen == ["postgresql://customer"]

def test_the_console_variable_is_refused(monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", "postgresql://console")
    assert db_init.main(["--url-env", "DATABASE_URL"]) == 2
    assert "use CUSTOMER_DATABASE_URL" in capsys.readouterr().err

def test_everything_of_a_book_is_deleted_with_it():
    sql = (db_init.SQL_DIR / "0001_workbench_core.sql").read_text()
    for table in ("customer_sessions", "customer_changes", "customer_messages"):
        block = sql.split(f"CREATE TABLE IF NOT EXISTS {table}")[1].split(";")[0]
        assert "REFERENCES customer_books ON DELETE CASCADE" in block, table

def test_schema_has_every_column_the_pg_store_writes():
    sql = (db_init.SQL_DIR / "0001_workbench_core.sql").read_text()
    for table, cols in store_pg.COLUMNS.items():
        assert f"CREATE TABLE IF NOT EXISTS {table}" in sql
        for c in cols:
            assert re.search(rf"^\s+{c}\s", sql, re.M), (table, c)
```
(`store_pg.COLUMNS` is written in Task 1c; the last test fails until then, which is expected. Run the others now.)

- [ ] **Step 3: Run, expect FAIL** — `app/py -m pytest app/backend/tests -q -k "not pg_store_writes"`: the
  `_config.yml` and `.gitignore` entries are missing, and `db_init` does not exist.
- [ ] **Step 4: Implement** the SQL file, `db_init.py`, and the `_config.yml` and `.gitignore` entries.
- [ ] **Step 5: Run, expect PASS** (the same selection). `git status --short` shows nothing under `app/pipeline/`.
- [ ] **Step 6: Commit** — `feat(app): the app's home, the pinned pipeline and the workbench schema`


#### Task 1b: Settings, the app's own .env, and the environment guard

**Files:**
- Modify: `app/backend/src/book2tree_app/__init__.py`
- Create: `app/backend/src/book2tree_app/settings.py`, `app/backend/.env.example`
- Test: `app/backend/tests/test_settings.py`

**Interfaces:**
- `book2tree_app/__init__.py` (D4), which runs before any other module of the package:
  - raises `RuntimeError("book2tree_app must be imported before the pipeline.")` when `"book_to_tree.config"` is
    already in `sys.modules`;
  - unless `PYTHON_DOTENV_DISABLED` is already on (as `tests/conftest.py` sets it), loads `APP_ENV` with
    `load_dotenv(APP_ENV, override=True)`, where `APP_ENV = Path(__file__).resolve().parents[2] / ".env"`
    (`app/backend/.env`);
  - then sets `os.environ["PYTHON_DOTENV_DISABLED"] = "1"`, so the pipeline's `config.py` loads no `.env` of its own,
    and every child process (the rebuild, D21) inherits the switch.

  It holds nothing else.
- Produces (`settings.py`):
```python
INTERNAL_BUCKETS: frozenset[str] = frozenset({"<internal bucket>"})
class CustomerEnvironmentError(RuntimeError): ...
@dataclass(frozen=True)
class CustomerSettings:
    app_origin: str          # CUSTOMER_APP_ORIGIN, default "http://localhost:5174"
    store: str               # CUSTOMER_STORE, "postgres" (default) | "memory"
    database_url: str        # CUSTOMER_DATABASE_URL, default ""
    session_days: int        # CUSTOMER_SESSION_DAYS, default 30
    @property
    def secure_cookie(self) -> bool: ...   # False only when app_origin starts with "http://localhost"
def load_settings() -> CustomerSettings
def assert_customer_environment(*, bucket: str, backend: str, console_db_url: str | None, dotenv_path: str) -> None
```
  `assert_customer_environment` raises:
  - when `backend == "s3"` and `bucket in INTERNAL_BUCKETS`;
  - whenever `console_db_url` is set ("A workbench process must not see DATABASE_URL; use CUSTOMER_DATABASE_URL.");
  - whenever `dotenv_path` is not empty ("The pipeline loaded {dotenv_path}; the workbench's settings live in
    app/backend/.env.").

  Callers pass `config.S3_BUCKET`, `config.STORAGE_BACKEND`, `config.database_url()` and `config.DOTENV_PATH`.
- Each default is written as `os.environ.get("NAME", "<default>")`, so the `.env.example` test can read it.
- `app/backend/.env.example`: its first line is "# Never set DATABASE_URL here." Then every setting the app reads,
  commented, with its default: the four `CUSTOMER_*` settings, `S3_BUCKET=<customer bucket>`, `STORAGE_BACKEND=s3`,
  `AWS_PROFILE`, `AWS_REGION`, and, for the processor box only, the ops profile `workbench_book make` reads the
  internal bucket with. A line says no model key is needed: nothing in the workbench asks a model. It holds no real
  value: the repo is public (D37).

- [ ] **Step 1: Write the failing tests**

```python
def test_refuses_the_internal_bucket():
    with pytest.raises(CustomerEnvironmentError, match="<internal bucket>"):
        assert_customer_environment(bucket="<internal bucket>", backend="s3", console_db_url=None, dotenv_path="")

def test_refuses_the_console_database_variable():
    with pytest.raises(CustomerEnvironmentError, match="DATABASE_URL"):
        assert_customer_environment(bucket="<customer bucket>", backend="s3", console_db_url="postgresql://x",
                                    dotenv_path="")

def test_refuses_a_pipeline_env_file():
    with pytest.raises(CustomerEnvironmentError, match="app/backend/.env"):
        assert_customer_environment(bucket="<customer bucket>", backend="s3", console_db_url=None,
                                    dotenv_path="/somewhere/backend/.env")

def test_accepts_the_customer_bucket():
    assert_customer_environment(bucket="<customer bucket>", backend="s3", console_db_url=None, dotenv_path="")

def test_local_storage_is_allowed_for_development():
    assert_customer_environment(bucket="<internal bucket>", backend="local", console_db_url=None, dotenv_path="")

def test_defaults(monkeypatch):
    for n in ("CUSTOMER_SESSION_DAYS", "CUSTOMER_APP_ORIGIN", "CUSTOMER_STORE"):
        monkeypatch.delenv(n, raising=False)
    s = load_settings()
    assert (s.session_days, s.store) == (30, "postgres") and s.secure_cookie is False

def test_the_pipeline_loaded_no_env_file():
    from book_to_tree import config
    assert config.DOTENV_PATH == ""

def _child(code: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "PYTHON_DOTENV_DISABLED"}
    return subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)

def test_importing_the_app_switches_the_pipelines_env_loading_off():
    r = _child("import book2tree_app; from book_to_tree import config; print(repr(config.DOTENV_PATH))")
    assert r.returncode == 0 and r.stdout.strip() == "''"

def test_the_pipeline_first_is_refused():
    r = _child("import book_to_tree.config; import book2tree_app")
    assert r.returncode != 0 and "must be imported before the pipeline" in r.stderr

def test_every_setting_is_in_the_env_example():
    names = {m for p in Path(book2tree_app.__file__).parent.rglob("*.py")
             for m in re.findall(r'os\.environ\.get\("([A-Z_]+)"', p.read_text())}
    assert "CUSTOMER_STORE" in names                                       # anti-vacuity: the walk found the code
    example = (Path(book2tree_app.__file__).parents[2] / ".env.example").read_text()
    assert [n for n in sorted(names) if n not in example] == []
```

- [ ] **Step 2: Run, expect FAIL** — `app/py -m pytest app/backend/tests/test_settings.py -q`: `ModuleNotFoundError`.
- [ ] **Step 3: Implement** `__init__.py`, `settings.py` and `.env.example`.
- [ ] **Step 4: Run, expect PASS** — the same file.
- [ ] **Step 5: Commit** — `feat(app): settings, the app's own .env and the bucket guard`


#### Task 1c: Books, links, sessions, messages and the stores

**Files:**
- Create:
  - `book2tree_app/model.py`, `book2tree_app/store.py`, `book2tree_app/store_memory.py`, `book2tree_app/store_pg.py`,
    `book2tree_app/links.py`;
  - `book2tree_app/core/__init__.py`, and `book2tree_app/core/history.py` holding only `Change`
    (below; Task 3a adds the rest).
- Test: `tests/test_links.py`, `tests/test_store.py`, `tests/test_store_pg_live.py`
  (skips unless `CUSTOMER_TEST_DATABASE_URL` is set; CI's backend job sets it, Task 9, so the store the app runs
  on in production is tested on every push)

**Interfaces:**
- Produces (`model.py`):
```python
OWNER, TEAM = "owner", "team"
MESSAGE_MAX_CHARS = 2000; MESSAGES_PER_DAY = 20
@dataclass(frozen=True) class CustomerBook:
    uid: str; dir_name: str; title: str; pages: int; link_hash: str; team_link_hash: str; created_at: datetime
    edits: int = 0; built_seq: int = 0; built_edits: int = 0; build_error: str = ""
@dataclass(frozen=True) class Message:
    id: str; book_uid: str; person: str; page: str; text: str; created_at: datetime
    answered_at: datetime | None; note: str
```
- Produces (`book2tree_app/core/history.py`), the one type the store shares with the library:
```python
@dataclass(frozen=True)
class Change:
    seq: int; author: str; kind: str; params: dict; label: str; page: str; item: str; made: tuple[str, ...]
    created_at: datetime; undone_at: datetime | None; failed: str
```
- Produces (`store.py`): `class CustomerStore(Protocol)` with exactly these methods, which both stores implement.
  - **Books:**
    - `add_book(book: CustomerBook)`;
    - `book_by_uid(uid) -> CustomerBook | None`, `book_by_dir(dir_name) -> CustomerBook | None`;
    - `book_by_link(link_hash) -> tuple[CustomerBook, str] | None`: the book whose `link_hash` (author `owner`) or
      `team_link_hash` (author `team`) matches;
    - `books() -> list[CustomerBook]`, newest first;
    - `replace_link(uid, link_hash, *, author)`: sets `link_hash` for `owner` or `team_link_hash` for `team`, and
      deletes that author's sessions of the book only;
    - `remove_book(uid)`.
  - **Sessions:** `put_session(token_hash, uid, author, expires_at)`,
    `session_of(token_hash, now) -> tuple[CustomerBook, str] | None`, `delete_session(token_hash)`.
  - **Attempts:** `add_attempt(kind, key, now)`, `count_attempts(kind, key, since) -> int`.
  - **The history (D20–D22):**
    - `add_change(uid, *, author, kind, params, label, page, item, now) -> Change`. Its seq is the book's highest
      plus one, taken under `SELECT … FROM customer_books WHERE uid = %s FOR UPDATE` (the memory store under its
      lock), so two writes never share a seq;
    - `changes(uid) -> list[Change]`, by seq;
    - `undo_changes(uid, seqs, now) -> list[int]`, which sets `undone_at` on those not yet undone and returns them;
    - `fail_changes(uid, seqs, reason)`;
    - `set_made(uid, seq, made: tuple[str, ...])`;
    - `set_built(uid, built_seq: int, built_edits: int, error: str)`;
    - `books_behind() -> list[str]`: the uids whose `built_edits < edits`.

    `add_change`, `undo_changes` and `fail_changes` each add 1 to the book's `edits` in the same transaction.
  - **Messages (D31):**
    - `add_message(uid, *, person, page, text, now) -> Message` (id `uuid4().hex`);
    - `messages(uid: str | None = None, *, open_only: bool = False) -> list[Message]`, newest first; every book's
      when `uid` is None;
    - `count_messages(uid, since) -> int`;
    - `answer_message(message_id, note, now) -> Message | None`.
- `open_store(settings) -> CustomerStore`: `MemoryCustomerStore()` for `store="memory"`, else
  `PgCustomerStore(settings.database_url)`. An empty URL raises `CustomerEnvironmentError`.
  `PgCustomerStore.table_names() -> set[str]` reads `information_schema.tables` for the `public` schema.
- `store_pg.COLUMNS: dict[str, tuple[str, ...]]` names every column the store writes.
  `assert_customer_database(table_names: set[str]) -> None` raises `CustomerEnvironmentError` when `"books"` or
  `"user_sessions"` is present, or `"customer_books"` is missing.
- Produces (`links.py`):
```python
OPENS_PER_IP_PER_HOUR = 20
class LinkRefused(ValueError):
    detail: str
@dataclass(frozen=True) class Session:
    book: CustomerBook; author: str                  # "owner" | "team"
def new_link() -> tuple[str, str]                  # (key, its SHA-256 hex); key = secrets.token_urlsafe(32)
def link_url(settings, key: str) -> str            # f"{settings.app_origin}/open#{key}"
def open_book(store, settings, key: str, *, ip: str, now) -> tuple[Session, str]   # (session, its token)
def session_for(store, token: str, now) -> Session | None
def end_session(store, token: str) -> None
```
  - `open_book` records an attempt for `("open", ip)` on every call.
    - At `OPENS_PER_IP_PER_HOUR` attempts in the past hour it raises "Too many tries. Wait an hour and open the
      link again."
    - A key that opens no book raises "This link does not open a book. Ask for a new one."
    - Otherwise it stores a session for the link's author (a `secrets.token_urlsafe(32)` token, kept as its
      SHA-256, expiring after `settings.session_days`) and returns it.

- [ ] **Step 1: Write the failing tests**

```python
def test_a_link_opens_its_book_as_the_owner(store, settings, now):
    key, h = new_link(); store.add_book(make_book(link_hash=h))
    session, token = open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert (session.book.uid, session.author) == (UID, "owner")
    assert session_for(store, token, now).book.uid == UID

def test_the_team_link_opens_the_same_book_as_the_team(store, settings, now):
    key, h = new_link(); store.add_book(make_book(team_link_hash=h))
    session, _ = open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert (session.book.uid, session.author) == (UID, "team")

def test_replacing_one_link_ends_only_its_own_sessions(store, settings, now):
    owner_key, oh = new_link(); team_key, th = new_link()
    store.add_book(make_book(link_hash=oh, team_link_hash=th))
    _, owner_token = open_book(store, settings, owner_key, ip="1.2.3.4", now=now)
    _, team_token = open_book(store, settings, team_key, ip="1.2.3.4", now=now)
    store.replace_link(UID, new_link()[1], author="owner")
    assert session_for(store, owner_token, now) is None and session_for(store, team_token, now) is not None
    with pytest.raises(LinkRefused): open_book(store, settings, owner_key, ip="1.2.3.4", now=now)

def test_the_21st_try_in_an_hour_is_refused(...): ...      # 20 wrong keys, then the right one → "Too many tries…"
def test_a_session_expires(...): ...                         # session_for at now + 31 days → None
def test_removing_a_book_ends_its_sessions_changes_and_messages(store, now): ...
def test_change_seqs_never_repeat(store, now): ...           # two threads add 20 changes each → seqs 1..40, each once
def test_a_change_keeps_its_author(store, now): ...          # author "team" round-trips
def test_an_undo_alone_moves_edits(store, now):
    store.add_change(UID, author="owner", kind="not_same", params={"a": "P1", "b": "P2"}, label="x", page="",
                     item="", now=now)
    store.set_built(UID, 1, 1, ""); assert store.books_behind() == []
    store.undo_changes(UID, [1], now); assert store.books_behind() == [UID]
def test_messages_newest_first_and_answered(store, now): ...   # two messages; answer_message sets answered_at and note;
                                                               # messages(open_only=True) leaves it out
```

- [ ] **Step 2: Run, expect FAIL** — `app/py -m pytest app/backend/tests/test_links.py app/backend/tests/test_store.py -q`.
- [ ] **Step 3: Implement** the modules. The live PG test runs the same store contract tests against `PgCustomerStore`, applying the schema to a scratch schema in `CUSTOMER_TEST_DATABASE_URL`.
- [ ] **Step 4: Run, expect PASS** — the same files, then `tests/test_customer_sql.py` (all five now pass).
- [ ] **Step 5: Commit** — `feat(app): books, links, sessions, messages, stores`


#### Task 1d: The customer app, opening a book, and its isolation

**Files:**
- Create: `book2tree_app/app.py`, `book2tree_app/deps.py`, `book2tree_app/routers/__init__.py`, `book2tree_app/routers/session.py`
- Test: `tests/test_app_isolation.py`, `tests/test_session_routes.py`

**Interfaces:**
- Produces: `app = FastAPI(title="book2tree")`.
  - On startup it calls `assert_customer_environment(bucket=config.S3_BUCKET, backend=config.STORAGE_BACKEND,
    console_db_url=config.database_url(), dotenv_path=config.DOTENV_PATH)` and, for a PG store,
    `assert_customer_database(store.table_names())`.
  - It holds `app.state.settings` and `app.state.store`.
  - `GET /api/health` → `{"ok": true}`.
- Produces (`deps.py`):
  - `COOKIE = "b2t_session"`, `WRITE_HEADER = "X-Book2tree"`;
  - `require_session(request) -> Session`: 401 `{"detail": "Open your book from its link."}` when there is no
    live session;
  - `require_write_header(request) -> None`: 403 `{"detail": "Missing X-Book2tree header."}` on any non-GET;
  - `owned_book(session: Session, uid: str) -> CustomerBook`: 404 `{"detail": "No such book."}` unless
    `uid == session.book.uid`. It is the one place that decides who may open a book (D8); every book route calls it.
- Routes (`routers/session.py`):
  - `POST /api/open {key}` → 200 `{"uid", "title", "team"}` (`team` is true for a team session), setting the
    cookie (`max_age = session_days * 86400`). A refusal is 400 `{"detail"}` with `LinkRefused.detail`.
  - `POST /api/close` → 204, ending the session and clearing the cookie.
  - `GET /api/me` → 200 `{"uid", "title", "team"}`.

- [ ] **Step 1: Write the failing tests**

```python
CUSTOMER_PREFIXES = ("/api/open", "/api/close", "/api/me", "/api/books", "/api/health")

def test_customer_app_mounts_no_console_route():
    from book2tree_app.app import app
    paths = [r.path for r in app.routes if hasattr(r, "path") and r.path.startswith("/api")]
    assert paths and all(p.startswith(CUSTOMER_PREFIXES) for p in paths)

PKG = Path(book2tree_app.__file__).parent
LIBRARY = [p for d in ("core", "checks") for p in (PKG / d).rglob("*.py")]
CONSOLE_READS = {"api.data", "api.guest", "api.store", "api.routers.books"}
MODEL_CLIENTS = ("google.genai", "google.generativeai", "anthropic", "openai")

def _console(m): return m == "api" or m.startswith("api.")

def test_the_library_imports_neither_the_app_nor_the_console():
    assert PKG / "core" / "history.py" in LIBRARY   # anti-vacuity: the walk found the library (Task 1c's file)
    offenders = [(p, m) for p in LIBRARY for m in imported_modules(p)
                 if _console(m) or (m.startswith("book2tree_app")
                                    and not m.startswith(("book2tree_app.core", "book2tree_app.checks")))]
    assert offenders == []

def test_the_console_is_used_only_through_its_read_helpers():
    used = {m for p in PKG.rglob("*.py") for m in imported_modules(p) if _console(m)}
    assert used <= CONSOLE_READS                    # `from api import data` reads as "api" and fails here

def test_nothing_imports_a_model_client():
    offenders = [(p, m) for p in PKG.rglob("*.py") for m in imported_modules(p) if m.startswith(MODEL_CLIENTS)]
    assert offenders == []

def test_a_pipeline_env_file_stops_the_app(monkeypatch):
    monkeypatch.setattr(config, "DOTENV_PATH", "/somewhere/backend/.env")
    with pytest.raises(CustomerEnvironmentError):
        with TestClient(create_app()):
            pass

def test_a_console_session_opens_nothing_here(client):
    from api import session_store
    session_store.put("console-token", "adm-paia", datetime.now(UTC) + timedelta(hours=1))
    client.cookies.set("b2t_session", "console-token")
    assert client.get("/api/me").status_code == 401

def test_writes_need_the_header(client):
    assert client.post("/api/open", json={"key": "x"}).status_code == 403

def test_open_round_trip(client, store): ...        # open → /api/me 200 with the uid and team false → close → /api/me 401
def test_the_team_link_says_team(client, store): ... # open with the team key → /api/me answers team true
def test_a_removed_book_closes_its_session(client, store): ...   # open, store.remove_book → /api/me 401 with the exact detail
```
`imported_modules(path)` parses with `ast` and returns every absolute (`level == 0`) `import` / `from … import`
module name, so prose in docstrings never counts (the pipeline's CLAUDE.md: a guard that scans source strips comments and
docstrings).

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.** The app's module docstring's first line points to `app/README.md`. `app.py` also
  offers `create_app()`, which builds a fresh app (the module's `app` is `create_app()`), so a test can start one.
- [ ] **Step 4: Run, expect PASS** — the two files, then the whole `app/py -m pytest app/backend/tests -q` and `app/py -m ruff check app/backend`.
- [ ] **Step 5: Commit** — `feat(app): the customer app, opening a book by its link, isolation guards`


---

### Task 2: The owner's questions

**Delivers:** for a reviewed tree: the suggestions from the book's own numbers, the people a page only mentions, and the questions in the owner's words, grouped by family, with the check that holds those words.

**Parts:** Task 2a, Task 2b, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL`.

#### Task 2a: The book's own numbers (pipeline change 1, as suggestions)

**Files:**
- Create: `book2tree_app/checks/__init__.py`, `book2tree_app/checks/book_numbers.py`
- Test: `tests/checks/conftest.py` (local storage), `tests/checks/test_book_numbers.py`

**Interfaces:**
- Consumes: rows in the tree's shape (`tree_source.tree_rows`, the same rows `TreeBuild.rows` holds), using the
  columns `id, image, name, sex, gen_number, father_id, mother_id, spouse_1_id … spouse_4_id, birth_date,
  death_date, marriage_1_date`; page texts as `Mapping[str, str]` (scan stem → readable text).
- Produces:
```python
WINDOW_SCANS = 3
@dataclass(frozen=True) class Pair: kind: str; a: str; b: str; pages: tuple[str, str]; why: str
def book_order(rows: Sequence[Mapping[str, str]]) -> list[Mapping[str, str]]   # by (image, position in rows)
def entry_gen(row: Mapping[str, str]) -> int | None    # int(gen_number) when gen_number.strip().isdecimal()
def names_match(list_name: str, entry_name: str, surname: str) -> bool
def printed_twice(rows) -> list[Pair]                                  # kind "printed_twice"
def numbered_under(rows, *, taken: Set[str]) -> list[Pair]              # kind "numbered_under"
def over_the_page(rows, texts: Mapping[str, str], *, taken: Set[str]) -> list[Pair]   # kind "over_the_page"
```
- Definitions (these are the decisions; the spec's section 3 table states them in words):
  - **Entry:** a row with `entry_gen` not None.
  - **List child:** a row with `entry_gen` None, a `father_id` or `mother_id` naming an entry, no spouse id, no
    row naming it as a parent, and no birth, death or marriage date.
  - **Book order and position:** a row's place is `(image, its index in rows)`. "Above" means earlier in that
    order. `isdecimal`, never `isdigit` (the pipeline's CLAUDE.md).
  - **`names_match`:** fold accents and lower-case. It is true when the list name's first word equals one of:
    - the entry's first given word;
    - a nickname the entry carries in quotes (“Neil”);
    - the entry's middle given word (Henry Silas → "silas").

    In addition, the entry's last word must equal `surname`, or the list name carries a surname of its own equal
    to the entry's.
  - **`printed_twice`:** for each entry Z, let L be Z's list children in book order. Let E be the entries after
    Z, in book order, with gen = gen(Z) + 1 and no parents. E stops at the first entry with gen ≤ gen(Z), or at
    the first row more than `WINDOW_SCANS` scans after Z's page, whichever comes first.
    - Pair L and E with two pointers: for each X in L in order, the first remaining e in E (from the pointer
      on) with `names_match(X.name, e.name, surname(Z))` gives `Pair(X, e)`, and the pointer moves past e.
    - Each list child and each entry is in at most one pair.
    - why: `"In the list of children of {Z}, page {pz}; the entry numbered {g} on page {pe} follows in the same order."`
  - **`numbered_under`:** an entry Y with no parents, not in `taken`, whose nearest entry above with a smaller
    gen is Z with gen(Z) = gen(Y) − 1, where Z has a list child X not in `taken` with `names_match`.
    - Gives `Pair(X, Y)`.
    - why: `"{Y} is numbered {g}, under {Z}, whose children include {X}."`
  - **`over_the_page`:** for scans P and Q that follow each other and both have rows. A turn is when:
    - the last non-empty readable line of P does not end in `.`, `)`, `"`, `”`, `?` or `!`;
    - and the first line of Q that is not a running head does not start with a printed entry number
      (`^\s*\d+\.\s`). A running head is a line of under 6 words that holds the page's printed number or is
      all capitals.

    Let E be the last entry on P. Q's rows, in order, before Q's first entry, that have no parents, are not in
    `taken` and pass `names_match` against E's name give `Pair("over_the_page", E, row)`.
    - why: `"The entry for {E} runs over from page {P} to page {Q}."`
  - `Pair.why` stays our own reason: `workbench_book make` prints it, and nothing the owner reads uses it.

- [ ] **Step 1: Write the failing tests** (rows built in the test, modelled on pages 31 to 34 of the spec)

```python
def fenwick_rows():
    # 0047: 5. Ruth Calloway (list C: Peter, Nell); 6. Henry Amos Fenwick, list C: Silas, Edward,
    #       "Neil", William, Oscar (each a list child: parents set, no dates, no spouse)
    # 0048: 7. Henry Silas Fenwick; 7. Edward Fenwick; 7. Cornelius “Neil” Fenwick
    # 0050: 7. Oscar Fenwick (no parents), m Ida Marsh; 8. Lena Fenwick; 5. Hattie Calloway
    ...

def test_printed_twice_pairs_in_list_order():
    got = [(p.a_name, p.b_name) for p in named(printed_twice(fenwick_rows()))]
    assert got == [("Silas", "Henry Silas Fenwick"), ("Edward", "Edward Fenwick"),
                   ("Neil", "Cornelius “Neil” Fenwick"), ("Oscar", "Oscar Fenwick")]

def test_a_list_child_pairs_once_even_with_two_same_name_entries(): ...
def test_window_stops_after_three_scans_and_at_a_shallower_entry(): ...
def test_numbered_under_when_the_list_order_does_not_hold(): ...
def test_numbered_under_skips_the_taken(): ...
def test_over_the_page_pairs_the_cut_entry_with_its_continuation():
    # 0277 ends "4. Jacob Thornbury, b Greene Co., Aug. 30, 1805, m"
    # 0278 starts "Martha Pell in 1828. Jacob was a farmer …" and holds a row "Jacob Thornbury" with no parents
    assert [(p.kind, p.a, p.b, p.pages) for p in over_the_page(rows_277_278(), texts_277_278(), taken=set())] == [
        ("over_the_page", "JOHN-277", "JOHN-278", ("0277", "0278"))]
def test_a_page_ending_in_a_full_stop_is_not_a_turn(): ...
def test_superscript_generation_numbers_are_not_entries(): # gen_number "⁶" → entry_gen None, no exception
```

- [ ] **Step 2: Run, expect FAIL** — `app/py -m pytest app/backend/tests/checks/test_book_numbers.py -q`: `ModuleNotFoundError`.
- [ ] **Step 3: Implement** `book_numbers.py`. It is pure: rows and texts in, suggestions out.
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Measure on the first customer's book, its October build.** Its `extracted-merged.csv` is read
  only, in the main `book-to-tree` checkout. Count
  `printed_twice` with a 10-line script in the scratchpad. The spec's 706 came from a first version of this rule,
  on the tree before any review:
  - a count from 636 to 776 confirms the port;
  - outside that range, compare the two pair lists before changing either.

  Write the count into `app/README.md` (Task 9) as "a book of 1,160 pages and 27,628 entries, before review", with no title,
  name or path: the README is public (D37). After our team's review most of these pairs are settled, so a reviewed
  book asks far fewer; the README says so.
- [ ] **Step 6: Commit** — `feat(checks): suggestions from the book's own numbers`


#### Task 2b: People only mentioned, the families, and the questions in the owner's words

**Files:**
- Create: `book2tree_app/checks/only_mentioned.py`, `book2tree_app/core/labels.py`,
  `book2tree_app/core/shape.py`, `book2tree_app/core/to_check.py`,
  `book2tree_app/core/words.py`, `book2tree_app/core/never_shown.json`
- Test: `tests/checks/test_only_mentioned.py`, `tests/test_labels.py`, `tests/test_shape.py`, `tests/test_to_check.py`,
  `tests/test_words.py`
- Produces (`labels.py`, D38, F3):
```python
def page_label(scan: str) -> str                    # "47" for "0047"; the scan itself when it holds no number
def page_labels(scans: Iterable[str]) -> dict[str, str]   # {scan: page_label(scan)} for every non-empty scan
```
  `test_labels.py`: `page_labels(["0047", "060", ""]) == {"0047": "47", "060": "60"}`, `page_label("cover") ==
  "cover"`, and a question naming two pages reads "on pages 60 and 61", never "Page 60".

**Interfaces:**
- Consumes: `Pair` (Task 2a), `gedcom.Individual`, `gedcom.Family`, `role_person_filter.AUDIT_FILENAME` and
  `ACTION_KEPT`.
- Produces (`only_mentioned.py`):
```python
OFFICE_PLURALS = {"president": "presidents", "presidents": "presidents", "governor": "governors",
                  "governors": "governors", "senator": "senators", "senators": "senators",
                  "congressman": "congressmen", "judge": "judges", "general": "generals"}
WORDS_BEFORE = 6
@dataclass(frozen=True) class Mention: page: str; people: tuple[str, ...]; anchor: str; office: str
def kept_by_role_filter(audit_rows: Iterable[Mapping[str, str]], remap: Mapping[str, str]) -> set[str]
def office_before(text: str, word: str) -> str      # the plural office, or ""
def mentions(rows, texts: Mapping[str, str], *, kept: Set[str]) -> list[Mention]
```
  - `kept_by_role_filter`: the person ids (`remap[row["id"]]`) of audit rows whose `action` is `ACTION_KEPT`. A
    book with no audit file has none.
  - `office_before(text, word)`: fold accents and case, split the readable text into words, and for each
    occurrence of `word` look at the `WORDS_BEFORE` words before it. The first office word found gives its plural
    from `OFFICE_PLURALS`; none gives `""`. ("During the administrations of Presidents Abbott, Barlow and Crane"
    gives "presidents" for all three.)
  - A **candidate** is a row with no `father_id`, `mother_id` or spouse id, that no row names as a parent or a
    spouse, with no birth or death date, and either in `kept` or with an office: in its own name, or
    `office_before(page text, last word of its name)`.
  - Its **anchor** is the nearest row above it on the same page, in book order, that has a parent, spouse or child
    link. A candidate with no anchor on its page is dropped: there is no family to show it on.
  - Candidates with one page and one anchor form one `Mention`, in book order. `office` is the shared plural when
    every person in it has one, else `""`.
- Produces (`shape.py`):
```python
@dataclass(frozen=True) class Kin:
    parents: tuple[str, ...]; spouses: tuple[str, ...]; children: tuple[str, ...]; siblings: tuple[str, ...]
def components(individuals: Mapping[str, Individual], families: Mapping[tuple, Family]) -> list[frozenset[str]]
def piece_of(individuals, families) -> dict[str, int]        # person id → the size of their connected group
def kin(individuals, families) -> dict[str, Kin]
def circle(kin: Mapping[str, Kin], pid: str) -> frozenset[str]   # pid, parents, spouses, children, siblings
```
  - `components`: union-find over each family's husband, wife and children. Every individual is in exactly one
    component, people alone included. Sorted by size descending, then smallest id.
  - `kin`: parents (father first), spouses and children in the families' order; siblings are the other children
    of each family the person is a child in.
- Produces (`words.py`), D29:
```python
NEVER_SHOWN: tuple[str, ...]                 # read from never_shown.json beside this file
MONTH_NAMES: dict[str, str]                  # "JAN" → "January", read from book_to_tree.months (F5)
def problems(text: str) -> list[str]         # each listed word or phrase found in text, whole words, case folded
def pronouns(sex: str) -> dict[str, str]     # {"he", "his", "him", "he_is"}
def owner_date(text: str) -> str
def life_line(birth: str, death: str) -> str
```
  - `pronouns`: `M` gives he, his, him, "he is"; `F` gives she, her, her, "she is"; anything else gives they,
    their, them, "they are".
  - `owner_date`: a GEDCOM form is spelled out (`ABT 1920` → "about 1920", `BEF` → "before", `AFT` → "after",
    `EST` and `CAL` → "about", `BET 1850 AND 1860` → "between 1850 and 1860", `2 AUG 1890` → "2 August 1890").
    Any other text is returned as it is. The month names come from `book_to_tree.months`, never from a table typed
    here: `MONTH_NAMES = {abbr.upper(): forms[0].capitalize() for abbr, forms in zip(MONTH_ABBRS, MONTH_FORMS,
    strict=True)}` (`"AUG"` → `"August"`), and the GEDCOM pattern's month group is `"|".join(MONTH_NAMES)`. The
    file's note (Task 4b) uses the same `MONTH_NAMES` (F5).
  - `life_line`: "{birth year} to {death year}" when both years are known, else "born {owner_date}" or "died
    {owner_date}", else `""`. ("died about 1920", "1817 to 1868".)
  - `never_shown.json` is a JSON list of lower-case strings:
    `["merge", "merged", "merging", "duplicate", "duplicates", "join", "joined", "joining", "dedupe", "split",
    "unmerge", "delete", "deleted", "hallucinated", "warning", "warnings", "flag", "flags", "error", "errors",
    "issue", "issues", "things to check", "ticket", "support request", "report a problem", "merge review",
    "tree review", "lead approval", "verdict", "consolidated", "tree build", "gedcom", "export", "scan",
    "image", "ocr", "extraction", "piece", "pieces", "disconnected", "printed twice", "role", "role filter",
    "cited person", "non-family role", "remove record", "uncertain", "hedged", "bucket", "singleton", "overlay",
    "rebuild", "record", "records", "inferred", "buckets", "regroup", "regrouped"]`.
- Produces (`to_check.py`):
```python
FILENAME = "_to-check.json"; VERSION = 2
OWNER_KINDS = ("printed_twice", "numbered_under", "over_the_page", "only_mentioned", "same_name_nearby")  # D17
SAME_KINDS = ("printed_twice", "numbered_under", "over_the_page", "same_name_nearby")
FAMILY_MAX = 3
@dataclass(frozen=True)
class Item:
    key: str; kind: str; people: tuple[str, ...]; pages: tuple[str, ...]; suggestion: dict; size: int
def same_name_nearby(individuals, piece: Mapping[str, int], *, taken: Set[frozenset[str]]) -> list[Pair]
def build_items(*, pairs: Sequence[Pair], mentions: Sequence[Mention], individuals, families) -> list[Item]
def ordered(items: Iterable[Item]) -> list[Item]     # OWNER_KINDS order, then size descending, then key
def counts(items: Iterable[Item]) -> dict[str, int]  # every OWNER_KINDS kind, zeros included
def named(item: Item) -> tuple[str, ...]             # people, plus the anchor of an only_mentioned item
def for_family(items: Sequence[Item], circle: Set[str], *, limit: int = FAMILY_MAX) -> list[Item]
def number_word(n: int, *, capital: bool = False) -> str   # "one" … "ten", then f"{n:,}"
def question_text(item: Item) -> str
def why_text(item: Item, names, given, sexes, labels) -> str
def answers_of(item: Item, sexes) -> list[tuple[str, str]]
def effect_text(item: Item, names, given, sexes, kin: Mapping[str, Kin]) -> str
def banner_reason(item: Item, names, given, labels) -> str
def write(book: str, items: Sequence[Item]) -> Path  # config.EXTRACTED_DIR / book / FILENAME
def read(book: str) -> list[Item] | None
```
  `names` holds the decided names, `given` the decided given names, `sexes` the recorded sexes, all by person id.
  `{first}` is the first word of the given name. `labels` maps a scan to its page label (D38): the caller passes `labels.page_labels(…)` in, and every page a
  sentence names is a bare number ("page 47", never "page Page 47"). `for_family` keeps, in the items' order, those whose `named` people meet `circle`, at most `limit`.
- The words, exact. `{a_his}`, `{b_his}` and `{he_is}` are `words.pronouns` of the person named; `{n}` is
  `number_word`.
```python
QUESTION = {**{k: "Is this the same person?" for k in SAME_KINDS}, "only_mentioned": "Family, or only mentioned?"}
WHY = {
  "printed_twice":    "{a} is in {a_his} parents' list of children on page {pa}. A {b} has {b_his} own entry on page {pb}.",
  "numbered_under":   "{b}'s number on page {pb} puts {b_him} under {parent}, whose list of children names {a}.",
  "over_the_page":    "{a}'s entry runs over from page {pa} to page {pb}, where {b} is.",
  "same_name_nearby": "Two people named {name}, on pages {pa} and {pb}, close together in the book.",
  "only_mentioned":   "Page {p} mentions {n} {office} in {anchor_first}'s entry. We don't think they are part of your family.",
  # one person: "Page {p} mentions {name} in {anchor_first}'s entry. We don't think {he_is} part of your family."
  # no shared office: {office} is "people"
}
ANSWERS = {   # the first is the Y key, the second the N key
  **{k: (("same", "Yes, same person"), ("not_same", "No, two people")) for k in SAME_KINDS},
  "only_mentioned": (("leave", "Only mentioned, leave them out"), ("keep", "Family, keep them")),
  # one person: "Only mentioned, leave {him} out", "Family, keep {him}"
}
SKIP = ("skip", "Not sure, skip")
BANNER = {
  **{k: "{a_first} may be listed twice in the book." for k in SAME_KINDS},
  "only_mentioned": "Page {p} may only mention {who}.",   # who: the name, or "{n} {office}"
}
```
  - `effect_text`, for the same-person kinds: when exactly one of the pair has parents (P) and the other (Q) has
    no parents, the effect is "If you say yes, {list} become part of {parents}'s family. You can undo it."
    - `{list}` joins, with ", " and a last " and ": Q's first name; "{his} wife {first}" (husband for a man, "husband
      or wife" when the spouse's sex is not known) for Q's first spouse; and "their daughter {first}" (son, child)
      for one child, or "their children {a}, {b} and {c}" (at most three, then "and {k} more").
    - With only Q's name in the list, the verb is "becomes".
    - `{parents}` is P's parents' given names, the father's first, joined with " and ".
    - Otherwise: "If you say yes, they become one person, with everything both pages say. You can undo it."
    - For `only_mentioned` it is `""`.
- Items, by kind. The key is `f"{kind}:{'|'.join(sorted(people))}"`. It is stable across builds of the same draft.
  - `printed_twice`, `numbered_under`, `over_the_page`, `same_name_nearby`: one per `Pair`. suggestion:
    `{"join": [a, b]}`, plus `"under": Z` for `numbered_under`. `size` is the sum of the distinct connected groups
    the two sit in (`piece_of`).
  - `only_mentioned`: one per `Mention`. suggestion: `{"leave": [ids], "anchor": id, "office": office}`. `size` is
    the number of people.
- `same_name_nearby`: the decided `given` and `surname` are equal and non-empty, the first source pages are within
  `WINDOW_SCANS` scans, the two are in different groups, and no birth or death year differs between them. A pair
  already in `taken` is left out. It is never offered in bulk (detailed spec decision 11).

- [ ] **Step 1: Write the failing tests**

```python
def test_presidents_on_one_line_are_one_mention():
    # page 0278: "6. Mabel Louise Pell … During the administrations of Presidents Abbott, Barlow and Crane …"
    # rows: Mabel (child of Sarah and Robert Pell), then "Abbott", "Barlow", "Crane" with no links, no dates
    [m] = mentions(rows_262(), texts_262(), kept=set())
    assert (m.page, m.people, m.anchor, m.office) == ("0278", ("OSCAR-P", "HAYES-P", "GARFIELD-P"), "FLORENCE", "presidents")
def test_a_kept_role_row_is_a_candidate(): ...             # kept={"REV-JOHN"} with no office word → one mention, office ""
def test_a_linked_or_dated_row_is_never_a_candidate(): ... # "President Smith", b 1840 → no mention
def test_a_candidate_with_no_anchor_on_its_page_is_dropped(): ...
def test_office_six_words_back_and_no_further(): ...       # "Governor" seven words before → ""
def test_components_join_through_a_marriage(): ...         # two families linked by a child who marries → one group
def test_circle_holds_parents_spouses_children_and_siblings(): ...
def test_order_follows_the_kinds_then_size(): ...          # printed twice before only mentioned before same name nearby
def test_counts_name_every_kind_with_zeros(): ...          # no over-the-page pairs → counts["over_the_page"] == 0
def test_a_family_sees_at_most_three_strongest_first(): ... # five items naming one family → the first three of ordered()
def test_a_mention_shows_on_its_anchors_family(): ...      # for_family(items, circle(kin, "FLORENCE")) holds it
def test_keys_are_stable(): ...                            # build_items twice → identical keys
def test_same_name_nearby_skips_disagreeing_years_and_one_group(): ...
def test_the_words_read_as_the_spec():
    assert why_text(OSCAR, NAMES, GIVEN, SEXES, LABELS) == ("Oscar is in his parents' list of children on page 31. "
                                                           "A Oscar Fenwick has his own entry on page 34.")
    assert effect_text(OSCAR, NAMES, GIVEN, SEXES, KIN) == (
        "If you say yes, Oscar, his wife Ida and their daughter Lena become part of Henry Amos and "
        "Frances's family. You can undo it.")
    assert banner_reason(OSCAR, NAMES, GIVEN, LABELS) == "Oscar may be listed twice in the book."
    assert why_text(PRESIDENTS, NAMES, GIVEN, SEXES, LABELS) == (
        "Page 262 mentions three presidents in Mabel's entry. We don't think they are part of your family.")
    assert [l for _, l in answers_of(PRESIDENTS, SEXES)] == ["Only mentioned, leave them out", "Family, keep them"]
    assert answers_of(GARFIELD_ALONE, SEXES)[0] == ("leave", "Only mentioned, leave him out")
def test_someone_whose_sex_is_not_known_is_they(): ...     # one mention, sex "U" → "leave them out", "they are"
def test_owner_dates_and_life_lines(): ...                 # "ABT 1920" → "about 1920"; life_line("1817", "1868") → "1817 to 1868"
def test_every_template_is_in_the_owner_words(): ...       # each QUESTION, WHY, ANSWERS label, SKIP, BANNER and effect, filled → words.problems == []
def test_problems_finds_whole_words_only():
    assert problems("Merge them") == ["merge"] and problems("It emerged") == []
    assert problems("He was printed twice.") == ["printed twice"]
    assert problems("Things to check") == ["things to check"]
def test_the_list_is_not_empty(): assert len(NEVER_SHOWN) >= 30
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app): people only mentioned, families, and the owner's questions`


---

### Task 3: Fixing, undo and the rebuild

**Delivers:** every change, the owner's or our team's, kept as a history that compiles onto the reviewed overlay, a tree rebuilt from it in a child process, and undo of any change in any order.

**Parts:** Task 3a, Task 3b, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL`.

#### Task 3a: The history and its compile

**Files:**
- Create: `book2tree_app/core/compile.py`
- Modify: `book2tree_app/core/history.py` (Task 1c made it holding only `Change`; this part adds the rest)
- Modify: `tests/conftest.py`: add `make_merged_book(root, records, *, merged=None, audit=())`, the shape of
  the pipeline's `tests/review/test_inferred_parent_cuts.py::make_book` (in `app/pipeline/backend/tests/`), including its merge-audit header
  `canonical_id,name,size,merged_ids,pages`.
- Test: `tests/test_history.py`, `tests/test_compile.py`

**Interfaces:**
- Produces (`history.py`):
```python
OWNER_KINDS = ("edit_person", "join", "not_same", "leave_out", "answer", "move_entry", "split")   # D33
TEAM_KINDS = OWNER_KINDS + ("set_parents", "set_spouse", "remove_marriage", "add_person")
EDITABLE = ("name", "birth_date", "birth_place", "christening_date", "christening_place",
            "death_date", "death_place", "burial_date", "burial_place")
FIELD_WORDS = {"birth_date": "birth date", "birth_place": "birthplace", ...}   # one entry per EDITABLE column
BY = {"owner": {"by": "owner", "byName": "You"}, "team": {"by": "team", "byName": "Our team"}}
class ChangeRefused(ValueError):
    detail: str                                   # the owner's words, sent as the 400 detail
@dataclass(frozen=True)
class Change:                                    # from Task 1c, unchanged
    seq: int; author: str; kind: str; params: dict; label: str; page: str; item: str; made: tuple[str, ...]
    created_at: datetime; undone_at: datetime | None; failed: str
def validate(kind: str, params: dict, *, author: str, people: Set[str], left_out: Set[str],
             rows: Mapping[str, Mapping[str, str]], entries: Mapping[str, Sequence[str]]) -> dict
                                                 # entries: person id → its entry ids, earliest page first
def label(kind: str, params: dict, *, author: str, names: Mapping[str, str], given: Mapping[str, str],
          sexes: Mapping[str, str], person_pages: Mapping[str, str], page_label: str,
          question: str = "", answer_label: str = "") -> str
def added_ids(seq: int, kind: str, params: dict) -> tuple[str, ...]    # f"added-{seq}-{i}", known at write time
def active(changes: Sequence[Change]) -> list[Change]                   # not undone, not failed, by seq
def newest_undoable(changes: Sequence[Change]) -> Change | None         # the newest active line
def dependents(changes: Sequence[Change], seq: int) -> list[Change]
def answered(changes) -> dict[str, str]          # item key → answer key, from active lines carrying an item
def left_out(changes) -> set[str]                # the people of active leave_out lines
```
- Parameters and labels by kind. The label is one plain sentence, exact; `{p}` is the page label (D38) of the
  line's page, `{pa}` and `{pb}` those of each person's first page (`person_pages`), and `{n}` is
  `to_check.number_word`. Names are the decided names, `{first}` the first given name. Lists of names hold at most
  three, then "and {k} more".

| kind | params | the owner's label | our team's label |
|---|---|---|---|
| `edit_person` | `{person, fields: {column: value}}`, columns ⊂ `EDITABLE` | `You fixed {name}'s {field words, joined with ", " and " and "} (page {p}).` | `Our team fixed {name}'s {field words} (page {p}).` |
| `join` | `{people: [≥2 ids], keep}` | `You said {a} (page {pa}) and {b} (page {pb}) are the same person.` | `Our team fixed {a} and {b}: the same person.` |
| `not_same` | `{a, b}` | `You said {a} and {b} are two people.` | `Our team fixed {a} and {b}: two people.` |
| `leave_out` | `{people: [..]}` | `You left {names} out of your tree.` | `Our team fixed your tree: left {names} out.` |
| `answer` | `{answer}` with the item set | `You answered “{answer label}” to “{question}”.` | `Our team answered “{answer label}” to “{question}”.` |
| `set_parents` | `{children: [..], father: id or "", mother: id or ""}` | — | `Our team fixed {children}'s parents.` (both `""`: `Our team fixed {child}'s parents: none known.`) |
| `set_spouse` | `{person, spouse, date?, place?}` | — | `Our team fixed {a}'s family: married to {b}.` |
| `remove_marriage` | `{a, b}` | — | `Our team fixed {a}'s family: not married to {b}.` |
| `add_person` | `{page, fields, father?, mother?, spouse?, child?}` (`fields` may hold `sex`) | — | with a link: `Our team fixed {linked}'s family: added {name} from page {p}.`; else `Our team fixed your tree: added {name} from page {p}.` |
| `split` | `{person, apart: [entry ids]}` | all but one apart: `You said {first}'s {n} places are {n} different people.`; else `You separated {k} people from {first}.` | all but one apart: `Our team fixed {first}: {n} people, one for each page.`; else `Our team fixed {first}: separated {k} people.` |
| `move_entry` | `{person, entries: [≥1 entry ids], to: id or ""}`; `{p}` is the first moved entry's page | one entry: `You moved {first} on page {p} to {to name}.`, or with `to` empty `You made {first} on page {p} a person of their own.`; more: `You moved {n} places for {first} to {to name}.` / `You made {n} places for {first} one person of their own.` | one entry: `Our team fixed {first} on page {p}: moved to {to name}.` / `Our team fixed {first} on page {p}: a person of their own.`; more: `Our team fixed {first}: moved {n} places to {to name}.` / `Our team fixed {first}: {n} places made one person of their own.` |

- `validate` raises `ChangeRefused` with exactly:
  - "That cannot be changed here." — a kind not in `OWNER_KINDS` from an owner, a kind in neither list, or a
    column not in `EDITABLE`;
  - "That person is not in your tree any more." — an id not in `people` and not made by an active line;
  - "That person was left out of your tree. Undo that first.";
  - "Choose two different people.";
  - "We made this person from one place in the book, so there is nothing to pull apart." — a `split` with
    `len(entries[person]) < 2`;
  - "Leave at least one place in the book with this person." — a `split` with every entry apart;
  - "That place is not with this person any more." — a `move_entry` naming an entry that is not in
    `entries[person]`, or no entry;
  - "These places are already a person of their own." — a `move_entry` with `to` empty and every entry of
    `person`;
  - "Tell us, and our team will move it." — a `move_entry` whose `to` is a person our team added (D25: an
    addition has no entries to group with);
  - "A person cannot be their own parent.";
  - "This person already has four marriages." — no empty `spouse_k_id` slot;
  - "They are parents of the same children. Move the children first." — `remove_marriage` of a couple that
    neither row names as husband or wife.
- `dependents(changes, seq)`: the active lines with a larger seq whose params name any id in `changes[seq].made`.
  The ids a line names are every string value under the keys `person`, `people`, `children`, `father`,
  `mother`, `spouse`, `child`, `a`, `b`, `keep`, `to`.
- An answer that acts is sent as the acting kind, with the item set and `params["answer"]` holding the answer key:
  "Yes, same person" is a `join`, "No, two people" a `not_same`, "Only mentioned, leave them out" a `leave_out`.
  "Family, keep them" is an `answer`. "Not sure, skip" writes nothing (D17). Every kind takes `answer` when an item
  is set; `answered` reads it.

- Produces (`compile.py`):
```python
def compile_overlay(draft: dict, changes: Sequence[Change], *, remap: Mapping[str, str],
                    rows: Mapping[str, Mapping[str, str]], header: Sequence[str], now: datetime) -> dict
```
  - `draft` is the draft overlay, deep-copied and never changed.
  - `remap` is the draft's grouping (`_draft/remap.json`, record id → person id).
  - `rows` is the draft's rows by id, with the last built rows behind them for ids the draft does not have.
  - `header` is `extracted-merged.csv`'s columns.

  It applies `active(changes)` in seq order, keeping its own `groups` (person id → entry ids, starting from the
  inverse of `remap`) and `alias` (an id a join left a person under → the `keep` it was made from, from each
  line's `made`). A cell's current value is the compile's own edit if there is one, else the row's.

  | kind | writes |
  |---|---|
  | `edit_person` | `entries[id]["edits"][column]` |
  | `add_person` | `adds += {"addId": i, "id": i, "image": page, **{c: "" for c in header}, **fields}` with `i` from `added_ids`, then the link it names as `set_parents` or `set_spouse` would write it |
  | `set_parents` | `father_id` / `mother_id` edits (`""` clears it); on an addition, the add itself |
  | `set_spouse` | the first empty `spouse_k_id` slot of `person`, with `marriage_k_date` / `marriage_k_place` |
  | `remove_marriage` | `droppedMarriages` in the shape `overlay.dropped_marriages` reads, for both people, each at the slot where they name the other |
  | `join` | all entries: one group, the union of the people's groups; with an addition: D25's move-onto; people already one person: nothing |
  | `split` | the entries left as one group, and each entry in `apart` a group of its own |
  | `move_entry` | the person's other entries as one group; the moved entries with `to`'s group as one group, or (`to` empty) the moved entries as one new group |
  | `leave_out` | for each person, `treeExcludes[id] = {"name": name, "verdict": "set", **BY[author], "at": now.isoformat()}` |
  | `not_same`, `answer` | nothing |

  Writing a group (D34): every entry of it gets `regroups[entry] = anchor`, where `anchor = min(group, key=dedup.merge._page_pos)`, the earliest-page entry, as `api/review_state/merges.py::save_bucket` keys a group; a group of one keys on itself. Every entry written is then taken out of `merges` (a group left with fewer than two members is dropped) and out of `unmerges` (an emptied key is dropped), as `_evict_legacy` does. `groups` follows: a new group is keyed by the id the line `made`, or `f"moved-{seq}"` until its first build.

- [ ] **Step 1: Write the failing tests**

```python
def test_refusals_use_the_owner_words(): ...                    # one case per ChangeRefused text above
def test_an_owner_cannot_send_a_team_kind():
    with pytest.raises(ChangeRefused, match="That cannot be changed here."):
        validate("set_parents", {"children": ["E"], "father": "G", "mother": ""}, author="owner", ...)
def test_labels():
    assert label("join", {"people": ["OSCAR-31", "OSCAR-34"], "keep": "OSCAR-34"}, author="owner", names=NAMES,
                 given=GIVEN, sexes=SEXES, person_pages={"OSCAR-31": "31", "OSCAR-34": "34"}, page_label="34") == (
        "You said Oscar (page 31) and Oscar Fenwick (page 34) are the same person.")
    assert label("set_parents", {"children": ["OSCAR-34"], "father": "GEORGE", "mother": "FRANCES"},
                 author="team", ...) == "Our team fixed Oscar Fenwick's parents."
    assert label("leave_out", {"people": ["OSCAR-P", "HAYES-P", "GARFIELD-P"]}, author="owner", ...) == (
        "You left Abbott, Barlow and Crane out of your tree.")
def test_every_team_label_starts_our_team(): ...               # a team label of every kind starts "Our team "
def test_every_label_and_refusal_is_in_the_owner_words(): ...  # a label of every kind, both authors, and every refusal → words.problems == []

def test_an_owner_may_move_a_place_and_say_all_different(): ...   # move_entry and split pass validate for author="owner"
def test_move_refusals(): ...   # an entry not with the person; to == person; to empty with every entry; to an addition
def test_move_labels():
    assert label("move_entry", {"person": "JASPER", "entries": ["J236"], "to": "HOLLIS"}, author="owner",
                 names=NAMES, given=GIVEN, sexes=SEXES, person_pages=PAGES, page_label="236") == (
        "You moved Jasper on page 236 to Jasper Reed Hollis.")
    assert label("move_entry", {"person": "JASPER", "entries": ["J236"], "to": ""}, author="owner", ...) == (
        "You made Jasper on page 236 a person of their own.")
    assert label("split", {"person": "JASPER", "apart": SIX_OF_SEVEN}, author="owner", ...) == (
        "You said Jasper's seven places are seven different people.")
def test_dependents_of_a_move_to_a_new_person():
    move = change(1, "move_entry", {"person": "W", "entries": ["W2"], "to": ""}, made=("W2",))
    edit = change(2, "edit_person", {"person": "W2", "fields": {"birth_date": "1920"}})
    assert [c.seq for c in dependents([move, edit], 1)] == [2]
def test_dependents_are_later_lines_naming_what_a_line_made():
    split = change(1, "split", {"person": "W", "apart": ["W2", "W3"]}, author="team", made=("W2", "W3"))
    edit = change(2, "edit_person", {"person": "W2", "fields": {"birth_date": "1908"}})
    other = change(3, "edit_person", {"person": "X", "fields": {"name": "X Y"}})
    assert [c.seq for c in dependents([split, edit, other], 1)] == [2]

def test_compile_never_changes_the_draft(): ...                 # the draft dict compares equal after compiling
def test_undo_is_a_compile_without_the_line():
    with_both = compile_overlay(draft, [split, edit], ...)
    undone = compile_overlay(draft, [split, replace(edit, undone_at=NOW)], ...)
    assert undone == compile_overlay(draft, [split], ...) != with_both

def test_compiled_keys_round_trip_through_the_console_readers(tmp_path):
    book = make_merged_book(tmp_path, RECORDS, merged=MERGED, audit=[("A1", ["A1", "A2"])])
    ov = compile_overlay(overlay.empty(), CHANGES_OF_EVERY_KIND, ...)
    overlay.save(overlay.overlay_path(book), ov)
    rows = {r["id"]: r for r in tree_source.tree_rows(overlay.people_csv(book))}
    assert rows["EDITED"]["birth_date"] == "1812"
    assert "added-4-0" in rows                                   # our team's addition
    assert overlay.effective_remap(book)["A2"] != overlay.effective_remap(book)["A1"]   # the split
    assert "LEFT-OUT" not in rows                                # leave_out
    with gedcom.without_a_model():
        built = tree_build.build(book)
    assert {"added-4-0", "EDITED"} <= set(built.individuals)

def test_join_of_two_people_is_one_person_carrying_both_pages(tmp_path): ...
def test_join_with_an_addition_moves_it_onto_the_other(tmp_path): ...   # D25: fields filled, page added, links re-pointed
def test_a_move_takes_a_place_to_another_person(tmp_path):
    # JASPER made from J133, J236, J304; HOLLIS made from H236 (his own entry)
    ov = compile_overlay(draft, [change(1, "move_entry", {"person": "JASPER", "entries": ["J236"], "to": "HOLLIS"})], ...)
    overlay.save(overlay.overlay_path(book), ov); remap = overlay.effective_remap(book)
    assert remap["J236"] == remap["H236"] and remap["J133"] == remap["J304"] != remap["J236"]
def test_a_move_to_a_new_person_stands_alone(tmp_path): ...   # J236 is with no other entry; J133 and J304 stay together
def test_a_move_holds_over_our_teams_regroup(tmp_path):
    # the draft overlay's `regroups` puts J133, J236 and J304 together, as our team's merge review saved it
    ...                                                          # after the move J236 is with H236, not with J133
def test_a_join_holds_over_our_teams_regroup(tmp_path): ...    # two regrouped people joined are one person
def test_written_groups_leave_merges_and_unmerges_as_the_console_does(tmp_path):
    # same overlay, same entries: the compile's merges/unmerges equal api.review_state.merges._evict_legacy's
    ...
def test_remove_marriage_drops_it_from_both_rows(tmp_path): ...
def test_leave_out_records_who_left_them_out(tmp_path): ...    # treeExcludes[id]["by"] is "team" for a team line
```
  If a round-trip assertion fails because a reader expects a field this plan does not list, read that reader and
  write the field it normalises. The readers are the contract; never change `overlay.py`.

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** both modules. `compile.py` imports `overlay` for its key names only, never for IO,
  and `dedup.merge._page_pos` for a group's anchor.
- [ ] **Step 4: Run, expect PASS** — these files. (`overlay.py` is the pinned pipeline's and is not changed.)
- [ ] **Step 5: Commit** — `feat(app): the history and its compile onto the overlay`


#### Task 3b: The rebuild

**Files:**
- Create: `book2tree_app/core/current.py`, `book2tree_app/rebuild_one.py`, `book2tree_app/builds.py`
- Test: `tests/test_current.py`, `tests/test_rebuild_one.py`, `tests/test_builds.py`

**Interfaces:**
- Produces (`current.py`):
```python
DRAFT_DIR = "_draft"; ROWS_NAME = "_current-rows.json.gz"; REMAP_NAME = "remap.json"; COUNTS_NAME = "_tree-counts.json"
def draft_dir(book: str) -> Path                       # config.EXTRACTED_DIR / book / DRAFT_DIR
def save_draft(book: str, rows: Sequence[Mapping[str, str]]) -> None
def draft_overlay(book: str) -> dict
def draft_remap(book: str) -> dict[str, str]
def draft_rows(book: str) -> list[dict]
def write_rows(book: str, rows: Sequence[Mapping[str, str]]) -> Path
def read_rows(book: str) -> list[dict]
def write_counts(book: str, built: TreeBuild) -> None    # {"people": len(built.individuals)}
def counts(book: str) -> dict | None
def page_lines(book: str, scan: str) -> list[str] | None # readable_lines of the page, None when it was not read
```
  - `save_draft` writes, under `draft_dir`:
    - `review-overlay.json`: the book's reviewed overlay;
    - `rows.json.gz`;
    - `remap.json` (`overlay.effective_remap(book dir)`).

    It raises if `draft_dir` already holds an overlay: the draft is written once.
  - `counts` is what the book's summary reads, so no summary opens a tree.
- Produces (`book2tree_app/rebuild_one.py`): `rebuild(uid: str, *, store, now) -> int` and `main(argv=None) -> int`
  (`--uid`; exit 0 when built, 2 when the build raised, with `f"{type(e).__name__}: {e}"` on stderr). The steps:
  1. Read the book (keep its `edits` as `edits_at_start`) and its changes.
  2. `ov = compile_overlay(draft_overlay, changes, remap=draft_remap, rows=draft rows over read_rows, header=…)`.
  3. `overlay.save(overlay_path(dir), ov)`.
  4. `with gedcom.without_a_model(): built = tree_build.build(dir)`.
  5. `tree_build.store(dir, built)`, then `write_rows(dir, built.rows)` and `write_counts(dir, built)`.
  6. For each active `join`, `split` and `move_entry` line with no `made`, read `overlay.effective_remap(dir)` and record the ids
     its people have now (`store.set_made`).
  7. `store.set_built(uid, max active seq, edits_at_start, "")`.

  It is the only writer of a customer book's `review-overlay.json`.
- Produces (`builds.py`):
```python
CHILD_TIMEOUT_S = 900
class BuildQueue:
    def __init__(self, store, settings, *, run: Callable[[str], tuple[bool, str]] = run_child): ...
    def start(self) -> None                 # one daemon thread; first queues every book store.books_behind() returns
    def request(self, uid: str) -> None     # coalesced per book
    def unchanged(self, uid: str) -> None   # a line that changes nothing in the tree was written (F1)
    def state(self, book: CustomerBook) -> dict   # {"building", "builtThrough": built_edits, "latest": edits, "error"}
    def drain(self, timeout: float) -> None # tests and shutdown
def run_child(uid: str) -> tuple[bool, str]  # [sys.executable, "-m", "book2tree_app.rebuild_one", "--uid", uid]
```
  - On `(False, err)` with active lines after `built_seq`, it:
    - calls `store.fail_changes(uid, those seqs, "This change could not be made.")`;
    - logs at ERROR with the book's uid and `err`;
    - requests the book again.
  - With no such lines it records `store.set_built(uid, book.built_seq, book.edits, err)` and stops, so it never
    loops.
  - The child's timeout is `CHILD_TIMEOUT_S`; the slowest measured tree-review build is 272.5 s.
  - `unchanged(uid)` (F1): a line that changes nothing in the tree has moved `edits`. When the book's
    `built_edits == edits - 1` (it was built through the line before), it calls `store.set_built(uid, book.built_seq,
    book.edits, book.build_error)` and starts no build. Any other book is behind already (a build is waiting or
    running for an earlier line), so it calls `request(uid)`, and that build takes the line in.

- [ ] **Step 1: Write the failing tests**

```python
def test_draft_is_written_once(tmp_book): ...                  # second save_draft raises
def test_rebuild_with_no_changes_keeps_the_reviewed_tree(store, tmp_merged_book): ...   # same individuals and families as the stored tree
def test_rebuild_applies_every_line_and_records_built_seq(store, tmp_merged_book): ...
def test_rebuild_records_what_a_split_made(store, tmp_merged_book): ...   # made == the split-off entries' person ids
def test_rebuild_records_what_a_move_made(store, tmp_merged_book): ...    # made == the person the moved entries now sit under
def test_changes_during_a_build_are_all_built(store):
    gate = threading.Event(); seen = []
    def run(uid): seen.append(latest_seq(store, uid)); gate.wait(); return True, ""
    q = BuildQueue(store, settings, run=run); q.start()
    add(store, 1); q.request(UID); add(store, 2); add(store, 3); q.request(UID); gate.set(); q.drain(5)
    assert seen == [1, 3]                                        # one build, then one more with both
def test_a_failed_build_keeps_the_tree_and_marks_the_lines(store, caplog): ...  # failed lines, second build without them, one ERROR naming the uid
def test_a_failure_with_nothing_new_does_not_loop(store): ...
def test_start_requeues_books_behind(store): ...
def test_an_undo_alone_puts_the_book_behind(store): ...      # built through seq 3; undo 2 → books_behind() names it; the next build drops 2
def test_page_lines_of_an_unread_page_is_none(tmp_book): ...
def test_a_line_that_changes_nothing_leaves_a_current_book_current(store):   # F1
    q = BuildQueue(store, settings, run=lambda uid: pytest.fail("no build"))
    add(store, 1); store.set_built(UID, 1, 1, "")
    add(store, 2, kind="not_same"); q.unchanged(UID)
    book = store.book_by_uid(UID); assert book.built_edits == book.edits and store.books_behind() == []
def test_a_line_that_changes_nothing_on_a_book_behind_gets_one_more_build(store): ...   # behind by one already →
                                                                                       # unchanged → one build, then current
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app): rebuild the tree from the history`


---

### Task 4: The download

**Delivers:** the family tree file, built from the current tree through one GEDCOM writer shared with the publish job.

**Parts:** Task 4a, Task 4b, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL`.

#### Task 4a: The family tree file's writer, from the pipeline's own functions

**Files:**
- Create: `app/backend/src/book2tree_app/core/ged.py`
- Test: `app/backend/tests/test_ged.py`

**Interfaces:**
- Produces:
```python
def ged_text(book: str, individuals, families, *, title: str, authors: list[str], head_note: str = "") -> str
def note_lines(text: str) -> list[str]     # ["1 NOTE …", "2 CONC …", …]
```
  - `ged_text` is the text half of the pipeline's `scripts/run_publish.py::write_ged`. It calls the same functions in
    the same order and changes none of them: `gedcom.with_standard_places(individuals, families,
    place_standardize.standard_place_names(book))`, then `gedcom.serialize(…, source_title=title,
    source_author=citations.author_text(authors))`, then each `gedcom.validate_gedcom` warning logged at WARNING
    with the book.
  - A non-empty `head_note` goes into the header as `note_lines(head_note)`, directly after the header's `1 DATE`
    line, which is the line before the first `0 ` line after `0 HEAD` (the pipeline writes `0 @S1@ SOUR` there).
    The pipeline's `serialize` takes no note, and this plan changes nothing in the pipeline (F4).
  - `note_lines` puts at most 200 characters on a line: `1 NOTE` first, then `2 CONC`. It never splits at a space,
    since a reader may drop a space at either end of a CONC line.

- [ ] **Step 1: Write the failing tests**

`small_build` is a stored-tree-shaped object (`individuals`, `families`) of three made-up people, built with the
pipeline's `gedcom` dataclasses.

```python
def pinned_run_publish():
    """The publish job's script, from the pinned pipeline. A module loaded by path must be in sys.modules
    before it runs, or its dataclasses fail."""
    spec = importlib.util.spec_from_file_location("run_publish_pinned", config.SCRIPTS_DIR / "run_publish.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

def test_with_no_note_it_writes_what_the_publish_job_writes(small_build):
    _, text = pinned_run_publish().write_ged("bk", Path("x"), small_build, title="T", authors=["A. Writer"])
    assert ged_text("bk", small_build.individuals, small_build.families, title="T", authors=["A. Writer"]) == text

def test_the_note_sits_in_the_header(small_build):
    lines = ged_text("bk", small_build.individuals, small_build.families, title="T", authors=[],
                     head_note="Made by book2tree.").splitlines()
    i = lines.index("1 NOTE Made by book2tree.")
    assert lines[i - 1].startswith("1 DATE") and lines[i + 1] == "0 @S1@ SOUR"

def test_the_note_is_the_only_difference(small_build):
    args = ("bk", small_build.individuals, small_build.families)
    plain = ged_text(*args, title="T", authors=[]).splitlines()
    noted = ged_text(*args, title="T", authors=[], head_note="word " * 90).splitlines()
    i = noted.index(next(ln for ln in noted if ln.startswith("1 NOTE word")))
    n = len(note_lines("word " * 90))
    assert n >= 3 and noted[:i] + noted[i + n:] == plain
    assert validate_gedcom("\n".join(noted)) == validate_gedcom("\n".join(plain))

def test_a_long_note_splits_inside_a_word():
    text = ("genealogy " * 60).strip()
    lines = note_lines(text)
    assert len(lines) >= 3 and lines[0].startswith("1 NOTE ") and all(ln.startswith("2 CONC ") for ln in lines[1:])
    assert all(len(ln) <= 207 for ln in lines)
    pieces = [ln.split(" ", 2)[2] for ln in lines]
    assert all(not p.startswith(" ") and not p.endswith(" ") for p in pieces)
    assert "".join(pieces) == text
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS** — this file. `git -C app/pipeline status --porcelain` prints nothing.
- [ ] **Step 5: Commit** — `feat(app): the family tree file's writer, from the pipeline's own functions`


#### Task 4b: The family tree file

**Files:**
- Create: `book2tree_app/core/deliverables.py`
- Test: `tests/test_deliverables.py`

**Interfaces:**
- Consumes: `ged.ged_text` (Task 4a), `tree_build.stored`, `upload_gate.asserted_title_and_authors`
  (authors only).
- Produces:
```python
class NoStoredTree(LookupError): ...
def file_note(*, title: str, made: date) -> str
def gedcom_text(book: str, *, title: str, today: date) -> str
def file_name(title: str) -> str
```
  - `file_note`, exactly: `"Made by book2tree on {d} from “{title}”, and checked by our team. Every person cites the page they came from."`
    `{d}` is in `"23 December 2026"` style, the month `words.MONTH_NAMES` gives (F5).
  - `gedcom_text` reads `tree_build.stored(dir)` (raising `NoStoredTree` when absent) and writes it with
    `ged_text(..., head_note=file_note(...))`. People left out are not in the stored tree (D12), so nothing is
    filtered here.
  - `file_name`: `title_slug(title)` plus `".ged"`.

- [ ] **Step 1: Write the failing tests**

```python
def test_file_note_words():
    assert file_note(title="The Fenwick Family History", made=date(2026, 12, 23)) == (
        "Made by book2tree on 23 December 2026 from “The Fenwick Family History”, and checked by our team. "
        "Every person cites the page they came from.")
def test_the_file_holds_the_stored_tree(tmp_merged_book): ...        # every individual of tree_build.stored, no more
def test_a_person_left_out_is_not_in_the_file(tmp_merged_book): ...  # a rebuild with a leave_out line → their name absent
def test_no_stored_tree_raises(tmp_book): ...
def test_the_note_is_in_the_owner_words(): ...                       # words.problems(file_note(...)) == []
def test_file_name(): assert file_name("The Fenwick Family History") == "The-Fenwick-Family-History.ged"
```
  `title_slug` keeps the title's case; that is its real output at the pinned commit (F8).

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app): the family tree file, built from the current tree`


---

### Task 5: Making a workbench book

**Delivers:** the ops script that makes a workbench book from a book our team's review approved (the review gate, the copy, the owner's questions, the two links), and the subcommands for Tell us messages, links and removal.

**The task is done when** its tests pass: `app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL`.

**Files:**
- Create: `book2tree_app/core/draft.py`, `book2tree_app/workbench_book.py`
- Test: `tests/test_draft.py`, `tests/test_workbench_book.py`

**Interfaces:**
- Produces (`draft.py`):
```python
REQUIRED = ("extracted.csv", "extracted-merged.csv", MERGE_AUDIT_FILENAME)
PREFIXES = ("extracted", "ocr", "images")      # EXTRACTED_DIR first (D6), then OCR_OUTPUT_DIR, IMAGES_DIR
class NotReady(ValueError): ...
def book_prefixes(dir_name: str) -> list[Path]    # [config.EXTRACTED_DIR / d, config.OCR_OUTPUT_DIR / d, config.IMAGES_DIR / d]
def book_files(dir_name: str) -> list[Path]       # [place_standardize.audit_path(d)]: stage 49's place answers (F2)
def review_refusals(dir_name: str, *, same_person: upload_gate.SamePerson) -> list[str]
def check_source(dir_name: str) -> None          # raises NotReady naming each missing file, or "no stored tree"
def make_draft(dir_name: str) -> list[Item]      # the questions, ordered (D17)
```
  - `book_files` names the book's files that live outside its prefixes, in `OUTPUT_DIR/<book>/`. Its docstring
    says why: the approved version's digest (`upload_gate.tree_version`) covers the place answers, so a copy
    without them is a tree nobody approved, and the family tree file names its places by them.
  - `review_refusals` asks the upload gate's rules (D6), through its own functions and nothing copied:
    `upload_gate.book_overlay(dir)`, then `approval_refusals(ov, same_person=same_person)`, then
    `hold_refusal(machine_hold.read(dir))`, then `version_refusals(approved_version(ov), tree_version(dir, built))`
    with `built = tree_build.stored(dir)` (a `current` of None when no tree is stored). A file that cannot be read
    is itself a refusal, naming the file and the exception, never an empty answer (the pipeline's CLAUDE.md: a confidently wrong
    cause costs more than no cause). It never asks the FamilySearch ledger.
  - `make_draft`, through the storage facade only:
    1. `rows = tree_source.tree_rows(overlay.people_csv(dir))`; `built = tree_build.stored(dir)`; the readable
       text of every scan a row cites.
    2. The pairs: `printed_twice`, then `numbered_under` and `over_the_page` with the people already paired as
       `taken`, then `same_name_nearby` with the pairs so far as `taken`.
    3. The mentions: `only_mentioned.mentions(rows, texts, kept=kept_by_role_filter(<the role filter's audit, or
       none>, overlay.effective_remap(dir)))`.
    4. `to_check.write(dir, ordered(build_items(...)))`.
    5. `current.save_draft(dir, rows)`, `current.write_rows(dir, rows)`, `current.write_counts(dir, built)`.
- Produces (`book2tree_app/workbench_book.py`): `main(argv=None) -> int`, with six subcommands. `make`, `link`,
  `answered` and `remove` are dry runs that print what they would do, until `--apply`.
  - `make --source <dir> --title <title> --profile <ops profile> [--apply]`:
    1. Refuses when `store.book_by_dir(dir)` exists ("A workbench book already uses <dir>; remove it first.").
    2. Refuses unless `config.STORAGE_BACKEND == "s3"` ("make copies between buckets: STORAGE_BACKEND must be
       s3."). With boto3 on the named profile, lists every key under `key_for(p)` for each of `book_prefixes(dir)`
       in the internal bucket and prints the count per prefix, zeros included, then `key_for(p)` and 1 or 0 for
       each of `book_files(dir)`. The dry run stops here.
    3. Copies the `EXTRACTED_DIR` prefix and the `book_files(dir)` the internal bucket holds with `copy_object` to
       `config.S3_BUCKET`, printing copied and failed counts. It never writes the internal bucket. Both are copied
       before the review is asked, because the approved version's digest covers the place answers (F2).
    4. `review_refusals(dir, same_person=api.store.same_person)` (as `run_publish._same_person` hands it in). With
       any refusal it prints "Our team's review has not approved this book:" and each refusal on its own line,
       then goes to step 8.
    5. `check_source(dir)`; then copies the `OCR_OUTPUT_DIR` and `IMAGES_DIR` prefixes the same way.
    6. `make_draft(dir)`. It prints the count of every kind, zeros included, then every question on one line:
       its kind, `to_check.question_text`, `why_text` (labels from `labels.page_labels`), its people's names,
       and the `Pair.why` of a pair. The team reads them before the owner's link is sent (D17).
    7. Two links, `new_link()` each: `store.add_book(CustomerBook(uid=uuid4().hex, dir_name=dir, title=title,
       pages=<images listed>, link_hash=<owner hash>, team_link_hash=<team hash>, created_at=now))`. It prints
       "Owner's link: …" and "Team link: …" once each. Only the hashes are kept.
    8. Any failure or refusal after step 3 starts deletes every copied prefix (`storage.delete_prefix`) and every
       `book_files(dir)` that exists (`storage.delete`), adds no book, and exits 1 naming the failure (D18).
  - `link --uid <uid> [--team] [--apply]`: `replace_link` with a new hash for the owner, or for the team with
    `--team`, then prints the new link.
  - `messages [--uid <uid>] [--all]`: the open messages (every message with `--all`), newest first, one block
    each: id, the book's title and uid, the time, the person's name and the page label (or "none"), the text, and
    the note once answered.
  - `answered <id> --note <text> [--apply]`: `answer_message`.
  - `remove --uid <uid> [--apply]`: deletes `book_prefixes(dir)` and `book_files(dir)` in the customer bucket,
    exits 1 if `storage.list_keys` still finds any key under a prefix or `storage.exists` finds a file, then
    `store.remove_book` (D15). It prints the deleted counts; the dry run prints the counts it would delete.
  - `list`: one line per book with uid, title, directory, created date, active changes (the owner's and our
    team's), and open messages.

  At start it calls `assert_customer_environment` with the four arguments the app passes (Task 1d), so a
  pipeline `.env` stops the script as it stops the app.

- [ ] **Step 1: Write the failing tests** (a moto S3 with two buckets for the script)

```python
def test_review_refusals_name_every_missing_approval(tmp_merged_book):
    # an overlay with a reviewer's approval and no lead's, and no tree-review approval
    reasons = review_refusals(DIR, same_person=lambda a, b: a == b)
    assert any("no lead approved its merge review" in r for r in reasons)
    assert any("no lead approved its tree review" in r for r in reasons)
def test_a_tree_changed_since_approval_is_refused(tmp_merged_book): ...   # approved digest ≠ stored → "not the approved version"
def test_an_approved_book_passes(tmp_merged_book): ...                    # both reviews approved, digest equal → []
def test_an_unreadable_review_file_is_a_refusal_not_a_pass(tmp_merged_book): ...
def test_check_source_names_what_is_missing(tmp_book): ...       # no merge-audit.csv, no stored tree → both named
def test_make_draft_writes_the_questions_the_draft_and_the_counts(tmp_merged_book): ...
def test_make_copies_only_that_book_and_never_writes_the_source(two_buckets, store): ...
    # source keys for two books → the customer bucket holds one book's three prefixes and its place answers;
    # the internal bucket is byte-identical
def test_the_place_answers_are_copied_before_the_review_is_asked(two_buckets, store, monkeypatch): ...
    # review_refusals patched to record storage.exists(audit_path(DIR)) when called → True (F2)
def test_an_approved_book_whose_place_answers_are_missing_is_refused(two_buckets, store, capsys): ...
    # no places-standardized.csv in the internal bucket → "not the approved version" printed, exit 1, nothing left
def test_a_book_the_review_has_not_approved_copies_no_pages(two_buckets, store, capsys): ...
    # review_refusals → ["…"]: no key under its prefixes and no place answers in the customer bucket, the refusal
    # printed, exit 1
def test_make_refuses_a_book_already_made(two_buckets, store): ...
def test_a_failed_draft_leaves_nothing_behind(two_buckets, store, monkeypatch): ...
    # make_draft raises → no key under the book's prefixes, no place answers, store.books() == [], exit 1
def test_make_prints_two_links_that_open_the_book_as_owner_and_team(two_buckets, store, capsys): ...
def test_make_prints_every_kind_with_zeros(two_buckets, store, capsys): ...   # "over_the_page: 0" printed
def test_dry_run_copies_nothing(two_buckets, store): ...
def test_link_team_leaves_the_owners_sessions(store): ...
def test_messages_and_answered(store, capsys): ...              # an open message listed; answered --apply → gone from the open list
def test_remove_leaves_nothing(two_buckets, store): ...          # prefixes empty, place answers gone; book, changes, messages and sessions gone
def test_make_refuses_local_storage(store, monkeypatch, capsys): ...   # STORAGE_BACKEND "local" → the message, exit 1, nothing read
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.** `draft.py`'s first docstring line points to `app/README.md`.
- [ ] **Step 4: Run, expect PASS** — these files, then the whole `app/py -m pytest app/backend/tests -q` (Task 1d's guard: nothing here imports a model client).
- [ ] **Step 5: Commit** — `feat(app): make a workbench book from a reviewed book`


---

### Task 6: The routes

**Delivers:** every route the screens call: the book, its images and its file; people, search, questions, pages and changes; changes, undo and Tell us.

**Parts:** Task 6a, Task 6b, Task 6c, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL`.

#### Task 6a: The book routes

**Files:**
- Create: `book2tree_app/views.py`, `book2tree_app/routers/books.py`
- Test: `tests/test_book_routes.py`

**Interfaces:**
- Consumes: `guest.guest_scans(dir)` (the scans' order only), `labels.page_label`,
  `data.page_image_variant_path(dir, scan, variant)`, `data.page_image_url`,
  `deliverables.*` (Task 4b), `current.counts` (Task 3b), `deps.owned_book` (Task 1d).
- Produces (`views.py`): `book_json(book) -> dict` with keys `uid, title, pages, createdAt, people` (`people` from
  `current.counts(dir)`). It never carries the directory name or a link hash.
- Routes (all `Depends(require_session)`, then `owned_book`):
  - `GET /api/books/{uid}` → `book_json`;
  - `GET /api/books/{uid}/pages/{scan}/image?variant=thumb|preview|full` → as
    `api/routers/books.py::get_page_image` does: a 302 to `data.page_image_url(img)` on S3 (with
    `Cache-Control: no-store`), a `FileResponse` locally, 404 when there is no scan (D14);
  - `GET /api/books/{uid}/files/gedcom` → `gedcom_text` as an attachment, with `Content-Disposition` from
    `file_name`.
- Every call into `guest`, `data` or the library takes `book.dir_name`, never the uid.
- No route asks `data.book_ids()` (TTL-cached for 15 s in this process, while `workbench_book` adds books from
  another box): the customer store says which books exist, and the image and file helpers take the directory
  name directly, so a book made a moment ago is served at once. *(As built: the first build's way, which needs no
  cache retry; the test asserts `data.book_ids` is never called.)*

- [ ] **Step 1: Write the failing tests**

```python
BOOK_ROUTES = ["", "/pages/21/image", "/files/gedcom"]

@pytest.mark.parametrize("suffix", BOOK_ROUTES)
def test_someone_elses_book_reads_as_missing(client_bob, ann_book, suffix):
    other = client_bob.get(f"/api/books/{ann_book.uid}{suffix}")
    unknown = client_bob.get(f"/api/books/{'0' * 32}{suffix}")
    assert other.status_code == unknown.status_code == 404 and other.json() == unknown.json()

def test_book_json_never_carries_the_directory_or_a_link(book): ...
def test_the_file_is_an_attachment_named_for_the_book(...): ...   # Content-Disposition holds file_name(title)
def test_image_served_locally_after_the_book_check(...): ...      # local backend → 200 image/jpeg; Bob → 404
def test_a_book_made_meanwhile_is_served_without_the_console_book_list(...): ...  # data.book_ids never called
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS** — this file, then `tests/test_app_isolation.py`.
- [ ] **Step 5: Commit** — `feat(app): the book routes`


#### Task 6b: The workbench read routes

**Files:**
- Create: `book2tree_app/workbench_views.py`, `book2tree_app/routers/workbench.py`
- Modify: `book2tree_app/app.py` (create and start the `BuildQueue` on startup as `app.state.builds`, so every
  response here can carry its state)
- Test: `tests/test_workbench_views.py`, `tests/test_workbench_routes.py`

**Interfaces:**
- Consumes: `tree_build.stored`, `current.*`, `to_check.read`, `to_check.question_text`, `why_text`,
  `answers_of`, `SKIP`, `effect_text`, `banner_reason`, `for_family`, `named`, `words.pronouns`, `words.life_line`,
  `words.owner_date`, `shape.kin`, `shape.circle`, `history.*`, `guest.guest_scans` (the scans' order), `labels.page_labels`, `overlay.effective_remap`,
  `overlay.person_records`, `dedup.pipeline.merge_records`, `BuildQueue.state`.
- One in-process cache per book, keyed by the stored tree's `built_at` and the newest change's seq, holds the
  current tree, its rows, `kin`, and the search index. A new build or a new line replaces it. Nothing else is
  cached.
- Routes (all `Depends(require_session)`, then `owned_book`). Each response carries
  `"build": BuildQueue.state(...)`.

| route | answer |
|---|---|
| `GET /api/books/{uid}/workbench` | `{undo: ChangeJSON or null, build}`; `undo` is `history.newest_undoable` |
| `GET /api/books/{uid}/search?q=&offset=&limit=` | `{total, people: [PersonRow]}`, `limit` 50 by default |
| `GET /api/books/{uid}/people/{pid}` | `PersonJSON` |
| `GET /api/books/{uid}/people/{pid}/entries` | `{person: {id, name, first, sex}, places: [PlaceJSON]}`, earliest page first, for screen 8 |
| `GET /api/books/{uid}/together?after=&limit=` | `{people: [{id, name, places}], next}`: every person made from two or more entries, most entries first, then `group`, then id (D34); `limit` 50; `next` is the cursor for the following page or null. No total |
| `GET /api/books/{uid}/places?q=&offset=&limit=` | `{total, places: [PlaceJSON]}`: every entry in the book whose name forms or page label match, ordered by folded name, then page; for "Add a place" |
| `GET /api/books/{uid}/compare?a=&b=` | `ItemJSON` with `kind` `"same_person_as"` and `key` `""`: the pair as an "Is this the same person?" card, for Same person as… |
| `GET /api/books/{uid}/pages` | `[{scan, label}]`, in scan order |
| `GET /api/books/{uid}/pages/{scan}` | `{scan, label, lines, rows: [PersonRow], prev, next}`. `lines` is `current.page_lines`, null for a page we could not read; `prev` and `next` are `{scan, label}` or null |
| `GET /api/books/{uid}/changes` | `{changes: [ChangeJSON]}`, newest first |

- The JSON shapes (`workbench_views.py`):
  - **PersonJSON:** `{id, name, first, sex, life, facts, parents, spouses, children, entries, leftOut, quote,
    questions}`.
    - `life` is `words.life_line`. `first` is the first word of the decided given name.
    - `facts`: `[{kind, date, place, spouse, page: {scan, label} or null}]`, `kind` in `born`, `christened`,
      `married`, `died`, `buried`. `born` is always there, its `date` `""` when the book gives none; the others
      only when known. Each `married` fact names its `spouse`. Dates are `words.owner_date`.
    - `parents`, `spouses`, `children`: relatives, `{id, name, sex, printed, workedOut}`. `printed` is false for a
      relative the book did not name. `workedOut` is true for a link the pipeline worked out rather than read
      (the pipeline's CLAUDE.md: labelled "inferred" in the `.ged`); read how tree review marks an inferred parent
      (`docs/console/tree-review.md`) and use the same field.
    - `entries` is the number of entries the person is made from. `leftOut` is the seq of the active `leave_out`
      line naming them, or null.
    - `quote`: the person's first page as a `Quote`, the given name marked, with no caption.
    - `questions`: `{about: name, items: [ItemJSON]}`, the items `to_check.for_family` keeps for
      `shape.circle(kin, pid)` among those still open (D17, D23).
  - **ItemJSON:** `{key, kind, question, why, quotes: [Quote], answers: [{key, label}], effect, banner, people:
    [{id, name, first}], state}`.
    - `question`, `why`, `effect`, `banner` are `to_check.question_text`, `why_text`, `effect_text`,
      `banner_reason`, with today's names and `labels.page_labels`; `answers` is
      `answers_of(item, sexes)` followed by `SKIP`.
    - `state` is `"open"`, `"answered"` or `"changed"`. `"changed"` is D23: one of its people is left out, or is
      no longer in the tree under that id. Only open items reach a person's `questions`.
  - **Quote:** `{scan, label, text, marks: [phrase], caption: {name, line} or null}`.
    - `text` is the paragraph of the page's readable lines (consecutive non-blank lines, a line ending in `-`
      joined to the next word) that holds the first mark, folded; it is cut to at most 300 characters around
      that mark, with "…" at a cut end.
    - A pair has one quote per person, each marking the person's first given name, with the caption `{name,
      line: who_line}`. An `only_mentioned` item has one quote, from the anchor's page, marking the last word
      of each mentioned name, with no caption.
  - `relation_line(pid) -> str`, exactly: "son of {father} and {mother}" ("daughter of", or "child of" when the
    sex is not known; one parent: "son of {parent}"); else "husband of {spouse}" ("wife of", "married to"); else
    "father of {first child}" ("mother of", "parent of") plus " and {n} more"; else `""`.
  - `who_line(pid) -> str`: the parents' clause when a parent is known; else the spouse's clause and the
    children's clause, joined with ", " ("husband of Ida Marsh, father of Lena"); else "page {label}".
  - **PersonRow:** `{id, name, line, page, group}`. `line` joins `words.life_line` and `relation_line` with
    " · ", leaving out an empty one, and is "page {label}" when both are empty ("died about 1920 · husband of
    Ida Marsh"). `page` is the label of their first page. `group` is the folded decided name.
  - **PlaceJSON:** `{entry, person, personName, personPlaces, scan, label, quote, caption, ownEntry}`. `quote` is
    a `Quote` of the entry's page marking the entry's given name, with no caption. `caption` is the entry's own
    link in its row: "a child of {father} and {mother}" (one parent: "a child of {parent}"), else "married to
    {spouse}", else "named on this page", the names being the people those ids sit under now. `ownEntry` is
    `{id, name}` or null (below).
  - **ChangeJSON:** `{seq, author, kind, label, page, at, undoneAt, failed, canUndo}`. `canUndo` is false when the
    line is undone or failed.
- Search, for the Find a person box and the first screen:
  - it matches the decided name and every name form (folded), any event place, a four-digit year in any date,
    and a page label (D38);
  - it is ordered by `group`, then birth year, so people with one name sit together (the spec: "People with the
    same name are listed together").
- Entries: the person's entries are `overlay.person_records(effective_remap(dir), pid)`, read from `extracted.csv`
  the merge's way (`merge_records`). Never key a row on its printed id alone (the pipeline's CLAUDE.md).
  - `ownEntry` is another person on that page whose name starts with that given name and who has a printed
    number; screen 8 offers them first when the place is moved.
- The people put together and the places index are built from the current overlay's `effective_remap` and
  `extracted.csv` (`merge_records`), and live in the per-book cache with the tree.
- A page's rows are the current tree's people whose pages (`source_images or [image]`) include the scan, in the
  order of their rows.

- [ ] **Step 1: Write the failing tests**

```python
WORKBENCH_ROUTES = ["/workbench", "/search?q=x", "/people/P1", "/people/P1/entries", "/compare?a=P1&b=P2",
                    "/pages", "/pages/0050", "/changes", "/together", "/places?q=x"]

@pytest.mark.parametrize("suffix", WORKBENCH_ROUTES)
def test_someone_elses_workbench_reads_as_missing(client_bob, ann_book, suffix): ...   # same 404 and body as an unknown uid

def test_a_person_shows_at_most_three_questions_about_their_family(...): ...   # five open items on one family → three
def test_a_question_answered_or_changed_is_not_shown(...): ...   # a not_same line, or a join made through Same person as…
def test_a_pair_card_quotes_each_line_with_who_they_are(...):
    item = person(client, "OSCAR-34")["questions"]["items"][0]
    assert item["question"] == "Is this the same person?"
    assert [q["label"] for q in item["quotes"]] == ["31", "34"]
    assert item["quotes"][0]["caption"]["line"] == "son of Henry Amos Fenwick and Ada Moss"
    assert item["quotes"][1]["caption"]["line"] == "husband of Ida Marsh, father of Lena"
    assert [a["label"] for a in item["answers"]] == ["Yes, same person", "No, two people", "Not sure, skip"]
def test_the_mention_card_shows_on_the_anchors_page(...): ...   # Mabel's questions hold "Family, or only mentioned?"
def test_born_is_always_a_fact(...): ...                        # no birth date → {"kind": "born", "date": ""}
def test_an_unnamed_child_is_not_printed(...): ...              # printed false
def test_search_finds_names_places_years_and_page_labels(...): ...
def test_search_puts_people_with_one_name_together(...): ...    # two Oscar Fenwicks next to each other
def test_search_rows_read_as_the_spec(...): ...                 # "died about 1920 · husband of Ida Marsh"
def test_a_page_we_could_not_read_has_no_lines(...): ...
def test_entries_read_the_merge_way(...): ...       # two entries with one printed id on different pages stay two
def test_together_lists_most_places_first_with_no_total(...): ...   # Jasper (7) before Nell (5); no "total" key
def test_together_leaves_out_people_from_one_place(...): ...
def test_a_place_carries_its_caption_and_own_entry(...):
    p = places(client, "JASPER")[1]
    assert p["label"] == "236" and p["caption"] == "a child of Jasper Otis Hollis and Nora Belle Quist"
    assert p["ownEntry"]["name"] == "Jasper Reed Hollis"
def test_places_search_finds_an_entry_anywhere_in_the_book(...): ...
def test_every_shown_string_is_in_the_owner_words(...): ...   # D29: questions, whys, answers, effects, captions,
                                                              # person rows, facts and change labels of a fixture book → words.problems == []
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app): the workbench's read routes`


#### Task 6c: Changes, undo and Tell us (the write routes)

**Files:**
- Create: `book2tree_app/routers/changes.py`
- Test: `tests/test_change_routes.py`

**Interfaces:**
- Consumes: `history.validate`, `history.label`, `history.added_ids`, `history.dependents`, `history.left_out`,
  `to_check.question_text`, `store.add_change`, `store.undo_changes`, `store.add_message`,
  `store.count_messages`, `BuildQueue.request`, `BuildQueue.unchanged` (Task 3b).
- Routes (all `Depends(require_session)` and `require_write_header`, then `owned_book`):
  - `POST /api/books/{uid}/changes {kind, params, item?}`:
    - validates against the current tree, the people made by active lines and the people left out, with the
      session's author (D33);
    - writes the line with the session's author, its label (`history.label`, with the item's `question_text` and
      answer label when it carries an item) and the ids it adds;
    - requests a build, except for `not_same` and `answer` (`NO_BUILD`), which change nothing in the tree and call
      `BuildQueue.unchanged(uid)` instead, so a current book stays current (F1);
    - answers 201 `{"change": ChangeJSON, "build": …}`. A `ChangeRefused` is 400 `{"detail"}`.
  - `POST /api/books/{uid}/changes/{seq}/undo {withDependents: bool}`:
    - 200 `{"undone": [seqs], "build": …}`;
    - with dependents and `withDependents` false: 409 `{"detail": "Undoing this also undoes {n} later changes
      that depend on it.", "dependents": [ChangeJSON]}`, with "1 later change that depends on it." for one;
    - 404 `{"detail": "No such change."}`;
    - 409 `{"detail": "This change was already undone."}`;
    - 409 `{"detail": "This change could not be made."}` for a failed line, which is not in force.
  - `POST /api/books/{uid}/messages {text, person?, page?}` → 201 `{"id"}`. Refusals:
    - 400 "Write a few words first." when the text is empty after trimming;
    - 400 "That is too long. Keep it under 2,000 characters.";
    - 400 "That person is not in your tree any more." for an unknown person, and "No such page." for an unknown
      scan;
    - 429 "You have sent 20 messages today. Write again tomorrow." at `MESSAGES_PER_DAY` in the past 24 hours.

- [ ] **Step 1: Write the failing tests**

```python
WRITE_ROUTES = [("/changes", {"kind": "not_same", "params": {"a": "P1", "b": "P2"}}), ("/changes/1/undo", {}),
                ("/messages", {"text": "x"})]

@pytest.mark.parametrize("suffix,body", WRITE_ROUTES)
def test_someone_elses_book_takes_no_change(client_bob, ann_book, suffix, body): ...   # same 404 as unknown; store unchanged

def test_an_owner_session_cannot_send_a_team_kind(client, store):
    r = client.post(f"/api/books/{uid}/changes", headers=H,
                    json={"kind": "set_parents", "params": {"children": ["E"], "father": "G", "mother": ""}})
    assert r.status_code == 400 and r.json() == {"detail": "That cannot be changed here."}
    assert store.changes(uid) == []
def test_a_team_session_writes_team_lines(team_client, store): ...   # set_parents → 201; the line's author is "team"
                                                                     # and its label starts "Our team fixed"
def test_a_change_is_written_labelled_and_built(client, store, builds): ...
def test_not_same_and_answer_request_no_build(client, builds): ...
    # both 201; builds.requested == []; builds.unchanged_calls == [uid, uid] (F1)
def test_a_line_that_changes_nothing_keeps_a_current_book_current(client, store): ...
    # the real BuildQueue with a recording run: a built book, then not_same → the response's
    # build.builtThrough == build.latest, and no build ran (F1)
def test_a_failed_line_cannot_be_undone(client, store): ...   # 409 "This change could not be made."; still failed
def test_an_owner_moves_a_place(client, store, builds): ...   # move_entry → 201, author "owner", label
                                                              # "You moved Jasper on page 236 to Jasper Reed Hollis.", one build
def test_a_refusal_is_400_in_the_owner_words(client): ...
def test_undo_with_dependents_asks_first_then_undoes_both(client, store):
    r = client.post(f"/api/books/{uid}/changes/1/undo", json={"withDependents": False}, headers=H)
    assert r.status_code == 409 and [d["seq"] for d in r.json()["dependents"]] == [2]
    assert store.changes(uid)[0].undone_at is None
    r = client.post(f"/api/books/{uid}/changes/1/undo", json={"withDependents": True}, headers=H)
    assert r.json()["undone"] == [1, 2]
def test_the_owner_can_undo_a_team_line(client, store): ...
def test_a_message_keeps_the_person_and_page(client, store): ...
def test_the_21st_message_in_a_day_is_refused(client, store): ...   # 429 with the exact detail
def test_an_empty_message_is_refused(client): ...
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS** — this file, then `tests/test_app_isolation.py` (still green: every new route is under `/api/books`).
- [ ] **Step 5: Commit** — `feat(app): changes, undo and Tell us`


---

### Task 7: The frame, My tree and The book

**Delivers:** the second frontend build, opening a book from its link, the frame every screen shares (three tabs, Find a person, Undo, the keys, the owner-words check), the first screen ("Your family tree is ready"), and The book.

**Parts:** Task 7a, Task 7b, Task 7c, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `cd app/frontend && npx vitest run && npm run build`.

#### Task 7a: Frontend scaffold, opening a book, and the frame

**Files:**
- Create, in `app/frontend/`:
  - `package.json`, `package-lock.json` (from `npm install`), `index.html`, `vite.config.ts`, `tsconfig.json`,
    `tsconfig.node.json`, `eslint.config.js`, `.gitignore` (`node_modules`, `dist`, `dist.new`, `dist.prev`);
  - `src/main.tsx`, `App.tsx`, `api.ts`, `ApiError.ts`, `types.ts`, `session.tsx`, `format.ts`, `copy.ts`,
    `styles/workbench.css`;
  - `src/test/setup.ts` (`import "@testing-library/jest-dom/vitest"`), `src/test/ownerWords.ts`;
  - `src/screens/Open.tsx`;
  - `src/workbench/WorkbenchLayout.tsx`, `FindBox.tsx`, `PeopleResults.tsx`, `UndoButton.tsx`, `keys.ts`,
    `useBuildState.ts`.
- Test: `src/api.test.ts`, `src/copy.test.ts`, `src/tokens.test.ts`, `src/screens/Open.test.tsx`,
  `src/App.routes.test.ts`, `src/workbench/keys.test.ts`, `src/workbench/WorkbenchLayout.test.tsx`,
  `src/workbench/FindBox.test.tsx`, `src/workbench/UndoButton.test.tsx`

**Interfaces:**
- `package.json`: `"name": "book2tree-workbench"`, `"private": true`, `"type": "module"`, `"engines": {"node": ">=22"}`.
  - Scripts: `"dev": "vite"`, `"build": "tsc -p tsconfig.json --noEmit && tsc -p tsconfig.node.json --noEmit && vite build"`,
    `"test": "vitest run"`, `"lint": "eslint src"`, `"typecheck"` (the two `tsc` calls).
  - The versions the pipeline's console pins today: `react` and `react-dom` ^18.3.1, `react-router-dom` ^7.18.7;
    dev: `vite` ^6.4.6, `@vitejs/plugin-react` ^4.3.4, `vitest` ^5.0.0, `jsdom` ^26.1.0, `@testing-library/react`
    ^16.3.2, `@testing-library/dom` ^10.4.1, `@testing-library/jest-dom` ^6.9.1, `typescript` ^5.6.3,
    `@types/react` ^18.3.12, `@types/react-dom` ^18.3.1, `@types/node` ^22.10.2, `eslint` ^10.16.0,
    `@typescript-eslint/parser` ^8.75.0, `eslint-plugin-react-hooks` ^7.1.1. `package-lock.json` is committed.
- `vite.config.ts`:
  - the `react()` plugin, alias `@` → `src`;
  - `build.outDir` stays `dist`;
  - `server: { port: 5174, strictPort: true, host: true, fs: { allow: [<the repo root>] }, proxy: { "/api": { target: process.env.CUSTOMER_BACKEND_ORIGIN || "http://127.0.0.1:8100", changeOrigin: true } } }`.
    `fs.allow` names the repo root because the fonts are the page's own, in `assets/fonts/`, outside `app/frontend/`;
  - `test: { environment: "jsdom", setupFiles: ["src/test/setup.ts"], include: ["src/**/*.test.{ts,tsx}"] }`.

  There is one page, `index.html`, so Vite's own fallback answers every address with it in dev, as Caddy does in
  production (`try_files {path} /index.html`). The first build's page-rewriting plugin is not needed.
- `styles/workbench.css`: the 14 tokens of the Look constraint as custom properties on `:root`, and four
  `@font-face` rules (Fraunces and Nunito Sans, latin and latin-ext, with the `unicode-range` of `assets/fonts.css`)
  whose `src` is `url("../../../../assets/fonts/<file>.woff2")`. Vite copies them into `dist/assets/` with hashed
  names. `tokens.test.ts` reads `assets/site.css` and `styles/workbench.css` with `fs`, and asserts each of the 14
  tokens has the same value in both.
- `ApiError.ts`: `class ApiError extends Error { status: number; detail: string; body: unknown }`. `detail` is the
  body's `detail` when it is a string, else the response's status text.
- A developer runs the app with `book2tree_app.dev_serve` and `npm run dev`, as `app/README.md` says (Task 9).
- `api.ts`:
```ts
export class CustomerApi { constructor(fetchImpl?: typeof fetch) }
// get<T>(path), post<T>(path, body?): credentials "same-origin"; non-GET sends "X-Book2tree": "1" and JSON;
// a non-2xx throws ApiError(status, detail, body) from "./ApiError". detail is the body's "detail" when it is a
// string, else copy.SOMETHING_WRONG; a body that is not JSON (a proxy's page) is null, and the status still says
// what happened.
export const api: CustomerApi;
```
  Its methods, one per route of Tasks 1d, 6a, 6b and 6c:
  - the session: `open(key)`, `me()`, `close()`;
  - reads: `book(uid)`, `workbench(uid)`, `search(uid, q, {offset})`, `person(uid, pid)`, `entries(uid, pid)`,
    `compare(uid, a, b)`, `pages(uid)`, `page(uid, scan)`, `changes(uid)`, `together(uid, {after})`,
    `places(uid, q, {offset})`;
  - writes: `change(uid, kind, params, item?)`, `undo(uid, seq, withDependents)`,
    `message(uid, {text, person?, page?})`;
  - links (strings, no fetch): `imageUrl(uid, scan, variant)`, `fileUrl(uid)`.

  The 409 body's `dependents` reaches the caller on the `ApiError`.
- `types.ts`: every JSON shape of Tasks 1d, 6a, 6b and 6c, field for field (`OpenedBook`, `CustomerBook`,
  `Workbench`, `Item`, `Quote`, `Person`, `Fact`, `Relative`, `PersonRow`, `PageView`, `Change`, `BuildState`,
  `Place`, `Together`).
- `copy.ts`: every fixed string the screens show, as named exports (templates as small functions), and
  `pronouns(sex)` returning `{he, his, him, heIs, He, stays}` ("he", "his", "him", "he is", "He", "stays";
  "she", "her", "her", "she is", "She", "stays"; "they", "their", "them", "they are", "They", "stay" when the sex
  is not known), the frontend twin of `words.pronouns`. Components take their words from it, so `copy.test.ts` can
  check them all at once.
- `test/ownerWords.ts`:
```ts
export const NEVER_SHOWN: string[];   // read with fs from
// path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../../backend/src/book2tree_app/core/never_shown.json")
// (app/frontend/src/test/ → app/backend/src/…), so it does not depend on where vitest was started
export function ownerWordProblems(text: string): string[];   // whole words, case folded, as words.problems
export function expectOwnerWords(container: HTMLElement): void;   // fails naming each word found in textContent
```
  Every screen test in Tasks 7 and 8 ends with `expectOwnerWords(container)`. `copy.test.ts` asserts that
  `NEVER_SHOWN.length >= 30` (the anti-vacuity check: a moved file must fail, not pass) and that every string in
  `copy.ts`, with sample values in its templates, has no problems.
- `session.tsx`: `CustomerSessionProvider` calls `api.me()` once, with state `loading | open(uid, title, team) |
  closed`, and `useCustomerSession()`. Every screen is `React.lazy` at module scope.
- `Open` (`/open`):
  - reads the key from `location.hash`, removes the hash at once (`history.replaceState`), calls `api.open(key)`
    once (a ref guard, not `useState`), then navigates to `/books/{uid}`;
  - on a refusal it shows the server's `detail`;
  - with no key, and in the `closed` state on any other route, it shows "Open your book from the link we sent
    you."
- Routes: `/open`, `/books/:uid` (My tree), `/books/:uid/people/:pid`, `/books/:uid/people/:pid/questions/:n`,
  `/books/:uid/people/:pid/same-as/:other`, `/books/:uid/book/:scan?`, `/books/:uid/changes`,
  `/books/:uid/download`, `/books/:uid/together/:pid?`. `/` redirects to the open book's `/books/{uid}`.
- `WorkbenchLayout`:
  - the wordmark "book2tree";
  - the tabs (D27): "My tree" (`/books/{uid}`), "The book" (`/book`), "Download" (`/download`);
  - `FindBox` and `UndoButton`, on the right of the bar;
  - for a team session, a strip under the bar: "Team view. What you change here shows to the owner as “Our team
    fixed …”.";
  - while `build.building` or `builtThrough < latest`, the line "Updating your tree…";
  - when `build.error`, the line "We could not update your tree. Your last changes are listed in My changes."
    with a link to `/changes`;
  - below 1024 px, "Please open this on a computer. It needs a wider window." (a CSS media query, plus the text
    in the DOM).
- `FindBox`: the box "Find a person…". It waits 300 ms after typing (one call) and asks `api.search`; the results
  are `PeopleResults` in a list under the box. `/` focuses it from any screen; `Escape` closes the list. With no
  rows it shows `NoMatch`.
- `NoMatch` props `{ q: string; failed: boolean }`: a failed search shows "Something went wrong. Please try
  again." (`copy.SOMETHING_WRONG`, `role="alert"`); otherwise "No one in your book matches “{q}”." (`copy.noMatch`).
  A search that failed never reads as one that found no one (F6). Every people search uses it: FindBox, Home
  (Task 7b) and MovePlace (Task 8e).
- `PeopleResults` props `{ rows: PersonRow[]; onPick(id): void; exclude?: string }`: consecutive rows with one
  `group` sit together, a group of two or more headed "{n} people called {name}"; each row shows the name, its
  `line` under it, and "page {page}" on the right. `exclude` leaves one person out (Same person as…). Choosing a
  row calls `onPick`; FindBox opens `/people/{id}`.
- `UndoButton`: "↶ Undo". Pressing it opens a small menu:
  - "Undo: {label}" for `workbench.undo` (the newest change that can be undone), or "Nothing to undo yet",
    disabled;
  - "See all my changes", opening `/changes`.

  Choosing "Undo: …" sends `undo(seq, false)`. A 409 with dependents opens the confirm of Task 8d. `Z` does the
  same as choosing "Undo: …", with no menu.
- `useBuildState(uid)` polls `api.workbench` every 2 s while building, then stops and calls the screen's refresh.
- `keys.ts`: `useKeys(map: Record<string, () => void>)`. It ignores events whose target is an input, textarea,
  select or contenteditable.

- [ ] **Step 1: Write the failing tests**

```ts
it("sends the write header and same-origin credentials on a post", async () => {
  const f = vi.fn().mockResolvedValue(new Response("{}", { status: 200 }));
  await new CustomerApi(f).open("k");
  const [, init] = f.mock.calls[0]; expect(init.credentials).toBe("same-origin"); expect(init.headers["X-Book2tree"]).toBe("1");
});
it("opens the book once under StrictMode and drops the key from the address", ...);  // <StrictMode><Open/></StrictMode> at /open#abc → open called once; location.hash === ""
it("shows the refusal from the server", ...);
it("lazy screens are declared at module scope", ...);  // read App.tsx source; every `lazy(` sits at column 0
it("keys never fire inside an input", ...);
it("has three tabs: My tree, The book, Download", ...);
it("shows the team strip only for a team session", ...);
it("shows Updating your tree while builtThrough is behind latest", ...);
it("Find a person waits for typing, then lists people with one name together", ...);  // one call; a "2 people called Oscar Fenwick" heading
it("a failed search says so, never that no one matches", ...);   // api.search rejects → role="alert" with
                                                                 // "Something went wrong. Please try again."; no "No one in your book matches" (F6)
it("a refusal that is not JSON still throws an ApiError", ...);  // a 502 HTML body → status 502, detail SOMETHING_WRONG
it("Undo's menu names the newest change, and Z undoes it", ...);   // sends undo(seq, false)
it("every word in copy.ts is an owner's word", ...);              // and NEVER_SHOWN.length >= 30
```

- [ ] **Step 2: Run, expect FAIL** — `cd app/frontend && npx vitest run`.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS** — `cd app/frontend && npx vitest run && npm run build && npm run lint`.
  `dist/index.html` exists and `dist/assets/` holds the four font files (Vite copied them from `assets/fonts/`).
- [ ] **Step 5: Commit** — `feat(app-web): scaffold, opening a book, the frame`


#### Task 7b: Your family tree is ready (spec screen 2)

The console screen it is taken from: tree review's people index (one search over the whole tree).

**Files:**
- Create: `workbench/Home.tsx`
- Test: `workbench/Home.test.tsx`

**Interfaces:**
- `Home`, at `/books/:uid` (the My tree tab):
  - the book's title, then "Your family tree is ready", then "Everyone in your book is in it, put into families
    and checked by our team.";
  - "Who are you looking for?", a search box with a "Find" button (Enter does the same), and the results under it
    as `PeopleResults` (`api.search`, 50 at a time, with "Show more" when `total` is larger). Choosing a row opens
    `/people/{id}`. With no rows it shows `NoMatch` (Task 7a): "No one in your book matches “{q}”.", or, when the
    search failed, "Something went wrong. Please try again." (F6);
  - two cards: "Read the book" with "Turn the pages, and see who we found on each one." (opens `/book`), and
    "Download your tree" with "One file for your family tree program." (opens `/download`);
  - the footer "See a mistake? Open the person and fix it. You don't need to check everything.", and under it
    "Want a closer look? See how we put people together ›", which opens `/together` (Task 8e).
- There is no count of questions and no Start button anywhere on it (the spec's rule 1).

- [ ] **Step 1: Write the failing tests** — the three lines of the heading read as the spec; typing "Oscar Fen" and Find shows "2 people called Oscar Fenwick" with both rows; a row opens the person; no match shows the sentence; a failed search shows the alert and not the sentence (F6); the two cards open The book and Download; the closer-look link opens `/together`; the screen holds no number of questions; `expectOwnerWords`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app-web): your family tree is ready`


#### Task 7c: The book (spec screen 6)

The console screen it is taken from: extraction review's page workspace (the page picker and the people read from
the page), for reading only.

**Files:**
- Create: `workbench/TheBook.tsx`
- Test: `workbench/TheBook.test.tsx`

**Interfaces:**
- `TheBook`, at `/book/:scan?` (the first scan of `api.pages` when none is given), from `api.page`:
  - **Top:** "‹ Previous page", "Page" with a box holding the page's printed label, and "Next page ›". Typing a
    printed number in the box and pressing Enter opens the first scan with that label; an unknown number shows
    "There is no page {x} in this book." The buttons are disabled at the ends.
  - **Left, the page:** its lines, set like a printed page. A page we could not read (`lines` null) shows "We
    could not read this page." Under it, "See the picture of this page" opens
    `api.imageUrl(uid, scan, "full")` in a new tab (D26).
  - **Right:** "People on this page", then "Click a name to open the person.", then one row per person: the name,
    its `line`, and "Open ›". The name and "Open ›" both open `/people/{id}`. With no rows: "We found no one on
    this page."
  - Nothing on it edits anything (the spec: "Nothing to edit here").

- [ ] **Step 1: Write the failing tests** — Previous and Next move one scan and are disabled at the ends; the box opens page 34 by its label and refuses an unknown one with the sentence; an unread page shows its sentence; a row opens the person; the picture link names the full variant; the screen has no input but the page box; `expectOwnerWords`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app-web): the book`


---

### Task 8: A person, the questions, team tools, changes, Download, and how we put people together

**Delivers:** a person with the three buttons and Tell us, the quick questions, our team's tools, My changes, Download, and How we put people together.

**Parts:** Task 8a, Task 8b, Task 8c, Task 8d, Task 8e, in this order. Each is built and committed as written below.

**The task is done when** every part's tests pass together: `cd app/frontend && npx vitest run && npm run build`.

#### Task 8a: A person, the three buttons and Tell us (spec screens 3 and 4)

The console screens it is taken from: tree review's person page, "Same person as…" and "Take back".

**Files:**
- Create: `workbench/Person.tsx`, `workbench/Quote.tsx`, `workbench/FixDialog.tsx`, `workbench/SamePersonAs.tsx`,
  `workbench/NotPartDialog.tsx`, `workbench/TellUs.tsx`
- Test: `workbench/Person.test.tsx`, `workbench/FixDialog.test.tsx`, `workbench/SamePersonAs.test.tsx`,
  `workbench/NotPartDialog.test.tsx`, `workbench/TellUs.test.tsx`

**Interfaces:**
- `Person`, at `/people/:pid`, from `api.person`:
  - **The banner,** when `questions.items` is not empty: "{n} quick questions about this family · {banner}" ("1
    quick question about this family · …" for one), where `{banner}` is the first item's `banner`, and the button
    "Answer them", which opens `/people/{pid}/questions/1`. The owner can ignore it.
  - **The name,** and `life` under it.
  - **The facts,** one row each: "Born", "Christened", "Married", "Died", "Buried", with the date, " · " and the
    place, and a page chip "page {label}" (`--highlight`). "Born" with no date reads "not given in the book". A
    "Married" row shows the spouse's name before the date.
  - **The family,** each relative a link to their own screen:
    - "Parents" with "{father} and {mother}" (or the one known), or "Not known yet";
    - "Wife", "Husband" or "Married to" (by the spouse's sex), one row per spouse;
    - "Daughter", "Son" or "Child" for one child; "Daughters", "Sons" or "Children" for more (the plural of the
      one sex they share, else "Children").

    A relative the book did not name reads "a son, no name printed" ("a daughter", "a child") and is not a link.
    A link the pipeline worked out reads "worked out, not printed" after the name.
  - **The three buttons:** "Fix a spelling or date" (`FixDialog`), "Same person as…" (`SamePersonAs`), "Not part
    of the family" (`NotPartDialog`). Under them, "Something else wrong? Tell us" (`TellUs` with this person and
    the quote's page).
  - **Beside them,** "From page {label} of the book", the `Quote` (the name marked green), and "See the whole page
    ›", which opens `/book/{scan}`.
  - When `leftOut` is set: "{first} is left out of your tree." with "Put {him} back", which undoes that line.
  - When `entries >= 2`: "See the {n} places we put {first} together from ›", which opens `/together/{pid}`
    (Task 8e; `{n}` a number word).
  - For a team session, `TeamTools` (Task 8c) under the buttons.
- `Quote` props `{ quote: Quote }`: the text with every `marks` phrase marked green, folded ("Jose" marks
  "José"), and the caption when there is one (the name in bold, then `caption.line`).
- `FixDialog` props `{ uid; person: Person; onDone }`: "Fix {first}'s details"; fields "Name", "Born" and "Died",
  each date with its place, plus "Christened" and "Buried" when the person has them; "The book says:" with the
  quote's text; "Save" sends `edit_person` with only the changed fields, and "Cancel" closes.
- `SamePersonAs` props `{ uid; person: Person; onClose }`: "Who else is {first}?"; a search box holding `first`
  at the start, with `PeopleResults` under it (the person excluded) and one pick; the line "Pick one and we show
  you both pages side by side, so you can be sure."; "Show me both", enabled once someone is picked, opens
  `/people/{pid}/same-as/{other}` (Task 8b). Nothing changes here (the spec: "nothing changes until the owner has
  seen both pages").
- `NotPartDialog` props `{ uid; person: Person; onDone }`: "Leave {name} out of your tree?"; the quote's text;
  "Page {label} only mentions {him}. {He} {stays} in the book, but not in your tree or your download. You can
  undo it."; "Leave {him} out" sends `leave_out {people: [pid]}`, and "Keep {him}" closes.
- `TellUs` props `{ uid; person?: {id, name}; page?: {scan, label}; onClose }`: "Tell us what's wrong"; a text
  box; "We'll send {name} and page {label} with your message. Our team fixes it and emails you, and the fix
  shows in your changes." (with no person: "We'll send your message to our team. Our team fixes it and emails
  you, and the fix shows in your changes."); "Send to our team" sends `message`, and "Cancel" closes. After
  sending: "Sent. Our team will email you when it's fixed." A refusal shows the server's `detail`.

- [ ] **Step 1: Write the failing tests** — the banner reads "2 quick questions about this family · Oscar may be listed twice in the book." and "Answer them" opens question 1; no banner with no questions; "Born" with no date reads "not given in the book"; parents not known read "Not known yet"; one daughter reads "Daughter"; an unnamed child reads "a son, no name printed" and is not a link; a fact's chip shows its page; Fix sends only the changed fields; Same person as… lists the others and never the person, and "Show me both" opens the pair; Not part of the family sends `leave_out` only after "Leave him out", and a woman's reads "Leave her out"; Tell us sends the text with the person and the page, shows the sentence after, and shows a refusal; a left-out person shows "Put him back", which undoes the line; a person made from seven places shows "See the seven places we put Jasper together from ›" and one made from one place does not; `expectOwnerWords` on each.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app-web): a person, the three buttons and tell us`


#### Task 8b: The quick questions (spec screen 5)

The console screens it is taken from: merge review's ⚠ signs and its Next ⚠ walk, reduced to one family.

**Files:**
- Create: `workbench/QuestionCard.tsx`, `workbench/Questions.tsx`, `workbench/SamePair.tsx`
- Test: `workbench/QuestionCard.test.tsx`, `workbench/Questions.test.tsx`, `workbench/SamePair.test.tsx`

**Interfaces:**
- `QuestionCard` props `{ uid; item: Item; onAnswered(): void; onSkip(): void }`:
  - the `question` as its heading, the `why` under it;
  - the quotes side by side, each headed "Page {label}" and shown with `Quote`;
  - the answers as big buttons, the first filled, then "Not sure, skip"; under them, `effect` when it is not
    empty;
  - keys: `Y` the first answer, `N` the second, `S` skip.
- Each answer sends, with the item key (when the item has one) and `params.answer` set to the answer key:
  - `same` → `join {people: [a, b], keep: b}`;
  - `not_same` → `not_same {a, b}`;
  - `leave` → `leave_out {people: suggestion.leave}`;
  - `keep` → `answer {answer: "keep"}`;
  - "Not sure, skip" sends nothing and calls `onSkip` (D17).
- `Questions`, at `/people/:pid/questions/:n`:
  - takes `questions.items` from `api.person(pid)` once, when the walk starts, and keeps their keys for the walk;
  - the top line "Question {n} of {total} · about {about}'s family" and "‹ Back to {first}", which opens the
    person;
  - the n-th item's `QuestionCard`. After an answer or a skip, question n + 1 opens; after the last, the person
    opens again.
- `SamePair`, at `/people/:pid/same-as/:other`: the `api.compare(pid, other)` card with "‹ Back to {first}"; its
  answers send `join` or `not_same` with no item key, then the person opens again. "Not sure, skip" opens the
  person and sends nothing.

- [ ] **Step 1: Write the failing tests** — "Question 1 of 2 · about Oscar Fenwick's family" at question 1; `Y` sends the join with the item key and `answer`, `N` the not_same, `S` nothing; the effect line shows under the buttons; the next question opens after an answer and after a skip; after the last, the person opens; "‹ Back to Oscar" opens the person; the only-mentioned card's first button sends `leave_out` with the three people; "Family, keep them" sends an `answer`; the pair from Same person as… sends a join with no item key; `expectOwnerWords` on a card of each kind.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app-web): the quick questions`


#### Task 8c: Our team's tools (D32)

The console screens they are taken from: tree review's "Edit relationship…" and "Add father…". Separating people
is screen 8 (Task 8e), for our team and the owner alike.

**Files:**
- Create: `workbench/TeamTools.tsx`, `workbench/Relatives.tsx`, `workbench/PersonPicker.tsx`,
  `workbench/PersonForm.tsx`
- Test: `workbench/TeamTools.test.tsx`, `workbench/Relatives.test.tsx`, `workbench/PersonPicker.test.tsx`,
  `workbench/PersonForm.test.tsx`

**Interfaces:**
- `TeamTools` props `{ uid; person: Person; onDone }`, shown on a person for a team session only: the heading
  "Team tools", and the buttons "Change a relative" (`Relatives`) and "Add a relative" (`Relatives`' add form).
- `Relatives`:
  - rows for the father, the mother, each husband or wife and each child, each with "Change…" (`PersonPicker`)
    and "Remove". They send `set_parents` (a parent set, or `""` to remove), `set_spouse`, or `remove_marriage`.
  - "Add a relative": "Father", "Mother", "Husband or wife" or "Child", picked from the tree (`PersonPicker`) or
    new (`PersonForm` with the page they are on). Someone new is sent as `add_person` with the link (`father`,
    `mother`, `spouse` or `child`); someone picked as `set_parents` or `set_spouse`.
- `PersonPicker` props `{ uid; title; onPick(id: string): void; exclude?: string }`: a search with
  `api.search`, shown as `PeopleResults`, one pick.
- `PersonForm` props `{ uid; page: string; onSave(fields): void }`: "Name"; "Man", "Woman" or "Not known";
  "Born" with "Where"; "Died" with "Where".

- [ ] **Step 1: Write the failing tests** — the panel shows only for a team session; Remove the father sends `set_parents` with father `""`; "Add a relative" → "Child" → new sends `add_person` with `father` set to the person (a man); `expectOwnerWords` on each.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app-web): our team's tools`


#### Task 8d: My changes and Download (spec screen 7)

The console tools they are taken from: tree review's Undo for a join or a split, and "Take back".

**Files:**
- Create: `workbench/MyChanges.tsx`, `workbench/Download.tsx`
- Test: `workbench/MyChanges.test.tsx`, `workbench/Download.test.tsx`

**Interfaces:**
- `MyChanges`, at `/changes`, from `api.changes`:
  - "Every change to your tree", then "Undo any of them, in any order.";
  - rows, newest first: the time (with the date when it is not today), the `label` (our team's read "Our team
    fixed …"), and "Undo" when `canUndo`.
    - An undone row is greyed, with "Undone at {time}".
    - A failed row shows "This change could not be made." in terracotta, and stays in the list.
  - "Undo" sends `undo(seq, false)`. On a 409 with dependents it opens a confirm: "Undoing this also undoes:",
    the dependents' labels, then "Undo all {n+1}" / "Keep them". Confirming sends `undo(seq, true)`. The same
    confirm serves `UndoButton` and `Z`.
  - At the foot: "The Undo button at the top of every screen takes back the last change. This list is for
    anything older."
- `Download`, at `/download`:
  - "Download your family tree", then "One file with everyone in your book. It opens in Ancestry, MyHeritage,
    RootsMagic and most family tree programs.";
  - one big button, "Download my family tree": `<a href={api.fileUrl(uid)} download>`. Under it: "A .ged file.
    Your changes are in it, and you can download again any time.";
  - the tip, verbatim from Global Constraints;
  - "Good to know": "Our team checked your tree, but a few mistakes may still be there:", then three points,
    "Someone may show up twice.", "A child may be missing their parents where a page turned." and "Someone the
    book only mentions may be in the tree.", then "Found one? Open the person and fix it, or tell us.", where
    "tell us" opens `TellUs` with no person.
  - Nothing else: other files and choices are in More tools.

- [ ] **Step 1: Write the failing tests** — the newest change is first; a team line reads "Our team fixed …" and has Undo; Undo of a change with a dependent opens the confirm naming it and sends `withDependents: true` only after "Undo all 2"; an undone row shows its time; a failed row shows the sentence; the download button's href is the file route; the tip and the three points are present verbatim; "tell us" opens the message box with no person; `expectOwnerWords` on each.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS.**
- [ ] **Step 5: Commit** — `feat(app-web): my changes and download`


#### Task 8e: How we put people together (spec screen 8)

The console screen it is taken from: merge review's bucket screen (`docs/console/merge-review-ui.md`): a person's
records side by side, moved between people.

**Files:**
- Create: `workbench/Together.tsx`, `workbench/PlaceCard.tsx`, `workbench/MovePlace.tsx`, `workbench/AddPlace.tsx`
- Test: `workbench/Together.test.tsx`, `workbench/MovePlace.test.tsx`, `workbench/AddPlace.test.tsx`

**Interfaces:**
- Consumes: `api.together(uid, {after})`, `api.entries(uid, pid)`, `api.places(uid, q, {offset})`, `api.search`,
  `api.person`,
  `PeopleResults`, `Quote`, `api.change` (Tasks 6b, 6c and 7a).
- `Together`, at `/together/:pid?` (the first person of `api.together()` when none is given):
  - **Left:** "People we put together from more than one place in the book", a box "Look up anyone in the book…"
    (`api.search` as `PeopleResults`; choosing anyone opens `/together/{id}`, even a person from one place, so a
    place can be added to them), then one row per person, "{name}" and "{n} places", the open one marked. "Show more
    people" fetches `next`. "‹ Previous" and "Next person ›" open the person before and after the open one in that
    order, fetching more when needed.
  - **Right:** the name, then "We put {him} together from {n} places in the book. If a place is about someone else,
    move it to the right person." (`{n}` a number word; for one place: "We found {first} in one place in the book.
    If another place is about {him}, add it."). Then one `PlaceCard` per place, two to a row.
  - **Under the cards:** "+ Add a place from the book to {first}" (`AddPlace`), and, for two or more places, "These
    are all different people": a confirm, "Make each of these {n} places a person of their own? You can undo it.",
    with "Yes, all different people" (sends `split {person, apart: every entry but the first}`) and "Cancel".
  - It never shows how many people there are, and it is never the first screen (D34).
- `PlaceCard` props `{ place: Place; onMove(): void }`: the chip "page {label}", "Move…", the `Quote`, the
  `caption`, and "{ownEntry.name} has an entry of {his} own on this page." when there is one.
- `MovePlace` props `{ uid; person; place: Place; others: number; onDone }`, opened under the card's row:
  - "Move the {first} on page {label} to…";
  - a search box holding `ownEntry.name` when there is one, else `first`, with `PeopleResults` under it (this person
    excluded, `ownEntry` first when present), and last the row "A new person of their own" with "if this {first} is
    no one else in the book". With no rows, `NoMatch` (a failed search says so, F6);
  - on the right, "The book says, on page {label}:" and the picked person's quote (`api.person(id).quote`), or the
    place's own quote for "A new person of their own";
  - "Move here" sends `move_entry {person, entries: [place.entry], to}` (`to` `""` for a new person); "Cancel"
    closes;
  - under them: "This {first} becomes part of {to name}" or "This {first} becomes a person of their own", then
    ", and the other {n} places stay together. You can undo it." (one left: ", and {first} keeps the other place.
    You can undo it.").
- `AddPlace` props `{ uid; person; onDone }`: "Add a place to {first}"; a search box with `api.places`, each result
  the place's `quote`, "page {label}" and, when its person has other places, "now part of {personName}"; places of
  this person are left out. With no results it says "No place in your book matches that.", or, when the search
  failed, "Something went wrong. Please try again." (`role="alert"`, F6). "Move into {first}" sends
  `move_entry {person: place.person, entries: [place.entry], to: person.id}`; "Cancel" closes.
- After any change the screen reloads the open person's places once the build has caught up (`useBuildState`).

- [ ] **Step 1: Write the failing tests** — Jasper's screen reads "We put him together from seven places in the book."
  and shows his places; the left list shows "7 places" and has no total anywhere; "Next person ›" opens Nell;
  "Look up anyone in the book…" opens the person picked, and one from one place reads "We found … in one place in the
  book."; Move… on page 236 opens with "Jasper Reed Hollis" in the box and first in the list; "Move here" sends
  `move_entry {person: "JASPER", entries: ["J236"], to: "HOLLIS"}`; "A new person of their own" sends `to: ""`; the
  line under the buttons reads "…, and the other six places stay together. You can undo it."; "+ Add a place from
  the book to Jasper" lists a place from page 806 and "Move into Jasper" sends `move_entry` from its person to
  JASPER; "These are all different people" sends nothing until "Yes, all different people", then `split` with six
  entries apart; a failed search in Move… and in Add a place shows "Something went wrong. Please try again." as an
  alert and never "No one in your book matches" (F6); `expectOwnerWords` on each.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run, expect PASS** — `npx vitest run && npm run build`.
- [ ] **Step 5: Commit** — `feat(app-web): how we put people together`


---

### Task 9: The doc, local runs, the deploy files, CI, the gates and the PR

**Files:**
- Create:
  - `app/README.md`;
  - `app/backend/src/book2tree_app/dev_serve.py` (F7);
  - `app/deploy/Caddyfile`, `app/deploy/book2tree-app.service`, `app/deploy/customer-policy.json`,
    `app/deploy/deploy.sh`;
  - `.github/workflows/app-tests.yml`.
- Modify: `README.md` and `BRIEF.md`, a short "The workbench" paragraph each, pointing to `app/README.md`. BRIEF's
  hosting line adds that the app is served from its own box at `app.book2tree.com`, not by Pages.
- Test: `app/backend/tests/test_dev_serve.py`, `app/backend/tests/test_deploy_files.py`

**Interfaces:**
- `app/README.md` holds the rules and their evidence. It names the three specs, says they are kept outside git (D37)
  and that the beginner one's screens and words win. It is public, so it names no customer and quotes no book.
  - isolation (D2–D5) and the guards that hold it;
  - the pinned pipeline (D35): `get_pipeline.sh`, `app/py`, why the install is editable and why there is no
    submodule, and how to move the pin;
  - what Pages publishes and what it never does (D36), and what may go in this public repo (D37);
  - making a workbench book (D6, D18): the review gate and why it is the publish job's own rules, the copy (the
    place answers included, F2), the draft, the two links, `link`, `remove` and `list`;
  - who may open a book (D8), the team link (D32), and the one function the site's sign-in will replace;
  - the owner's questions (D17, D23):
    - the book's own numbers, with Task 2a's measured count beside the spec's 706, the book named only as "a
      family history of about 1,160 pages from our corpus", and why a reviewed book asks far fewer;
    - the only-mentioned check, its two triggers and its anchor;
    - the two kinds, at most three a family, strongest first, never a list; the count of every kind that `make`
      prints, and why the list is made once;
  - the words an owner never sees (D29): the one list, the two checks that read it, and how to add a word;
  - page labels (D38);
  - the history and the rebuild (D20–D22, D25, D33, D34):
    - the kinds, who may send each, and the overlay keys each writes, and why a join, a split and a move write
      `regroups`, the bucket screen's own key;
    - the child process, coalescing, the `edits` counter, a line that changes nothing (F1), and a failed build;
    - undo and dependents;
    - the measured build times;
  - Tell us (D31): the messages, their limits, `messages` and `answered`, and the hand-written replies until the
    site plan's emails;
  - How we put people together (D34): the list, why it is never counted and never the first screen, and the places
    search;
  - the download (D12, D13), and why its writer calls the pipeline's functions rather than changing them;
  - removal (D15);
  - running it locally: `app/scripts/get_pipeline.sh --from ~/book-to-tree`; then
    `BOOK_TO_TREE_DATA_DIR=app/backend/data-dev CUSTOMER_STORE=memory app/py -m uvicorn book2tree_app.dev_serve:create_app --factory --reload --port 8100`
    with a reviewed book's local files copied under `app/backend/data-dev/` (`extracted/`, `ocr_output/`,
    `images/`, `output/`); and `cd app/frontend && npm run dev`;
  - ops: the unit and the two boxes (D5), `app/backend/.env` and why it never sets `DATABASE_URL`, `deploy.sh`, and
    CI with its deploy key;
  - what Release 1 leaves to the site plan and to More tools.

  `book2tree_app/app.py`, `core/draft.py` and `core/compile.py` point to it in their first docstring line.
- `dev_serve.py` (F7), DEV ONLY: `create_app() -> FastAPI` (the app of Task 1d, plus what follows). It refuses to
  start unless `config.STORAGE_BACKEND == "local"` and `CUSTOMER_STORE=memory`. On start it adds every book directory
  under the local `EXTRACTED_DIR` to the memory store. A book with no draft gets one from `draft.make_draft`, without
  asking our team's review, because a laptop has no review store; that is the only reason a local book can exist,
  and why this refuses anything but local storage and the memory store. It prints each book's owner's link and team
  link, the same on every start (`dev_key(role, dir)`: the first 32 hex characters of
  `sha256(f"{role}:{dir}")`), so a bookmarked link keeps working. The real way in is `workbench_book make`, which asks
  the review gate first (D6).
- The unit, `book2tree-app.service`, on the app box: `User=ubuntu`,
  `WorkingDirectory=<app checkout>/app/backend`,
  `ExecStart=<app checkout>/app/py -m uvicorn book2tree_app.app:app --host 127.0.0.1 --port 8100`,
  `Restart=on-failure`, `MemoryMax=3G`. Its settings come from `app/backend/.env` (D4); it sets no `Environment=` of
  its own. Its builds run as its children (D21), so it is the unit whose memory the 4 GB box is sized for.
- `deploy.sh`, with `set -euo pipefail`, run on the app box from the checkout's root, on the pattern of the console's:
  1. `git pull --ff-only`;
  2. `app/scripts/get_pipeline.sh` (the pin may have moved);
  3. `app/py -m book2tree_app.db_init` (a second run changes nothing);
  4. `cd app/frontend && npm ci && npm run build -- --outDir dist.new`; dies unless `dist.new/index.html` exists;
     then moves `dist` to `dist.prev` and `dist.new` to `dist`;
  5. `sudo systemctl restart book2tree-app.service`, then asks `http://127.0.0.1:8100/api/health` for up to 60 s,
     and dies printing the unit's last 50 journal lines when it never answers.

  It never touches the coming-soon page or GitHub Pages.
- `customer-policy.json` allows only reading, writing and listing objects in the customer bucket. The ops profile that `workbench_book make` uses is a separate, existing one; the customer IAM user cannot
  read the internal bucket.
- `Caddyfile`:
  - `app.book2tree.com` with `encode zstd gzip`;
  - `handle /api/*` → `reverse_proxy 127.0.0.1:8100`;
  - `root * <app checkout>/app/frontend/dist`;
  - immutable caching for `/assets/*`;
  - `try_files {path} /index.html`, then `file_server`, for everything else.
- `app-tests.yml`: on `push` to `main` and on `pull_request`, for changes under `app/**`, `assets/site.css`,
  `assets/fonts/**`, `_config.yml`, `.gitignore` and the workflow itself.
  - **backend**, run only for a push or a pull request from this repo (`github.event_name == 'push' ||
    github.event.pull_request.head.repo.full_name == github.repository`), since a fork's pull request gets no
    secrets: check out this repo; read `app/PIPELINE_COMMIT` into a step output; check out
    `PioneerAIContractors/book-to-tree` at that commit into `app/pipeline` with
    `ssh-key: ${{ secrets.PIPELINE_DEPLOY_KEY }}`; install uv; `app/scripts/get_pipeline.sh` (it finds the commit in
    place and only syncs); `app/py -m pytest app/backend/tests -q`; `app/py -m ruff check app/backend`. The job
    has a `postgres:16` service (user, password and database `b2t_test`, a health check on `pg_isready`, port
    5432) and sets `CUSTOMER_TEST_DATABASE_URL=postgresql://b2t_test:b2t_test@localhost:5432/b2t_test` for the
    test step only, so `test_store_pg_live.py` runs rather than skips. These are throwaway credentials for the
    job's own container, not a secret.
  - **frontend**: Node 22; in `app/frontend`, `npm ci`, `npx vitest run`, `npm run build`, `npm run lint`.
- `test_deploy_files.py` reads each file with comments stripped (anti-vacuity: each is non-empty, and `deploy.sh`
  contains `set -`) and asserts that:
  - `deploy.sh` runs `get_pipeline.sh` and `book2tree_app.db_init`, builds with `--outDir dist.new`, and checks
    `dist.new/index.html` before it moves `dist`;
  - the unit runs `book2tree_app.app:app` on `127.0.0.1`, sets no `Environment=`, and never names `dev_serve`;
  - the Caddyfile's root is `app/frontend/dist`;
  - the policy names the customer bucket and no other;
  - the workflow checks out the pipeline at `app/PIPELINE_COMMIT` and never prints the secret;
  - the backend job has a Postgres service and sets `CUSTOMER_TEST_DATABASE_URL`, so the live store test runs.
- `test_dev_serve.py`: S3 storage is refused; the Postgres store is refused; two local books open from their links;
  two starts print the same links.

- [ ] **Step 1: Write the failing tests** — `test_dev_serve.py` and `test_deploy_files.py`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** the doc, `dev_serve.py`, the deploy files, the workflow, and the `README.md` and
  `BRIEF.md` paragraphs.
- [ ] **Step 4: Run the full gates**, from the worktree's root:
```bash
app/py -m pytest app/backend/tests -q --log-cli-level=CRITICAL
app/py -m ruff check app/backend
export PATH="$HOME/.nvm/versions/node/v22.23.2/bin:$PATH"
(cd app/frontend && npx vitest run && npm run build && npm run lint)
git -C app/pipeline status --porcelain
git diff --stat origin/main -- index.html assets sample favicon.svg CNAME _src
```
  Expected: the suites green, and both `git` lines print nothing (the pipeline untouched, the coming-soon page
  unchanged). Any red is fixed, or reconciled to a named cause.
- [ ] **Step 5: Commit** — `docs(app): the workbench's doc, local runs, deploy files and CI`
- [ ] **Step 6: The PR**
  1. Push, then `gh pr create --repo PioneerAIContractors/book-to-tree-www` with a body holding:
     - `Closes #N`;
     - a summary per task;
     - the Decisions table, with every book's name taken out;
     - the follow-ups: the site plan, More tools;
     - the CI deploy key, parked (Standing gates).

     The body is public: it names no customer and no book, and gives no price and no internal host.
  2. Stop: never merge. Merging rebuilds book2tree.com from `main`; D36 keeps the app off it.

---

## Done when (the workbench PR)

| check | how it is shown |
|---|---|
| A book reaches the workbench only after our team's review approved it | Task 5's gate tests: a missing approval, a tree changed since approval and an unreadable review file are each refused and copy no pages; an approved book passes, its place answers copied with it (F2) |
| An owner can open their book from its link, find a person, fix them, answer their family's quick questions, send Tell us, and download | The screens' tests in Tasks 7 and 8, and a walk-through on a local book (`dev_serve`) checked against the spec's screens |
| The owner sees only the two kinds of question, at most three a family, and never a list | Task 2b's ordering and family tests; Task 6b's person route test |
| An answer that changes nothing leaves the tree current | Tasks 3b and 6c (F1), green |
| Our team can fix what Tell us asks through the team link, and the owner sees and can undo it | Tasks 1c, 3a, 6c and 8c, green |
| Undo works on any change, in any order, and names what depends on it | Tasks 3a, 6c and 8d, green |
| An owner can move a place in the book to anyone in it, or make it a person of their own, and the move holds over our team's review | Tasks 3a, 6b, 6c and 8e, green |
| No screen shows a word an owner never sees, and every page is named by its bare number | D29's Python checks (Tasks 2b, 3a, 4b and 6b), `expectOwnerWords` in every screen test (Tasks 7 and 8), and the label tests (D38), green |
| Workbench data cannot reach the console, nor console data the workbench | The guards of Tasks 1b, 1c and 1d, the copy tests of Task 5 and the isolation tests of Tasks 6a, 6b and 6c, green |
| The app runs on the pinned pipeline, with its own settings, and changes nothing in it | Tasks 1a and 1b; Task 9's `git -C app/pipeline status --porcelain`, empty |
| The family tree file is the publish job's text plus one header note | Task 4a's tests against the pinned pipeline's `write_ged` |
| Nothing of the app or the plan is published at book2tree.com, and the coming-soon page is unchanged | Task 1a's `_config.yml` and `.gitignore` tests; Task 9's `git diff` of the page's files, empty |
| Every Review Focus line has its test | Tasks 1a, 1b, 1c, 1d, 3a, 3b, 6a, 6b and 6c, green |
| The book's own numbers find what the spec measured on the first customer's book | Task 2a's count, written into `app/README.md` without the book's name. *(Measured 921, outside 636–776; the spec's 706 came from a script that is gone, so the lists could not be compared; two random samples of 12 were all right, and the rule was kept.)* |
| The app's suites, ruff, tsc and ESLint pass, locally and in CI | Task 9 (CI's backend job once the deploy key exists) |
| The subsystem doc exists, and `README.md` and `BRIEF.md` point to it | Task 9 |

---

## Where the site plan meets this one

The site plan (`plans/2026-12-22-book2tree-self-serve-site.md`) is written for the whole site, the workbench
included. It still describes an earlier design (owners checking the whole book, with our team's review skipped) and
a build inside `book-to-tree`. Before it is built it must be redone: built in this repo under `app/`, on this plan's
pinned pipeline (D35), taking our team's review in (the spec's flow), and dropping its own workbench tasks. It keeps
four seams:
- its upload page is spec screen 1, "Before you upload";
- after our team's review approves a site book, its run calls `draft.make_draft(dir)` and adds the book, where
  `workbench_book make` does today;
- its account sessions replace the private link inside `deps.owned_book`, the one function that checks who may
  open a book, and My books joins the bar;
- its emails tell the owner the tree is ready and answer Tell us, where our team writes by hand today.

Its upload, payment and emails also need the project lead's answers that the spec leaves open: the price and the
time to a finished tree now that our team reviews every book, and the spec's recommendations on sign-in, how long a
book is kept, the free pages and the upload limits.

---

## Later releases (milestones; each detailed into its own plan when Release 1 has merged)

**More tools**, designed in `2026-12-22-book2tree-workbench-design-full-tools.html`, behind a link a beginner never
has to open. Everything the beginner version moved there comes back for owners who want it, the first customer first:
- every question for the whole book, one at a time ("Things to check"), with the kinds our team's review handles
  today (a family the page does not print, a page turn, a date that cannot be right, a page we
  could not read, someone connected to no one);
- My tree as a chart, with check marks and "Check this family";
- a person's "Something's wrong?" with all seven choices, so an owner can change a relative or add someone without
  Tell us;
- a page: everything read from it, editing it, adding someone, and reading it again (at most 3 times a page and
  50 a book, which apply to our team too);
- going back to our first version;
- other downloads and choices.

**After More tools**, from the detailed spec's Releases 2 and 3:
- the same answer for many, after a look, undone as one step;
- the answer key scored on the first customer's finished file, pages 491–980, before any join is made for the owner;
- the pipeline's joins the book's numbers prove, made by code, labelled and undoable, once the answer key shows the
  rule is right;
- pipeline change 4 (links the book is not sure about), 6 (captions and plates), 7 (the passage about each
  person) and 8 (the book's index);
- a fresh draft with the history replayed when the pipeline improves.
