# book2tree coming-soon page: brief

Internal working notes. `_config.yml` keeps this file off the published site.

## Decided (2026-10-06)

- **Who it's for:** genealogists holding a scanned PDF of an old family-history book whose
  author is long gone. Not the book's author: someone who has the Word file probably has the
  GEDCOM too.
- **The promise:** upload a scanned PDF of the book; a few hours later, download
  1. the full text,
  2. the extraction CSV and the merged-extraction CSV,
  3. a GEDCOM of the tree.
- **Framing:** a head start to check, not a finished tree. For example: "a first draft of your
  tree, with every person linked to the page of the book they came from, so you can check it."
- **Input:** scanned PDFs only. Don't mention born-digital PDFs.
- **Call to action:** a "Notify me when it launches" button that links to a one-question
  Google Form (email address). Answers land in a Google Sheet. No form code on the site.
- **Price:** not mentioned. The FAQ says pricing will be announced before launch.
- **Who:** book2tree is a service of GeneFun, Inc. (https://genefun.com). Contact: Dallan Quass,
  dallan@genefun.com.
- **Second job, sending consulting work to GeneFun (decided 2026-10-12):** the page also points
  organizations to genefun.com, without taking the top of the page away from the sign-up.
  "by GeneFun" sits beside the wordmark; a "Have a whole collection?" section before the FAQ
  speaks to libraries, archives, genealogy societies and publishers, with a quieter outlined button
  to genefun.com and Dallan's email; the FAQ answer gives Dallan's background ("was CTO of
  FamilySearch and has built genealogy software ever since", worded so a 20-year-old title doesn't
  read as current); and the footer calls GeneFun an AI consulting firm. The sign-up list stays
  book2tree-only, as the promise under the buttons says: no consulting email to it, and no
  "I'm an organization" question on the form.
- **Privacy:** the PDFs people upload and everything made from them are private to the person
  who uploaded them; we don't share or sell data. Said at the upload step and in the FAQ.
  Under both sign-up buttons: "We'll only use your email to tell you about book2tree." The
  page itself loads nothing from other sites (its fonts are self-hosted); only the sign-up
  form is on Google.
- **Launch:** December 1, 2026. "Opens Dec. 1" in the header badge, and the full date under the
  button, in the FAQ and on the link-preview image.
- **Sample:** `sample/` holds a real book processed end to end (the 1913 DFPA Lineage Book,
  Volume III). Its GEDCOM dates were standardized by hand on 2026-10-12, ahead of the export
  doing it itself (book-to-tree#1181).
- **Hosting:** GitHub Pages from `PioneerAIContractors/book-to-tree-www`, at book2tree.com
  (registered at GoDaddy). The repo is public. Static HTML/CSS, no build step. The workbench app
  is not in this repo: it runs on its own box at `app.book2tree.com`.
- **The workbench:** where an owner reads the family tree our team reviewed, fixes it and
  downloads it. Its code is in the private repo `book-to-tree-app`. Nothing on this page links
  to it yet.
- **Name:** book2tree, matching the domain. In the wordmark the "2" is a terracotta copperplate
  script (Pinyon Script), the hand of old family registers.
- **Design:** direction C, "Family Tree": warm cream with sage and terracotta, Fraunces headings,
  Nunito Sans text, and the family tree growing out of the book page. Picked 2026-10-06 from
  three directions plus the first draft on a design-shotgun board (rated 5/5). Its phone layout
  was then simplified, because the first version was too busy to read on a phone.

## Changed 2026-12-23 and 2026-12-24 (supersedes the lines above where they differ)

- **Price:** $19 a book plus 10¢ a page, plus sales tax where it applies. Full refund within 30 days of paying.
- **Payment:** Stripe takes the payment. Once Stripe grants Managed Payments, the terms add that Stripe is the merchant of record and that card statements read LINK.COM* BOOK2TREE.
- **No person checks a book before its owner sees it** (2026-12-24). The pages never say our team checks the results.
- **Kept:** the book and its results for 30 days after paying, then deleted.
- **Terms:** governed by Utah law.
- **The promise:** ready to review online within two business days; then download.
- **Privacy:** no longer "only you": our staff and the service providers listed in terms.html see the book.
- **Launch:** January 2027. The page names no day.
- **Uploads:** up to 2 GB.
- **Terms:** terms.html (terms, refunds, privacy), linked from the footer and the FAQ.

## Changed for the opening (supersedes the lines above where they differ)

- **Call to action:** "Turn your book into a tree", twice, to https://app.book2tree.com/upload. The "Notify me" links and every
  "Opens January" are gone. The header has "Sign in", for someone coming back to their tree.
- **"by GeneFun" is gone from beside the wordmark** (2026-12-31). GeneFun is still named in the collections section, the
  FAQ, the footer, the terms and the copyright line.
- **The January sale:** 30% off every book paid for by January 31, 2027. The app takes it off at payment; no code. The
  page marks what belongs to the sale `in-sale` and what replaces it `after-sale`, and `assets/sale.js` switches them
  when January 31 is over everywhere on earth, as the app does. The terms give the date and stay true after it.
- **Example trees:** a section before the price, and a link under the first button, lead to
  https://app.book2tree.com/examples: 10 trees anyone may look through and nobody can change.
- **Kept:** the book and its results for 64 days after paying (was 30), as the app does. Refunds stay at 30 days.
- **Link-preview image:** its pill shows the price in place of the opening date.

## Changed 2026-12-31, after the opening (supersedes the lines above where they differ)

- **Examples:** nine real books take the place of the one sample in "See an example". The first is open, and a visitor
  can open any of the others and download its files. README, "The examples", says how to change them. They are files to
  download; the app's 10 example trees are trees to look around online.
- **The app's example trees aren't live yet,** so no link promises them. Both links that did go to "See an example" for
  now. README, "Example trees", says how to bring them back.
- **What we say about them:** our team did review these nine, and the page says so. Right beside it, the page says that a
  customer's own book comes as a first draft to check. Nowhere else does a page say our team checks anything.
- **A third "Turn your book into a tree" button** stands under the examples, where a visitor has just seen what they
  would get.

## Facts the page may rely on (checked against book-to-tree, 2026-10-06)

- **Input:** a scanned PDF, meaning each page is an embedded image. A born-digital PDF with
  no page images is refused at upload. Uploads up to 4 GiB.
- **Outputs:** OCR full text, page by page. The extraction CSV has one row per person per
  page, with names, dates and places copied as printed. The merged CSV combines the same
  person across pages into one row. The GEDCOM is version 5.5.1.
- **Citations:** every person in the GEDCOM cites the page of the book they came from. A
  person merged from several pages cites every one of those pages.
- **Review:** today a lead reviews each book before merge and export. The self-serve flow
  (upload, then download a few hours later with no review) is what's "coming soon". "A few
  hours" is the target, not a measurement.

## Audience

- Genealogists skew older: large type, strong contrast, plain words, obvious buttons.
- Pages like this get shared in Facebook genealogy groups, so the social preview card
  (Open Graph tags and image) matters.

## Still open

- How long uploads and outputs are kept, and whether people can delete them. The page promises
  only that they're private and never shared or sold.

## Next

- Live at https://book2tree.com since 2026-10-08, with HTTPS enforced; GitHub renews the
  certificate itself. Sign-ups land in the Google Form's linked Sheet.
- Optional polish, from a Claude Code session in this repo: `/design-review` (a visual check
  that fixes what it finds) and `/qa` (links, the form, the social card). `/design-shotgun`
  shows other visual directions. With no OpenAI key in `~/.gstack/openai.json`, it makes HTML
  wireframes instead of image mockups.

## Google Form setup

- One question: the email address. Use a short-answer question, or Settings → Responses →
  Collect email addresses → **Responder input**, which doesn't require a Google sign-in.
- If the form is made under a Google Workspace account, turn off **Restrict to users in
  <domain>**, or visitors hit a sign-in wall.
- Leave **Limit to 1 response** off. It forces visitors to sign in.
- Link the responses to a Sheet.
