"""Writes the "See an example" books into index.html, from _src/examples.json and the files in examples/.

    python3 _src/make_examples.py

Everything a visitor reads there comes from the files they can download: the spreadsheet rows, the person from
the GEDCOM file, the number of people and the file sizes. Run it again after changing a file or the list. The first
book is shown open; the others are listed under it and open where they are.

Each book has a folder, examples/<folder>/, holding page.jpg (the page shown) and five files:

    <file>.pdf  <file>-full-text.txt  <file>-extracted.csv  <file>-extracted-merged.csv  <file>.ged

Its entry in examples.json says which folder and file name, the title, who wrote it and when, and:
    page             the page shown: the PDF's page number, which is the CSV's `image` and the GEDCOM's PAGE
    person           the id in the GEDCOM file of the person shown, who must cite that page
    picture_at       which part of the page picture a phone shows, from 0 (its top) to 100 (its foot)
    alt              what the page picture shows, for people who can't see it
    scans            the Internet Archive items the scans come from, each with a name for its link
    try              true when the app has the book to try (app.book2tree.com/examples/<folder>)
    living_left_out  true when people who may still be living were left out of the spreadsheets and the tree
"""
import csv
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROWS = 6  # phones show the first four (site.css)
NUMBERS = "No One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve".split()

# What each download is called, the kind of file, and the end of its name.
DOWNLOADS = [
    ("The scanned book", "PDF", ".pdf"),
    ("Full text", "TXT", "-full-text.txt"),
    ("Every person on every page", "CSV", "-extracted.csv"),
    ("Each person once, pages combined", "CSV", "-extracted-merged.csv"),
    ("The family tree", "GEDCOM", ".ged"),
]

# The lines of a person's record that phones keep; the others fold into a "⋮" there (site.css).
KEEP_1 = {"NAME", "BIRT", "DEAT", "SOUR"}
KEEP_2 = {"BIRT", "DEAT", "SOUR"}


def size_of(path):
    n = path.stat().st_size
    if n < 1_000_000:
        return f"{max(1, round(n / 1000))} KB"
    return f"{n / 1_000_000:.1f} MB" if n < 10_000_000 else f"{round(n / 1_000_000)} MB"


def sheet_rows(path, page):
    """The first people on the page with a birth or a death date, as printed: name, born, where, died."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        found = [r for r in csv.DictReader(f)
                 if r["image"] == str(page) and (r["birth_date"] or r["death_date"])]
    if not found:
        raise SystemExit(f"{path.name}: nobody on page {page} has a birth or a death date")
    return [(r["name"], r["birth_date"], r["birth_place"], r["death_date"]) for r in found[:ROWS]]


def table(rows, title):
    heads = ("Name", "Born", "Where", "Died")
    out = [f'<table class="ex-rows" role="table" aria-label="Rows from the spreadsheet of {escape(title)}">',
           '  <thead role="rowgroup"><tr role="row">'
           + "".join(f'<th scope="col" role="columnheader">{h}</th>' for h in heads) + "</tr></thead>",
           '  <tbody role="rowgroup">']
    for name, born, where, died in rows:
        # Phones show the name and these short lines in place of the other three columns.
        birth = (f"b. {born}" + (f", {where}" if where else "")) if born else where
        lines = [t for t in (birth, f"d. {died}" if died else "") if t]
        cells = "".join(f'<td role="cell">{escape(v)}</td>' for v in (name, born, where, died))
        short = "".join(f"<span>{escape(t)}</span>" for t in lines)
        out.append(f'    <tr role="row">{cells}<td class="sum" role="cell">{short}</td></tr>')
    return out + ["  </tbody>", "</table>"]


def person_record(ged, person, page):
    """The person's lines in the GEDCOM file."""
    found = re.search(rf"^0 {re.escape(person)} INDI$.*?(?=^0 )", ged, re.M | re.S)
    if not found:
        raise SystemExit(f"{person} is not in the GEDCOM file")
    lines = found.group(0).rstrip("\n").split("\n")
    if f"2 PAGE {page}" not in lines:
        raise SystemExit(f"{person} does not cite page {page}")
    return lines


def gedcom(lines):
    """The record as the page shows it, with the lines that cite the book marked."""
    out, parent, kept_before = [], "", True
    for i, line in enumerate(lines):
        level, tag = line.split(" ")[:2]
        if level == "1":
            parent = tag
        kept = i == 0 or (level == "1" and tag in KEEP_1) or (level == "2" and parent in KEEP_2)
        if not kept and kept_before:
            out.append('<span class="ged-gap" aria-hidden="true">⋮\n</span>')
        kept_before = kept
        text = escape(line, quote=False)
        if parent == "SOUR":
            text = f"<mark>{text}</mark>"
        end = "" if i == len(lines) - 1 else "\n"
        out.append(f"{text}{end}" if kept else f'<span class="ged-more">{text}{end}</span>')
    return "".join(out)


def scans_line(scans):
    def link(name, item):
        return f'<a href="https://archive.org/details/{item}">{name}</a>'
    if len(scans) == 1:
        return "Scans from the " + link("Internet Archive", scans[0][1]) + "."
    return "Scans from the Internet Archive: " + ", ".join(link(escape(n), item) for n, item in scans) + "."


