"""Suggestions from the book's own numbers (the workbench's pipeline change 1).

A family history prints a person twice: once in their parents' list of children, and again
with their own numbered entry a page or two later. When the merge did not join the two, the
book's numbering still says they are one person. These functions read that numbering and
SUGGEST the pair; nothing here joins anyone. The owner answers each suggestion in the
workbench (``customer.to_check``), and our team may have settled many already.

Three readings, each a list of :class:`Pair`:

* ``printed_twice`` — a parent's list of children, in order, against the numbered entries one
  generation down that follow it (two pointers, so the list order is the evidence).
* ``numbered_under`` — an entry whose number puts it under a parent whose list names it, where
  the list order did not hold.
* ``over_the_page`` — an entry cut at the foot of a page whose continuation was read as a new
  person at the top of the next.

All of it is pure: rows in the tree's shape (``export.tree_source.tree_rows``) and the pages'
readable text in, suggestions out. ``Pair.why`` is our own reason, printed by
``workbench_book make``; nothing the owner reads uses it.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping, Sequence, Set
from dataclasses import dataclass

#: How far past a parent's page the entries for its list of children may run, in scans that
#: carry rows.
WINDOW_SCANS = 3

_SPOUSE_COLUMNS = ("spouse_1_id", "spouse_2_id", "spouse_3_id", "spouse_4_id")
_DATE_COLUMNS = ("birth_date", "death_date", "marriage_1_date")
_QUOTES = "\"'\u201c\u201d\u2018\u2019"
_SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v", "esq"}
_ENTRY_NUMBER = re.compile(r"^\s*\d+\.\s")
_LINE_ENDS = (".", ")", '"', "\u201d", "?", "!")


@dataclass(frozen=True)
class Pair:
    kind: str
    a: str
    b: str
    pages: tuple[str, str]
    why: str
    #: For ``numbered_under``: the entry whose list of children names ``a`` (the question's words
    #: name that parent). Empty for the other kinds.
    under: str = ""


def book_order(rows: Sequence[Mapping[str, str]]) -> list[Mapping[str, str]]:
    """The rows by ``(image, position in rows)``."""
    return [r for _, r in sorted(enumerate(rows), key=lambda ir: (ir[1].get("image", ""), ir[0]))]


def as_printed(rows: Sequence[Mapping[str, str]], extracted: Sequence[Mapping[str, str]],
               remap: Mapping[str, str]) -> list[dict[str, str]]:
    """``rows`` (the people after the merge) in the order the book prints them, for the readings here.

    The merge joins a child's line in a list of children to the child's numbered entry, and the
    person it makes keeps the list line's id and page: read in that order, the entry seems printed
    in its parents' list. Each row is put back in the place of its own line in ``extracted`` (the
    rows extraction read, in its order), and an entry joined to a line that is not one in the place
    of its entry, with that page as its ``image``. ``remap`` takes an extracted row's id to its
    person's (``overlay.effective_remap``; a row it lacks is its own person). A row extraction never
    read stays on its page, after the rest. Copies: ``rows`` is not changed."""
    if not extracted:
        return [dict(r) for r in rows]
    own: dict[str, tuple[str, int]] = {}
    entry_line: dict[str, tuple[str, int]] = {}
    for i, r in enumerate(extracted):
        own.setdefault(r["id"], (r.get("image", ""), i))
        if entry_gen(r) is not None:
            entry_line.setdefault(remap.get(r["id"], r["id"]), (r.get("image", ""), i))

    def place(k: int, r: Mapping[str, str]) -> tuple[str, int]:
        line = own.get(r["id"])
        if entry_gen(r) is not None and (line is None or entry_gen(extracted[line[1]]) is None):
            line = entry_line.get(r["id"], line)
        return line if line is not None else (r.get("image", ""), len(extracted) + k)

    placed = sorted(((place(k, r), k, r) for k, r in enumerate(rows)), key=lambda t: (t[0], t[1]))
    return [{**r, "image": image} for (image, _), _, r in placed]


def entry_gen(row: Mapping[str, str]) -> int | None:
    """The printed generation number of an entry, or None for a row that is not one.

    ``isdecimal``, never ``isdigit``: a superscript ``⁶`` is a digit and ``int`` refuses it."""
    text = (row.get("gen_number") or "").strip()
    return int(text) if text.isdecimal() else None


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def _words(name: str) -> list[tuple[str, bool]]:
    """Each word of a name, folded and stripped of punctuation, with whether it was quoted."""
    out = []
    for raw in _fold(name).split():
        quoted = raw[:1] in _QUOTES and raw[-1:] in _QUOTES and len(raw) > 2
        word = raw.strip(_QUOTES + ".,;:()[]")
        if word:
            out.append((word, quoted))
    return out


def _name_parts(name: str) -> tuple[list[str], list[str], str]:
    """``(given words, nicknames, last word)`` of a name, a trailing suffix set aside."""
    words = _words(name)
    while len(words) > 1 and words[-1][0] in _SUFFIXES and not words[-1][1]:
        words.pop()
    nicknames = [w for w, q in words if q]
    plain = [w for w, q in words if not q]
    if len(plain) < 2:
        return plain, nicknames, ""
    return plain[:-1], nicknames, plain[-1]


def names_match(list_name: str, entry_name: str, surname: str) -> bool:
    """Whether a name in a list of children can be the entry's: its first word is the entry's
    first given word, a nickname the entry carries in quotes, or a later given word; and the
    entry carries ``surname``, or the list name carries the entry's surname itself."""
    listed = [w for w, _ in _words(list_name)]
    if not listed:
        return False
    given, nicknames, last = _name_parts(entry_name)
    if listed[0] not in set(given) | set(nicknames):
        return False
    if last and last == _fold(surname).strip():
        return True
    _, _, own = _name_parts(list_name)
    return bool(own) and own == last


