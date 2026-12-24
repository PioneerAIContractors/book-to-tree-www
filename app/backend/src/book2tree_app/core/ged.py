"""The family tree file's text, from the pipeline's own functions (app/README.md, "The download"; F4).

`ged_text` is the text half of the publish job's `scripts/run_publish.py::write_ged`: the same functions, in the
same order, none of them changed. The workbench adds one thing, a note in the file's header, which it inserts
into the text the pipeline wrote, so the pipeline's writer takes no new argument.
"""

from __future__ import annotations

import logging

from book_to_tree.export import citations, gedcom, place_standardize

log = logging.getLogger(__name__)

#: The most characters of the note on one line.
NOTE_WIDTH = 200


def ged_text(book: str, individuals, families, *, title: str, authors: list[str], head_note: str = "") -> str:
    """The `.ged` text of a stored tree, as the publish job writes it, with `head_note` in the header when given.

    Every validator warning is logged at WARNING with the book, as the publish job logs it.
    """
    individuals, families = gedcom.with_standard_places(
        individuals, families, place_standardize.standard_place_names(book))
    text = gedcom.serialize(individuals, families, source_title=title, source_author=citations.author_text(authors))
    for issue in gedcom.validate_gedcom(text):
        log.warning("%s: validator: %s", book, issue)
    if head_note.strip():
        text = _with_head_note(text, note_lines(head_note))
    return text


def note_lines(text: str) -> list[str]:
    """`1 NOTE` and then `2 CONC` lines, at most `NOTE_WIDTH` characters of text each.

    A line is never cut at a space: a reader may drop a space at either end of a CONC line, so each cut falls
    between two letters, and the pieces join back to the text exactly.
    """
    text = " ".join(text.split())
    pieces: list[str] = []
    start = 0
    while len(text) - start > NOTE_WIDTH:
        cut = start + NOTE_WIDTH
        while cut > start + 1 and (text[cut - 1] == " " or text[cut] == " "):
            cut -= 1
        if cut == start + 1:  # no two letters side by side: a cut at a space cannot be helped
            cut = start + NOTE_WIDTH
        pieces.append(text[start:cut])
        start = cut
    pieces.append(text[start:])
    return [f"1 NOTE {pieces[0]}"] + [f"2 CONC {p}" for p in pieces[1:]]


def _with_head_note(text: str, note: list[str]) -> str:
    """The note directly after the header's last line, the one before the first `0 ` record after `0 HEAD`."""
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(newline)
    head = lines.index("0 HEAD")
    end = next(i for i in range(head + 1, len(lines)) if lines[i].startswith("0 "))
    lines[end:end] = note
    return newline.join(lines)