def example(book, ged):
    """One book's page picture, excerpts and downloads."""
    folder = ROOT / "examples" / book["folder"]
    where = f"examples/{book['folder']}"
    title, page = book["title"], book["page"]
    width, height = jpeg_size(folder / "page.jpg")
    record = person_record(ged, book["person"], page)
    cited = "pages" if sum(line.startswith("2 PAGE ") for line in record) > 1 else "page"
    out = ['<div class="example-grid">',
           '  <div class="ex-left">',
           '    <figure class="card ex-page">',
           f'      <img src="{where}/page.jpg" width="{width}" height="{height}" loading="lazy"'
           f' style="--at: {book["picture_at"]}%"',
           f'           alt="{escape(book["alt"])}">',
           f"      <figcaption>Page {page} of the scanned PDF</figcaption>",
           "    </figure>"]
    if book.get("try"):
        out += ['    <div class="card ex-try">',
                "      <h4>Try this book</h4>",
                "      <p>Use it as if it were yours: look people up, read the pages, fix a name or a date. It is a "
                "demonstration, so nothing you change is saved.</p>",
                f'      <p><a class="button" href="https://app.book2tree.com/examples/{book["folder"]}">'
                "Open it in the workbench</a></p>",
                "    </div>"]
    out += ['    <div class="card ex-dl">',
           "      <h4>Download this book</h4>",
           '      <ul class="downloads">']
    for name, kind, end in DOWNLOADS:
        path = folder / f"{book['file']}{end}"
        out.append(f'        <li><a href="{where}/{path.name}" download><svg aria-hidden="true">'
                   f'<use href="#i-download"/></svg><span class="dl-name">{name}</span>'
                   f'<span class="dl-kind"><span class="dl-type">{kind}</span> '
                   f'<span class="dl-size">{size_of(path)}</span></span></a></li>')
    out.append("      </ul>")
    if book.get("living_left_out"):
        out.append('      <p class="dl-note">People who may still be living are left out of the spreadsheets and the '
                   "tree.</p>")
    out += [f'      <p class="dl-note">{scans_line(book["scans"])}</p>',
            "    </div>",
            "  </div>",
            '  <div class="ex-out">',
            '    <div class="card ex-card ex-sheet">',
            "      <h4>In the spreadsheet</h4>",
            '      <div class="table-scroll">']
    out += ["        " + line for line in
            table(sheet_rows(folder / f"{book['file']}-extracted.csv", page), title)]
    out += ["      </div>",
            "    </div>",
            '    <div class="card ex-card ex-ged">',
            "      <h4>In the GEDCOM file</h4>",
            f'      <pre class="gedcom">{gedcom(record)}</pre>',
            '      <p class="ged-note"><span class="ged-key" aria-hidden="true"></span>'
            f"The highlighted lines cite the {cited} this person came from.</p>",
            "    </div>",
            "  </div>",
            "</div>"]
    return out


def jpeg_size(path):
    """A JPEG's width and height, from its frame header."""
    data, at = path.read_bytes(), 2
    while data[at] == 0xFF:
        marker, length = data[at + 1], int.from_bytes(data[at + 2:at + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[at + 7:at + 9], "big"), int.from_bytes(data[at + 5:at + 7], "big")
        at += 2 + length
    raise SystemExit(f"{path}: not a JPEG this script can read")


def main():
    books = json.loads((ROOT / "_src" / "examples.json").read_text(encoding="utf-8"))
    out = []
    for i, book in enumerate(books):
        path = ROOT / "examples" / book["folder"] / f"{book['file']}.ged"
        ged = path.read_text(encoding="utf-8-sig").replace("\r", "")
        people = f"{len(re.findall(r'^0 @[^@]+@ INDI$', ged, re.M)):,} people"
        title, by = escape(book["title"], quote=False), escape(book["by"], quote=False)
        body = example(book, ged)
        if i == 0:
            out += ['<div class="ex-first">',
                    f"  <h3>{title}</h3>",
                    f'  <p class="ex-by">{by}<span class="ex-dot">&nbsp;·</span> <span class="ex-count">{people}</span></p>',
                    *("  " + line for line in body),
                    "</div>",
                    '<div class="ex-more">',
                    f"  <h3>{NUMBERS[len(books) - 1]} more books</h3>",
                    "  <p>Choose any book to see its example and download its files.</p>"]
            continue
        out += [f'  <details class="ex-book" id="example-{book["folder"]}">',
                f'    <summary><span class="ex-name"><span class="ex-title">{title}</span>',
                f'      <span class="ex-by">{by}<span class="ex-dot">&nbsp;·</span> <span class="ex-count">{people}</span></span></span>',
                '      <span class="ex-see"><span class="when-shut">See this example</span>'
                '<span class="when-open">Close</span></span></summary>',
                *("    " + line for line in body),
                "  </details>"]
    out.append("</div>")

    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    indent = " " * 8
    block = "<!-- examples:start -->\n" + "".join(f"{indent}{line}\n" for line in out) + indent + "<!-- examples:end -->"
    html, n = re.subn(r"<!-- examples:start -->.*?<!-- examples:end -->", lambda _: block, html, flags=re.S)
    if n != 1:
        raise SystemExit("index.html must hold one examples:start and one examples:end marker")
    index.write_text(html, encoding="utf-8")
    print(f"{len(books)} books written to index.html")


if __name__ == "__main__":
    main()