def _has_parents(row: Mapping[str, str]) -> bool:
    return bool((row.get("father_id") or "").strip() or (row.get("mother_id") or "").strip())


def _has_spouse(row: Mapping[str, str]) -> bool:
    return any((row.get(c) or "").strip() for c in _SPOUSE_COLUMNS)


class _Book:
    """The rows in book order, with the lookups every reading needs."""

    def __init__(self, rows: Sequence[Mapping[str, str]]):
        self.rows = book_order(rows)
        self.by_id: dict[str, Mapping[str, str]] = {}
        for r in self.rows:
            self.by_id.setdefault(r["id"], r)
        scans = sorted({r.get("image", "") for r in self.rows})
        self.scan_index = {s: i for i, s in enumerate(scans)}
        parents = {(r.get(c) or "").strip() for r in self.rows for c in ("father_id", "mother_id")}
        entries = {r["id"] for r in self.rows if entry_gen(r) is not None}
        self.list_children: dict[str, list[Mapping[str, str]]] = {}
        for r in self.rows:
            if (entry_gen(r) is not None or _has_spouse(r) or r["id"] in parents
                    or any((r.get(c) or "").strip() for c in _DATE_COLUMNS)):
                continue
            for c in ("father_id", "mother_id"):
                pid = (r.get(c) or "").strip()
                if pid in entries:
                    self.list_children.setdefault(pid, []).append(r)

    def surname(self, z: Mapping[str, str]) -> str:
        """The surname Z's children carry: Z's own, or a woman's first husband's."""
        if (z.get("sex") or "").strip().upper() == "F":
            husband = self.by_id.get((z.get("spouse_1_id") or "").strip())
            if husband is not None:
                return _name_parts(husband.get("name", ""))[2]
        return _name_parts(z.get("name", ""))[2]

    def scan(self, row: Mapping[str, str]) -> int:
        return self.scan_index[row.get("image", "")]


