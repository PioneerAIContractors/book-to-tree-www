# book-to-tree-www

The home page of book2tree (https://book2tree.com), served by GitHub Pages. `BRIEF.md` says what the page
says and why. `terms.html` holds the terms, refund policy and privacy terms; the price is in both pages.

- **Preview locally:** `python3 -m http.server 8000`, then open http://localhost:8000.
- **Publish:** GitHub Pages deploys `main` / `(root)` on every push. The `CNAME` file holds the
  custom domain, book2tree.com; keep it, or Pages drops the domain.
- **Uploads:** the three "Turn your book into a tree" buttons go to the app, https://app.book2tree.com/upload, and "Sign in" goes to
  https://app.book2tree.com. Until the site opened, "Notify me" links went to the Google Form at
  https://forms.gle/DX1Hvcd5wsC8ZeZDA; its responses are in its linked Google Sheet.
- **Example trees:** the app is to have a list of 10, at https://app.book2tree.com/examples. On 2026-12-31 it wasn't there
  yet, and visitors landed on the sign-in page. So for now the link under the first button, and the button in "Look
  through your tree online", go to "See an example" on this page. When the list is live, revert the commit that wrote
  this line: that brings both links and their words back.
- **The January sale ends by itself** (`assets/sale.js`). In February, take out what is marked `in-sale`, unwrap what is
  marked `after-sale`, and remove `assets/sale.js` and its rules in `assets/site.css`.
- **Fonts are self-hosted** (`assets/fonts.css`, `assets/fonts/` with their OFL licenses), so
  a visit sends nothing to Google. `_src/vendor_fonts.py` re-downloads them if they change.
- **Internal notes stay off the site.** Pages builds with Jekyll, which skips `_src/` and
  dot-folders, and `_config.yml` excludes `BRIEF.md`, `README.md`, `DESIGN.md` and `CLAUDE.md`.
  Add any new internal file to that list.

## The workbench

The workbench, the app where a book's owner checks and fixes their family tree, is not here. Its code moved to the
private repo `book-to-tree-app` on 2026-12-24 and is served at `app.book2tree.com`. This repo holds static pages only.

## The examples

"See an example" shows nine real books that our team reviewed, with files to download. (The app's example trees, above,
are something else: trees to look around online.) The first book is open. The others are listed under it, and each opens
where it is. `_src/examples.json` is the list, `examples/<folder>/` holds a book's files, and `_src/make_examples.py`
writes the books into `index.html`, between its `examples:start` and `examples:end` markers.

- **"Try this book"** shows on a book with `"try": true`: its link is the workbench on that book,
  https://app.book2tree.com/examples/<folder>, where nothing a visitor changes is saved. Set it only once the app has the
  book (the app's README, "The examples").
- **To add or change a book:** put its page picture and its five files in `examples/<folder>/`, edit
  `_src/examples.json`, and run `python3 _src/make_examples.py`. The top of the script says what each field means.
  Never edit the books in `index.html` by hand: the next run writes over them.
- **Every number and excerpt on the page is read from the files people download,** so the two cannot disagree.
- **Page numbers are the PDF's.** Page 240 of the PDF is `image` 240 in the spreadsheets and `PAGE 240` in the
  GEDCOM file.
- **Only books that are out of copyright.** The scans come from the Internet Archive, and each book links to its item
  there. FamilySearch's own images must not be used: its terms don't allow them on another site.
- **Left out of the spreadsheets and the trees:** people who are on no page of the book, and, in the three books less
  than 100 years old (Daniel, Weldin and Hogg), anyone who may still be living. Do the same for a new book.
- **Size:** the folder is about 286 MB, and it stays in git's history. GitHub refuses a file over 100 MB, and Pages
  allows about 1 GB for the whole site.

## The art's sample

`sample/` holds the book the page's art was drawn from: the *Lineage Book of the National Society of
Daughters of Founders and Patriots of America*, Volume III (1913). The page uses only `page.jpg` now. The other files
there, and `assets/sample.js`, belong to the example that was on the page until December 2026, and nothing loads them.

- **The art doesn't follow the files.** It names the family on that page in three places:
  1. **The hand-drawn SVG art** (the opening and the "head start" illustration). Edit `KIDS`,
     `FAMILY` and the circled line in `_src/gen_art_c.py`, then run `python3 _src/gen_art_c.py`.
     It rewrites only the marked SVG blocks in `index.html`.
  2. **The phone version of the opening art**, the `art-phone` block in `index.html`. Edit the
     couple and children by hand.
  3. **The `alt` text** of the `page.jpg` image in `index.html`.

  Then rebuild the link-preview image (`assets/social-card.png`, which reuses that art):
  `python3 _src/make_social_card.py`.
