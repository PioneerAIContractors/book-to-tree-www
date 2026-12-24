# The book2tree workbench (Release 1)

The workbench is where a book's owner reads the family tree our team reviewed, fixes what is wrong in it, and
downloads it. It is served on its own at `app.book2tree.com`. The coming-soon page at `book2tree.com` is a
different thing: GitHub Pages publishes it from this repo, and publishes nothing under `app/`.

**The specs.** There are three, kept outside git beside the checkout (`book2tree-workbench-plan/`, D37):

| spec | what it is |
|---|---|
| `2026-12-22-book2tree-workbench-design.html` | **the beginner version, which this release builds.** Its screens and its words win over the other two. |
| `2026-12-22-book2tree-workbench-design-full-tools.html` | "More tools": everything the beginner version moved behind a link (a later release) |
| `2026-12-22-book2tree-workbench-design-detailed.html` | the first, detailed design, kept for its Releases 2 and 3 |

The plan beside them numbers its decisions D1–D38. This doc cites them by number and holds the rules the code
follows. This repo is public, so this doc names no customer and quotes no book.

**Where the code is.**

| path | what |
|---|---|
| `app/backend/src/book2tree_app/` | the API (`book2tree_app.app:app`), the store, the links, the builds, the ops module `workbench_book` |
| `app/backend/src/book2tree_app/core/`, `checks/` | the library: the history and its compile, the owner's questions, the draft, the download. It never imports the API or the console |
| `app/backend/sql/` | the workbench's own database |
| `app/backend/tests/` | the backend's tests, every person in them made up |
| `app/frontend/` | the screens: a Vite and React project of its own |
| `app/deploy/` | the unit, the Caddyfile, the IAM policy and `deploy.sh` |
| `app/PIPELINE_COMMIT`, `app/scripts/get_pipeline.sh`, `app/py` | the pinned pipeline, and the Python that runs on it |

## The pipeline (D35)

The app is a thin layer over the pipeline (the private `book-to-tree` repo): its tree build, review overlay, upload
gate, merge and GEDCOM writer. It runs the pipeline exactly as the pipeline is tested.

