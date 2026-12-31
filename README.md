# book-to-tree-www

The home page of book2tree (https://book2tree.com), served by GitHub Pages. `BRIEF.md` says what the page
says and why. `terms.html` holds the terms, refund policy and privacy terms; the price is in both pages.

- **Preview locally:** `python3 -m http.server 8000`, then open http://localhost:8000. Opening
  `index.html` as a file shows everything except the sample excerpts, which are loaded from
  `sample/`.
- **Publish:** GitHub Pages deploys `main` / `(root)` on every push. The `CNAME` file holds the
  custom domain, book2tree.com; keep it, or Pages drops the domain.
- **Uploads:** both "Turn your book into a tree" buttons go to the app, https://app.book2tree.com/upload, and "Sign in" goes to
  https://app.book2tree.com. Until the site opened, "Notify me" links went to the Google Form at
  https://forms.gle/DX1Hvcd5wsC8ZeZDA; its responses are in its linked Google Sheet.
- **Example trees:** two links go to the app's list, https://app.book2tree.com/examples. It must be there before this
  page is published.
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

## The sample

`sample/` holds a real book processed end to end: the *Lineage Book of the National Society of
Daughters of Founders and Patriots of America*, Volume III (1913). The files are `book.pdf`,
`page.jpg` (the page shown on the site), `full-text.txt`, `extracted.csv`, `extracted-merged.csv`
and `tree.ged`.

- **`tree.ged`'s dates were standardized by hand (2026-10-12)**, from `Sept. 2, 1803` to
  `2 SEP 1803`. The export still writes dates as printed until
  [book-to-tree#1181](https://github.com/PioneerAIContractors/book-to-tree/issues/1181) lands;
  then regenerate `tree.ged` from a real export.
- **The excerpts update themselves.** `assets/sample.js` reads the "See an example" rows and
  GEDCOM record from those files. Set `data-page` on `#example` in `index.html` to the page number
  (the CSV's `image` value) that `page.jpg` shows.
- **The family-tree art does not.** It names the family on the sample page in three places:
  1. **The hand-drawn SVG art** (the opening and the "head start" illustration). Edit `KIDS`,
     `FAMILY` and the circled line in `_src/gen_art_c.py`, then run `python3 _src/gen_art_c.py`.
     It rewrites only the marked SVG blocks in `index.html`.
  2. **The phone version of the opening art**, the `art-phone` block in `index.html`. Edit the
     couple and children by hand.
  3. **The `alt` text** of both `page.jpg` images in `index.html`.

  Then rebuild the link-preview image (`assets/social-card.png`, which reuses that art):
  `python3 _src/make_social_card.py`.