def printed_twice(rows: Sequence[Mapping[str, str]]) -> list[Pair]:
    """Each parent's list of children against the parentless entries one generation down that
    follow it, paired in order."""
    book = _Book(rows)
    used: set[str] = set()
    pairs: list[Pair] = []
    for i, z in enumerate(book.rows):
        gen = entry_gen(z)
        listed = [x for x in book.list_children.get(z["id"], ()) if x["id"] not in used]
        if gen is None or not listed:
            continue
        following = []
        for r in book.rows[i + 1:]:
            if book.scan(r) - book.scan(z) > WINDOW_SCANS:
                break
            g = entry_gen(r)
            if g is not None and g <= gen:
                break
            if g == gen + 1 and not _has_parents(r) and r["id"] not in used:
                following.append(r)
        surname = book.surname(z)
        pointer = 0
        for x in listed:
            for k in range(pointer, len(following)):
                e = following[k]
                if names_match(x.get("name", ""), e.get("name", ""), surname):
                    used.update((x["id"], e["id"]))
                    pointer = k + 1
                    pairs.append(Pair(
                        "printed_twice", x["id"], e["id"], (x.get("image", ""), e.get("image", "")),
                        f"In the list of children of {z.get('name', '')}, page {z.get('image', '')}; "
                        f"the entry numbered {entry_gen(e)} on page {e.get('image', '')} follows in the "
                        f"same order."))
                    break
    return pairs


def numbered_under(rows: Sequence[Mapping[str, str]], *, taken: Set[str]) -> list[Pair]:
    """An entry with no parents whose number puts it under the nearest shallower entry, when
    that entry's list of children names it."""
    book = _Book(rows)
    used = set(taken)
    pairs: list[Pair] = []
    for i, y in enumerate(book.rows):
        gen = entry_gen(y)
        if gen is None or _has_parents(y) or y["id"] in used:
            continue
        z = next((r for r in reversed(book.rows[:i])
                  if (g := entry_gen(r)) is not None and g < gen), None)
        if z is None or entry_gen(z) != gen - 1:
            continue
        surname = book.surname(z)
        x = next((x for x in book.list_children.get(z["id"], ())
                  if x["id"] not in used and names_match(x.get("name", ""), y.get("name", ""), surname)),
                 None)
        if x is None:
            continue
        used.update((x["id"], y["id"]))
        pairs.append(Pair(
            "numbered_under", x["id"], y["id"], (x.get("image", ""), y.get("image", "")),
            f"{y.get('name', '')} is numbered {gen}, under {z.get('name', '')}, whose children "
            f"include {x.get('name', '')}.", under=z["id"]))
    return pairs


def _lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _running_head(line: str) -> bool:
    """A short line holding a number or set in capitals, which no entry starts."""
    if _ENTRY_NUMBER.match(line) or len(line.split()) >= 6:
        return False
    letters = [c for c in line if c.isalpha()]
    return any(c.isdecimal() for c in line) or (bool(letters) and line == line.upper())


def _turns(p_text: str, q_text: str) -> bool:
    p_lines = _lines(p_text)
    if not p_lines or p_lines[-1].endswith(_LINE_ENDS):
        return False
    first = next((line for line in _lines(q_text) if not _running_head(line)), None)
    return first is not None and not _ENTRY_NUMBER.match(first)


def over_the_page(rows: Sequence[Mapping[str, str]], texts: Mapping[str, str], *,
                  taken: Set[str]) -> list[Pair]:
    """An entry cut at the foot of a page, paired with the person its continuation was read as."""
    book = _Book(rows)
    on_scan: dict[str, list[Mapping[str, str]]] = {}
    for r in book.rows:
        on_scan.setdefault(r.get("image", ""), []).append(r)
    scans = sorted(set(on_scan) | set(texts))
    used = set(taken)
    pairs: list[Pair] = []
    for p, q in zip(scans, scans[1:]):
        if p not in on_scan or q not in on_scan or p not in texts or q not in texts:
            continue
        if not _turns(texts[p], texts[q]):
            continue
        e = next((r for r in reversed(on_scan[p]) if entry_gen(r) is not None), None)
        if e is None:
            continue
        surname = _name_parts(e.get("name", ""))[2]
        for r in on_scan[q]:
            if entry_gen(r) is not None:
                break
            if (_has_parents(r) or r["id"] in used
                    or not names_match(r.get("name", ""), e.get("name", ""), surname)):
                continue
            used.add(r["id"])
            pairs.append(Pair(
                "over_the_page", e["id"], r["id"], (p, q),
                f"The entry for {e.get('name', '')} runs over from page {p} to page {q}."))
    return pairs