- `app/PIPELINE_COMMIT` names one `book-to-tree` commit.
- `app/scripts/get_pipeline.sh [--from <local clone>]` makes `app/pipeline/` a checkout of exactly that commit,
  runs `uv sync --extra dev --frozen` there (the pipeline's own lock), and installs this app into that
  environment with `uv pip install --no-deps -e app/backend`. It refuses a checkout with local changes: nothing
  ever edits a file in `app/pipeline/`, which git ignores.
- `app/py` runs that environment's Python. Every command in this doc starts with it.

**Why editable, and why no submodule.** The pipeline finds its tracked data (`backend/data/`) three folders above
`config.py`, so a built wheel would point it into the virtualenv; the editable install keeps it in the checkout.
A git submodule would break book2tree.com: Pages checks out submodules when it builds the site, and cannot read a
private repo.

**Moving the pin** is a commit of its own: change `app/PIPELINE_COMMIT`, run `get_pipeline.sh`, and run the whole
suite on the new commit before committing.

## What Pages publishes, and what this repo may hold (D36, D37)

- `_config.yml` excludes `app/` and `book2tree-workbench-plan/`, and `.gitignore` names the app's local files
  (`app/pipeline/`, `app/backend/.env`, `app/backend/data-dev/`, `node_modules`, `dist`) and the plan folder.
  `tests/test_home.py` fails unless both stand. The coming-soon page's files are never changed by the app.
- The app's code is public; nothing else is. Every key, token and database URL lives in `app/backend/.env` on a
  box, and `.env.example` holds placeholders only. Tests use made-up people and lines. Commit messages, issues and
  PRs name no customer and no book. CI reads the private pipeline only through a read-only deploy key held as the
  secret `PIPELINE_DEPLOY_KEY`, which a pull request from a fork never receives.

## Kept apart from the console (D2–D5)

An owner's book must be theirs alone, and a workbench bug must not reach the console. The rules that hold it:

- **Its own process.** `book2tree_app.app` mounts no console router. The console is used only through four
  modules, each imported by its full name: `api.data`, `api.guest`, `api.store` and `api.routers.books`.
  `tests/test_app_isolation.py` holds that, that the library imports neither the app nor the console, and that
  nothing imports a model client.
- **Its own bucket and database.** Workbench books live in `book2tree-customers` (`S3_BUCKET`) and in their own
  Postgres database (`CUSTOMER_DATABASE_URL`). `settings.assert_customer_environment` refuses the internal bucket on
  S3, any `DATABASE_URL`, and a `.env` the pipeline loaded. The app's startup, `rebuild_one` and `workbench_book`
  all call it with the same four arguments. `store_pg.assert_customer_database` refuses a database that holds the
  console's tables. With no `DATABASE_URL`, the console modules the workbench reads through take their
  no-database paths.
- **Its own settings (D4).** `book2tree_app/__init__.py` loads `app/backend/.env`, then sets
  `PYTHON_DOTENV_DISABLED=1`, so the pipeline's `config` never loads the pipeline's own `.env`. It raises if the
  pipeline's `config` was imported first.
- **Its own box (D5).** `app.book2tree.com` runs on a 4 GB box of its own (Ops, below).

The workbench's IAM user cannot read the internal bucket: `app/deploy/customer-policy.json` names only
`book2tree-customers`, held by `tests/test_deploy_files.py`.

## Making a workbench book (D6, D18)

**A workbench book is made only from a book our team's review approved,** and "approved" is the publish job's own
definition. `draft.review_refusals` asks the upload gate's rules through the gate's own functions: a reviewer and
a lead (two people) approved its merge review, a lead who is not the merge reviewer approved its tree review, it is
not held, and the stored tree is the approved version. A review file that cannot be read is itself a refusal,
naming the file. It never asks the FamilySearch ledger, since the workbench publishes nothing. Because the rules
are the gate's own, the two cannot drift apart.

On the processor box, which holds the ops profile that may read the internal bucket:

```bash
app/py -m book2tree_app.workbench_book make --source <dir> --title "<title>" --profile <ops profile>
```

1. Without `--apply` it is a dry run: it counts what it would copy, prefix by prefix, and copies nothing.
2. With `--apply` it copies the book's `extracted/` prefix **and its place answers** (`output/<dir>/` place
   standardization, `draft.book_files`) into the customer bucket under the same keys, with server-side
   `copy_object`. The source is never written. The place answers come first because the approved version's
   digest covers them: a copy without them is a tree nobody approved, and the family tree file names its places by
   them (F2).
3. It asks `review_refusals` of the copy. Any refusal deletes the copy and names every reason.
4. `draft.check_source` refuses a copy without `extracted-merged.csv`, the merge's audit or a stored tree.
5. Only then does it copy the OCR and the page images. A book that fails the gate costs no image copy.
6. `draft.make_draft` writes the owner's questions and the draft (the reviewed overlay, the rows, the grouping)
   once. Every later rebuild starts from the draft.
7. It prints the count of every kind of question, zeros included, and every question on one line with its reason,
   for our team to read before the owner's link is sent.
8. It adds the book (a random `uid`, D7) and prints **two links**: the owner's and the team's. Only their hashes
   are kept.

A failure anywhere after the copy starts deletes the copy, place answers included, and adds no book. Nobody is
handed a half-made book.

The other subcommands. Those that change something are dry runs until `--apply`:

| subcommand | what it does |
|---|---|
| `link --uid <uid> [--team]` | a new owner's (or team) link. It ends the old one and every session it opened, and leaves the other link's sessions open. |
| `list` | every workbench book: uid, title, directory, the day it was made, its changes (owner and team), its open messages |
| `messages [--uid <uid>] [--all]` | the open Tell us messages (all of them with `--all`) |
| `answered <id> --note "<what we did>"` | marks a message answered |
| `remove --uid <uid>` | deletes the book's prefixes and place answers in the customer bucket, checks nothing is left, then removes its row (D15) |

## Who may open a book (D8, D32)

A book opens from its private link, `https://app.book2tree.com/open#<key>`.

- The key is in the URL's fragment, so it never reaches a server log or a `Referer`. The page posts it to
  `/api/open` and drops it from the address at once; only its SHA-256 is stored.
- Opening starts a session for that one book (`CUSTOMER_SESSION_DAYS`, 30 by default), in an `HttpOnly`,
  `SameSite=Lax` cookie named `b2t_session`. It is `Secure` unless the app's origin is `http://localhost`.
- Every request to the API must carry `X-Book2tree: 1`. The custom header forces a CORS preflight, which stops
  cross-site requests.
- Another book's `uid`, read or write, answers the same `404 {"detail": "No such book."}` as a `uid` that never
  existed. A link replaced or a book removed answers `401 {"detail": "Open your book from its link."}` on the next
  request and writes nothing.
- A book made a moment ago on the processor box is served at once: no route asks the console's cached book list;
  the workbench's own store says which books exist.

**One function decides who may open a book: `deps.owned_book`.** The site's sign-in will replace only it.

**The team link** (D32) opens the same workbench with `author = "team"` on the session. A team session has
everything the owner has, plus Team tools on a person (change a relative, add one). Every line it writes reads
"Our team fixed …" in the owner's My changes, where the owner can undo it.

## The owner's questions (D17, D23)

**Only two kinds of question reach the owner, and only on a family they open:** "Is this the same person?" and
"Family, or only mentioned?". A person's page shows the open questions that name the person or anyone in their
family (parents, husbands or wives, children, and their parents' other children): at most
`to_check.FAMILY_MAX = 3`, strongest first, never as a list. There is no list of questions for the whole book.

| kind | asks | from |
|---|---|---|
| `printed_twice` | Is this the same person? | the book's own numbers: a parent's list of children against the numbered entries one generation down that follow it, in order (`checks.book_numbers`) |
| `numbered_under` | Is this the same person? | an entry whose number puts it under a parent whose list names it, where the list's order did not hold |
| `over_the_page` | Is this the same person? | an entry cut at the foot of a page whose continuation was read as a new person at the top of the next |
| `only_mentioned` | Family, or only mentioned? | people a page only mentions (`checks.only_mentioned`) |
| `same_name_nearby` | Is this the same person? | two people with one name a few pages apart, in different groups: the weakest reason, so last |

**The book's own numbers.** Measured on 24 December 2026 on a family history of about 1,160 pages and 27,628
entries from our corpus, before our team's review: `printed_twice` finds **921** pairs and `numbered_under` 76.
The spec says 706. That figure came from a first version of the rule whose script is gone, so the two lists cannot
be compared. Two random samples of 12 of the 921 were all right, and the rule was kept. **A reviewed book asks far
fewer:** these are pairs the merge did not join, and our team's merge review settles most of them before a book is
made. The count `make` prints is the number for that book.

**People only mentioned.** A candidate is a row with no parent, spouse or child link and no birth or death date,
which either:
1. the role filter kept (it read a role word but found a reason to keep the row); or
2. carries an office, in its own name ("Governor Abbott") or within `WORDS_BEFORE` words before its surname on the
   page ("In the days of Governors Abbott, Barlow and Crane").

A candidate is shown on a family, so it needs an **anchor**: the nearest row above it on the same page that has a
link. Candidates sharing a page and an anchor are one question. Nothing here leaves anyone out until the owner says
so.

**Made once, answered through the history.** The questions are made when the book is made, from the reviewed tree,
and never again: an owner part-way through must not find them changed under them (D23). An answer is a change
(below). "Not sure, skip" writes nothing, so a skipped question is asked again next time. A question whose people
have since been left out, or are no longer in the tree under those ids, counts as done.

**Every kind is counted where the team reads it.** The owner never sees a table of kinds, so `make` prints the count
of each, zeros included. Zero is a real finding.

## The words an owner never sees (D29)

They are one list, `app/backend/src/book2tree_app/core/never_shown.json` ("merge", "duplicate", "record", "split",
"bucket", "gedcom", "scan", …). Two checks read it, so they cannot drift:

- `words.problems(text)` names every listed word or phrase in a text, as whole words, case folded. The Python tests
  run it over every string the API sends for a screen: questions, whys, answers, effects, captions, banners, change
  sentences, refusals, and the file's note.
- `app/frontend/src/test/ownerWords.ts` reads the same file. Every screen test ends with `expectOwnerWords` over
  what it rendered, and `copy.test.ts` runs it over every string in `copy.ts`.

Both checks fail when the list is short (fewer than 30 entries) or moved, rather than passing. **To add a word,** add
it to the JSON.

Pronouns and relation words follow the recorded sex (he, his, son, husband; she, her, daughter, wife). They, their,
child, parent and "married to" stand in when it is not known.

## Page labels (D38)

A page is named by its number: `labels.page_label(scan)` is the scan's page number (`book_to_tree.page_number`), or
the scan itself when it holds none. Every sentence that names a page says "page {label}" or "Page {label}". The
console's own page titles are never used, because they already say "Page", which made "on page Page 47".

## The history and the rebuild (D20–D22, D25, D33, D34)

**Every change is one line in `customer_changes`:** who made it (`owner` or `team`), its kind, its parameters, a
label in the owner's words, its page, the question it answers, when it was made, when it was undone, and the ids it
made. The tree is never edited directly.

| kind | who | writes to the book's review overlay |
|---|---|---|
| `edit_person` | owner, team | `entries[id].edits` |
| `join` | owner, team | `regroups` |
| `split` | owner, team | `regroups` |
| `move_entry` | owner, team | `regroups` |
| `leave_out` | owner, team | `treeExcludes` |
| `not_same` | owner, team | nothing (two people stay two people) |
| `answer` | owner, team | nothing ("Family, keep them" keeps them) |
| `set_parents`, `set_spouse` | team | `entries[id].edits` |
| `remove_marriage` | team | `droppedMarriages` |
| `add_person` | team | `adds` |

An owner session sending a team kind is refused with "That cannot be changed here." and writes nothing (D33).

**Why a join, a split and a move write `regroups`:** it is merge review's bucket screen's own key, and the overlay
lets a regroup win over `merges` and `unmerges`. A join written to those keys would be silently ignored for every
entry our team regrouped. So every entry of a group keys on its earliest-page entry (a group of one keys on
itself), and the owner's move and our team's review are one kind of edit, through the merge's own collapse. A
person our team added is not an entry: joining one moves what was added onto the other person (D25).

A person's edits are written under **every** entry of the group they end in. The merge keeps one entry as the
person's id, and which one can change with a join or a split; an edit keyed on the old id would silently not apply.

**The compile.** `compile.compile_overlay` starts from the draft's overlay (copied from the reviewed book and never
altered) and applies every line in force, in order. The child process then builds the tree with the pipeline's
`tree_build.build`, with no model, and stores it. **Undo of any line is a compile without it.**

**The rebuild** (`builds.py`, `rebuild_one.py`):

- Builds run on the app box, one at a time, in a child process (`python -m book2tree_app.rebuild_one --uid …`,
  from any directory) started from a thread in the API. A crash or a big build stays out of the API.
- Requests for one book are coalesced. A build takes every line in force when it starts and records `built_seq`
  (the newest line it took) and `built_edits`. The book's `edits` counter moves on every change, every undo and
  every failed line, because an undo adds no line. If it moved meanwhile, one more build follows.
- **A line that changes nothing in the tree** (`not_same`, `answer`) moves `edits` with no build: a book current
  before it is marked built through it (`BuildQueue.unchanged`, F1). Without this, "Updating your tree…" would show
  for ever.
- On API start, every book whose `built_edits` is below its `edits` is queued again.
- Reads serve the last stored tree. Each response carries `{building, builtThrough, latest, error}`, and the
  screens say "Updating your tree…" until the last two match.
- **A build that fails keeps the previous tree.** Every line after `built_seq` is marked failed ("This change could
  not be made."), the build runs again without them, and the error is logged with the book's uid. A change that
  could not be made stays in My changes, saying so, and cannot be undone, since it is not in force.

**Measured** while planning: a whole-tree build of a mid-sized book took 2.86 s, and one console splice 8.4 s,
peaking at 333 MB. The largest book we plan for is 2.4 times that size. Those numbers sized the 4 GB box.

**Undo and dependents** (D22). Any line can be undone, in any order, by the owner or the team, whoever made it. A
later line depends on it when it names a person the line made: someone added, a person split off, or the id a join
left them under. Undo with dependents answers 409, naming them ("Undoing this also undoes 1 later change that
depends on it."). Confirmed, it undoes the line and its dependents as one step. Undone lines stay in My changes,
greyed, with the time. A change naming a person left out is refused until that is undone.

## Tell us (D31)

Tell us is a message to our team: its text, the person and page it was sent from (both may be empty), and when.
`POST /api/books/{uid}/messages` keeps it in `customer_messages`, at most 2,000 characters (`MESSAGE_MAX_CHARS`)
and 20 a book a day (`MESSAGES_PER_DAY`). Our team reads them with `workbench_book messages`, makes the fix through
the team link, and records it with `answered <id> --note … --apply`. In Release 1 our team replies to the owner by
hand, through the person who corresponds with them. The site plan's emails replace that.

## How we put people together (D34, spec screen 8)

It is merge review's bucket screen, rebuilt on the workbench API for the owner and our team.

- **The list** (`GET /together`): every person in the current tree made from two or more entries, most entries
  first, then by folded name, then id, 50 at a time, with a cursor and **no total**. The screen never says how many
  there are. It opens from a link on My tree and on any person made from two or more places. It is never the first
  screen, and nothing on it has to be done: the spec's first rule is that an owner starts from their family, never
  from a count of problems.
- **A person's places** (`GET /people/{pid}/entries`): each entry's page, its paragraph with the given name marked,
  a caption ("a child of {father} and {mother}"), and, when someone on the page has an entry of their own under
  that first name, who. The entries are read the merge's way, never by a printed id alone.
- **Move…** searches the whole book and sends `move_entry {person, entries, to}`, where `to` is a person or `""`
  for "A new person of their own". The entry of its own on the page comes first.
- **+ Add a place** searches every entry in the book (`/places`: part of a name, or a page number) and sends
  `move_entry` from that place's person to this one.
- **These are all different people** asks first, then sends `split` with every entry but the first apart.

A search that failed says "Something went wrong. Please try again.", never that no one matches (F6).

## The download (D12, D13)

The download is one family tree file (GEDCOM 5.5.1), written from the current stored tree on each request and never
stored. `core.ged` calls the pipeline's own functions (place names, the serializer, the validator) rather than
changing them, so the file is the publish job's text plus one header note: when it was made, from which book, and
that our team checked it. People left out are already absent, because the compile writes them to `treeExcludes`.
Its name is the book's title (`The-Fenwick-Family-History.ged`). It is written only for a book with a draft, which
exists only after the review gate passed at `make` (`tests/test_deliverables.py`).

## Removal (D15)

`workbench_book remove --uid <uid> --apply` deletes the book's prefixes and place answers in the customer bucket,
stops if anything is left, then removes its row. Its changes, messages and sessions go with the row
(`ON DELETE CASCADE`). Nothing of the book is left behind.

## Running it locally

```bash
app/scripts/get_pipeline.sh --from ~/book-to-tree     # once, and whenever app/PIPELINE_COMMIT moves
# copy a reviewed book's local files under app/backend/data-dev/: extracted/, ocr_output/, images/, output/
# or make the made-up one, "The Fenwick Family of Ohio" (about 10 seconds; --force makes it again):
BOOK_TO_TREE_DATA_DIR=app/backend/data-dev app/py -m book2tree_app.dev_book
BOOK_TO_TREE_DATA_DIR=app/backend/data-dev CUSTOMER_STORE=memory \
  app/py -m uvicorn book2tree_app.dev_serve:create_app --factory --reload --port 8100
cd app/frontend && npm install && npm run dev            # the screens on :5174; Vite passes /api to :8100
```

`dev_serve` (DEV ONLY, F7) adds every book directory under the local `extracted/` to the in-memory store and
prints its owner's link and team link, the same on every start. It gives a book with no draft one through
`draft.make_draft`, **without asking our team's review**: a laptop has no review store. That is why it refuses
anything but local storage and `CUSTOMER_STORE=memory`, and why no unit runs it (`tests/test_deploy_files.py`). The
real way in is `workbench_book make`. A book opens under the title in its `dev-title.txt` when it has one, else
under its directory's name.

`dev_book` (DEV ONLY) writes a made-up family history in `fenwick-family/`, so the workbench can be tried with no
real book on the laptop. Everyone in it is invented. It is written the way the pipeline leaves a book: a picture of
each page, the page's text as read, one row per person per page as extraction writes them, then the pipeline's own
merge and tree build, with no model asked. The book has the habits the owner's questions are for: one branch's
lists of children give first names only, a son is listed by the name he went by, two generals and a judge are
named in passing, and cousins share a grandfather's name. The same seed always makes the same book.

A local book needs what a reviewed book has: its stored tree and its merge's files (`extracted.csv`,
`extracted-merged.csv`, `merge-audit.csv`). Without `merge-audit.csv` the build keeps the merged rows as they are,
so Same person, Together and Move change nothing. On the memory store a build runs in the API's own thread
(`builds.in_process`): a child process could not see the store's books. The store empties on every restart, and
`--reload` restarts on every save, so the changes made so far are forgotten; `dev_serve` then builds any book whose
files still hold them again from its draft (`dev_serve.forgotten_builds`).

**Tests.**

```bash
app/py -m pytest app/backend/tests -q
app/py -m ruff check app/backend
cd app/frontend && npx vitest run && npm run build && npm run lint      # Node 22
```

`tests/test_store_pg_live.py` runs against a real Postgres when `CUSTOMER_TEST_DATABASE_URL` names a scratch
database, and skips otherwise.

## Ops

**Two boxes** (D5):

- **The app box** serves `app.book2tree.com`: 4 GB, Caddy and `book2tree-app.service` alone, from a checkout of
  this repo at `/home/ubuntu/book2tree-app`. The unit runs `app/py -m uvicorn book2tree_app.app:app --host
  127.0.0.1 --port 8100`. Its builds are its child processes (D21), so its memory limit covers them, and it is the
  unit the box is sized for. `app/deploy/Caddyfile` serves `app/frontend/dist`, sends `/api/*` to
  `127.0.0.1:8100` on the same origin (no CORS, a first-party cookie), keeps hashed assets a year, and answers
  every other path with `index.html`.
- **The processor box** runs `workbench_book` by hand, from its own checkout at the same path. It holds the ops
  profile that may read the internal bucket (`make --profile`). No unit runs there.

**The settings.** Each checkout's `app/backend/.env` is written from `app/backend/.env.example`. It **never sets
`DATABASE_URL`**: every workbench process refuses to start with it (D3). The unit sets no `Environment=` of its
own. No model key is needed, since nothing in the workbench asks a model.

**Deploying,** on the app box from the checkout's root: `app/deploy/deploy.sh`. It pulls `main`, puts the pipeline
at the pin, applies the database schema (`app/py -m book2tree_app.db_init`, a second run changes nothing), builds
the page into `dist.new` and stops unless it holds `index.html`, restarts the unit and waits up to 60 s for
`/api/health` (printing the unit's last 50 journal lines if it never answers), and only then swaps `dist.new` in,
keeping `dist.prev`. It never touches the coming-soon page or GitHub Pages. `tests/test_deploy_files.py` holds
these lines, read with comments stripped.

**CI** (`.github/workflows/app-tests.yml`) runs on a push to `main` and on pull requests that touch the app. The
backend job checks out the pipeline at `app/PIPELINE_COMMIT` with the deploy key, runs the tests against a
`postgres:16` service (so the live store test runs) and ruff, and checks the pipeline was left untouched; it runs
only for a push or a pull request from this repo. The frontend job runs `npm ci`, vitest, the build and ESLint on
Node 22.

**What still needs a go** (none of it is code): the `book2tree-customers` bucket and its IAM user, the workbench
database, the pipeline's deploy key for CI, the app box and its DNS record, every deploy, our team's review of the
first book, making it, and handing its link to anyone outside the team.

## What Release 1 leaves to later

- **The site plan**: the site's upload and payment, and the emails. It keeps four seams: its upload page is spec
  screen 1; after our team's review approves a site book, its run calls `draft.make_draft` where `make` does
  today; its account sessions replace the private link inside `deps.owned_book`, and My books joins the bar; and
  its emails tell the owner the tree is ready and answer Tell us.
- **More tools** (the full-tools spec): every question for the whole book, My tree as a chart, a person's seven
  "Something's wrong?" choices, editing a page and reading it again, going back to our first version, and other
  downloads.
