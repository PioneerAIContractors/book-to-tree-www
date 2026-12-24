"""What the workbench's screens read about a book (D17, D23, D29, D34): a person, a question card, a page, a
search row, a place, a line of the history — every sentence in the owner's words.

A book's view — the current tree, its rows, everyone's family, the entries each person is made from and the
search index — is built once per tree and kept by the app (`ViewCache`), replaced when a build or a line
moves the book's counters. Nothing else is cached. The history is read fresh on every request.

Entries are read the merge's way (`dedup.pipeline.merge_records`, CLAUDE.md: a printed id is not a key) and
grouped by the current overlay's `effective_remap`.
"""

from __future__ import annotations

import re
import threading
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from book_to_tree import config, storage
from book_to_tree.dedup.pipeline import merge_records
from book_to_tree.export.gedcom import Individual
from book_to_tree.name_placeholders import has_no_given_name
from book_to_tree.ocr.render import readable_paragraphs
from book_to_tree.page_number import page_number
from book_to_tree.review import overlay, tree_build

from book2tree_app import finding
from book2tree_app.checks.book_numbers import entry_gen
from book2tree_app.core import current, history, shape, to_check, words
from book2tree_app.core.labels import page_label
from book2tree_app.core.to_check import Item
from book2tree_app.model import CustomerBook, Message

QUOTE_MAX = 300
#: Characters kept each side of a fact in its quote: one line, as the spec's Fix a spelling or date shows it.
FACT_SIDE = 70
_YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")
FACT_TAGS = (("born", "BIRT"), ("christened", "CHR"), ("died", "DEAT"), ("buried", "BURI"))
SAME_PERSON_AS = "same_person_as"


fold = finding.fold


# ── the view of one book ────────────────────────────────────────────────────────────────────
@dataclass
class View:
    dir: str
    people: dict[str, Individual]
    families: dict
    kin: dict[str, shape.Kin]
    names: dict[str, str]
    given: dict[str, str]
    sexes: dict[str, str]
    row_order: list[str]
    records: list[dict]
    record_by_id: dict[str, dict]
    person_of_record: dict[str, str]
    entries: dict[str, list[str]]
    items: list[Item]
    scans: list[str]
    readable: dict[int, list[Path]] = field(default_factory=dict)
    _texts: dict[str, list[str] | None] = field(default_factory=dict)
    #: The search indexes, made at the first search (two requests at once may both make one; either will do).
    _found_people: finding.Index | None = field(default=None, repr=False)
    _found_places: finding.Index | None = field(default=None, repr=False)
    _people_order: dict[str, tuple] = field(default_factory=dict, repr=False)

    def paragraphs(self, scan: str) -> list[str] | None:
        if scan not in self._texts:
            text = current.page_text(self.dir, scan, self.readable)
            self._texts[scan] = None if text is None else readable_paragraphs(text)
        return self._texts[scan]


def records_of(rows: Sequence[Mapping[str, str]]) -> list[dict]:
    """The book's entries as the merge reads them: each printed id made unique the merge's way."""
    return merge_records(rows)


def _scan_key(scan: str) -> tuple[int, str]:
    return page_number(scan), scan


def entries_by_person(records: Sequence[Mapping[str, str]], remap: Mapping[str, str]) -> dict[str, list[str]]:
    """``{person: [entry id, …]}``, earliest page first, then the order of the rows."""
    out: dict[str, list[tuple]] = {}
    for n, r in enumerate(records):
        rid = r.get("id") or ""
        if rid:
            out.setdefault(remap.get(rid, rid), []).append((_scan_key(r.get("image", "")), n, rid))
    return {pid: [rid for *_k, rid in sorted(v)] for pid, v in out.items()}


def build_view(dir_name: str) -> View:
    ext = config.EXTRACTED_DIR / dir_name
    built = tree_build.stored(ext)
    if built is None:
        raise LookupError(f"{dir_name}: no stored tree")
    people = built.individuals
    rows = current.read_rows(dir_name)
    _header, raw = storage.read_rows(ext / config.EXTRACTED_CSV_NAME)
    records = records_of(raw)
    remap = overlay.effective_remap(ext)
    # One scan per page: the rows' images, then any page read that no row is on, by its first text file.
    readable = current.readable_pages(dir_name)
    images = {r.get("image", "") for r in records if r.get("image")}
    numbered = {page_number(s) for s in images}
    scans = sorted(images | {paths[0].stem for n, paths in readable.items() if n not in numbered}, key=_scan_key)
    return View(
        dir=dir_name, people=people, families=built.families, kin=shape.kin(people, built.families),
        names={pid: p.name for pid, p in people.items()}, given={pid: p.given for pid, p in people.items()},
        sexes={pid: p.sex for pid, p in people.items()},
        row_order=[r["id"] for r in rows if r.get("id") in people] + sorted(set(people) - {r.get("id") for r in rows}),
        records=records, record_by_id={r["id"]: r for r in records if r.get("id")},
        person_of_record={r["id"]: remap.get(r["id"], r["id"]) for r in records if r.get("id")},
        entries=entries_by_person(records, remap), items=to_check.read(dir_name) or [], scans=scans,
        readable=readable)


class ViewCache:
    """One view per book, kept while the book's counters (its last build and its newest line) stand still."""

    def __init__(self):
        self._lock = threading.Lock()
        self._views: dict[str, tuple[tuple, View]] = {}

    def get(self, book: CustomerBook) -> View:
        key = (book.built_seq, book.built_edits, book.edits, book.build_error)
        with self._lock:
            held = self._views.get(book.uid)
            if held is not None and held[0] == key:
                return held[1]
        view = build_view(book.dir_name)
        with self._lock:
            self._views[book.uid] = (key, view)
        return view


# ── who a person is ─────────────────────────────────────────────────────────────────────────
def first_word(view: View, pid: str) -> str:
    w = (view.given.get(pid) or view.names.get(pid) or "").split()
    return w[0] if w else ""


def _pages(p: Individual) -> list[str]:
    return list(p.source_images) or ([p.image] if p.image else [])


def first_page(view: View, pid: str) -> str:
    pages = _pages(view.people[pid])
    return pages[0] if pages else ""


def _event(p: Individual, tag: str):
    return next((e for e in p.events if e.tag == tag or (tag == "CHR" and e.precise_tag == "CHR")), None)


def _date(p: Individual, tag: str) -> str:
    e = _event(p, tag)
    return (e.date or "") if e else ""


def life(view: View, pid: str) -> str:
    p = view.people[pid]
    return words.life_line(_date(p, "BIRT"), _date(p, "DEAT"))


def _by_sex(sex: str, male: str, female: str, either: str) -> str:
    return {"M": male, "F": female}.get((sex or "").strip().upper(), either)


def _and_more(first: str, n: int) -> str:
    return f"{first} and {n} more" if n else first


def _children_clause(view: View, pid: str) -> str:
    kids = view.kin[pid].children
    if not kids:
        return ""
    word = _by_sex(view.sexes.get(pid, ""), "father of", "mother of", "parent of")
    return f"{word} {_and_more(view.names.get(kids[0], ''), len(kids) - 1)}"


def _spouse_clause(view: View, pid: str) -> str:
    spouses = view.kin[pid].spouses
    if not spouses:
        return ""
    return f"{_by_sex(view.sexes.get(pid, ''), 'husband of', 'wife of', 'married to')} {view.names.get(spouses[0], '')}"


def _parents_clause(view: View, pid: str) -> str:
    parents = view.kin[pid].parents
    if not parents:
        return ""
    word = _by_sex(view.sexes.get(pid, ""), "son of", "daughter of", "child of")
    return f"{word} {' and '.join(view.names.get(x, '') for x in parents[:2])}"


def relation_line(view: View, pid: str) -> str:
    """The parents, else the first husband or wife, else the first child and how many more; else ``""``."""
    return _parents_clause(view, pid) or _spouse_clause(view, pid) or _children_clause(view, pid)


def who_line(view: View, pid: str) -> str:
    """The parents when known; else the husband or wife and the children; else ``""``: the quote this line
    captions sits under its page's number already."""
    if line := _parents_clause(view, pid):
        return line
    return ", ".join(c for c in (_spouse_clause(view, pid), _children_clause(view, pid)) if c)


def person_row(view: View, pid: str) -> dict:
    """A row of a list of people: the name, who they are (``""`` when nothing is known but the page, which the
    row shows beside the name) and the page they are first on."""
    parts = [x for x in (life(view, pid), relation_line(view, pid)) if x]
    return {"id": pid, "name": view.names.get(pid, ""), "line": " · ".join(parts),
            "page": page_label(first_page(view, pid)), "group": fold(view.names.get(pid, ""))}


def relative(view: View, rid: str, pid: str) -> dict:
    """A relative of ``pid``: ``printed`` is false when the book gave no name, ``workedOut`` when the link is
    the one-parent fill's (the tree's ``inferred_parents``, labelled "inferred" in the `.ged`)."""
    r = view.people[rid]
    me = view.people[pid]
    worked_out = rid in me.inferred_parents.values() or pid in r.inferred_parents.values()
    k = view.kin.get(rid)
    family = {view.people[x].surname for x in (pid, *(k.parents if k else ()), *(k.spouses if k else ()))
              if x in view.people and view.people[x].surname}
    return {"id": rid, "name": r.name, "sex": r.sex,
            "printed": not has_no_given_name(r.given, r.surname, family), "workedOut": worked_out}


# ── quotes ──────────────────────────────────────────────────────────────────────────────────
def _find(text: str, mark: str) -> re.Match | None:
    return re.search(rf"(?<!\w){re.escape(mark)}(?!\w)", text, re.IGNORECASE) if mark else None


Printed = tuple[int, int, int]
"""Where a name is printed: the paragraph, then its start and end in it."""


def _printed(paragraphs: Sequence[str] | None, mark: str) -> list[Printed]:
    if not mark:
        return []
    pattern = re.compile(rf"(?<!\w){re.escape(mark)}(?!\w)", re.IGNORECASE)
    return [(i, m.start(), m.end()) for i, p in enumerate(paragraphs or ()) for m in pattern.finditer(p)]


#: What follows a name that names a place, not a person: "Lebanon, Warren Co., Ohio", "CLINTON COUNTY", "Union
#: Twp." Many counties and townships carry a man's name, and a book prints them often.
_PLACE_AFTER = re.compile(r"\s*(?:co|county|twp|township)\b", re.IGNORECASE)


def _as_a_name(paragraphs: Sequence[str] | None, printed: Sequence[Printed]) -> list[Printed]:
    """The places in ``printed`` where a person's name is printed as theirs, not as a county's or a township's;
    every place when each is one (the screens mark the same, `Quote.tsx`)."""
    kept = [p for p in printed if paragraphs and not _PLACE_AFTER.match(paragraphs[p[0]], p[2])]
    return kept or list(printed)


def quote_of_text(scan: str, label: str, paragraphs: Sequence[str] | None, marks: Sequence[str],
                  caption: dict | None, at: Printed | None = None) -> dict:
    """The paragraph holding the first mark, or one entry's own place ``at``, cut to :data:`QUOTE_MAX` characters
    around it. With ``at``, ``focus`` is where it falls in the text: the one place the screens mark."""
    first = at or next(iter(_as_a_name(paragraphs, _printed(paragraphs, marks[0] if marks else ""))), None)
    text, focus = "", None
    if first is not None and paragraphs:
        n, s, e = first
        para = paragraphs[n]
        start = max(0, s - QUOTE_MAX // 2)
        end = min(len(para), start + QUOTE_MAX)
        start = max(0, end - QUOTE_MAX)
        cut = para[start:end]
        before = "…" if start else ""
        text = before + cut.strip() + ("…" if end < len(para) else "")
        if at is not None:
            shift = len(before) - start - (len(cut) - len(cut.lstrip()))
            focus = [s + shift, e + shift]
    return {"scan": scan, "label": label, "text": text, "marks": list(marks), "focus": focus, "caption": caption}


def mention_marks(paragraphs: Sequence[str] | None, names: Sequence[str]) -> list[str]:
    """What to mark for each person a page only mentions: the name as printed when the page has it whole
    ("General Silas Dunn"), else its last word ("Crane" of "President Crane", printed "Presidents Crane, Abbott
    and Barlow")."""
    marks = []
    for name in names:
        words_ = name.split()
        if not words_:
            continue
        whole = " ".join(words_)
        marks.append(whole if any(_find(p, whole) for p in paragraphs or ()) else words_[-1])
    return marks


def quote(view: View, scan: str, marks: Sequence[str], caption: dict | None = None) -> dict:
    return quote_of_text(scan, page_label(scan), view.paragraphs(scan), marks, caption)


def record_mark(paragraphs: Sequence[str] | None, r: Mapping[str, str]) -> str:
    """What a quote of one entry marks: its name as printed when the page has it whole ("General Silas Dunn"),
    else its first word (a child the page lists by first name only, "Children: Ada, Tom")."""
    whole = " ".join((r.get("name") or "").split())
    if whole and any(_find(p, whole) for p in paragraphs or ()):
        return whole
    return _record_given(r)


def own_place(paragraphs: Sequence[str] | None, on_page: Sequence[Mapping[str, str]],
              r: Mapping[str, str]) -> tuple[str, Printed | None]:
    """An entry's mark (:func:`record_mark`) and its own place on its page, among the entries ``on_page`` in the
    page's order. The nth entry printing a name quotes the nth place the page prints it (two Amos Reeds, father
    and son), past every place that is only part of another entry's longer name ("Jasper" in "Jasper Otis
    Hollis", where a child listed as "Children: Jasper" is not) or names a county ("Warren Co."). An entry past
    the places printed takes the last."""
    mark = record_mark(paragraphs, r)
    same, longer = [], set()
    for other in on_page:
        other_mark = record_mark(paragraphs, other)
        if fold(other_mark) == fold(mark):
            same.append(other.get("id"))
        elif len(other_mark) > len(mark):
            longer.add(other_mark)
    taken = [t for m in longer for t in _printed(paragraphs, m)]
    printed = _as_a_name(paragraphs, _printed(paragraphs, mark))
    free = [p for p in printed if not any(t[0] == p[0] and t[1] <= p[1] and p[2] <= t[2] for t in taken)] or printed
    if not free:
        return mark, None
    nth = same.index(r.get("id")) if r.get("id") in same else 0
    return mark, free[min(nth, len(free) - 1)]


def entry_quote(view: View, r: Mapping[str, str], caption: dict | None = None) -> dict:
    """One entry's own line from its page, its name marked once."""
    scan = r.get("image", "")
    paragraphs = view.paragraphs(scan)
    mark, at = own_place(paragraphs, [o for o in view.records if o.get("image") == scan], r)
    return quote_of_text(scan, page_label(scan), paragraphs, [mark], caption, at)


def person_quote(view: View, pid: str, scan: str, caption: dict | None = None) -> dict:
    """A person's line from ``scan``: their entry there as printed (:func:`entry_quote`), so a name the owner has
    fixed still finds its line; else the first place the page prints their first name now."""
    for rid in view.entries.get(pid, ()):
        r = view.record_by_id.get(rid) or {}
        if r.get("image") == scan:
            q = entry_quote(view, r, caption)
            if q["text"]:
                return q
    return quote(view, scan, [first_word(view, pid)], caption)


def _unique(forms) -> list[str]:
    return list(dict.fromkeys(f for f in forms if f))


def date_forms(date: str) -> list[str]:
    """How a page may print a tree date, most exact first: as the tree has it, spelled out ("ABT 1920" printed
    "about 1920"), then its year alone."""
    return _unique([date.strip(), words.owner_date(date).strip(), *re.findall(r"\b\d{4}\b", date)[-1:]])


def place_forms(place: str) -> list[str]:
    """How a page may print a tree place: whole, then its first part ("Clinton" of "Clinton, Kennebec, Maine")."""
    return _unique([place.strip(), place.split(",")[0].strip()])


def fact_printed(paragraphs: Sequence[str] | None, own: Printed | None, dates: Sequence[str],
                 places: Sequence[str]) -> tuple[Printed | None, list[str]]:
    """Where a fact is printed, and what to mark: the first of its date's forms, then of its place's, that the
    page prints. Each is taken at its first place after the person's own place ``own`` in that paragraph, else
    its first place on the page; the line is cut around the date, else the place."""
    at, marks = None, []
    for forms in (dates, places):
        for form in forms:
            found = _printed(paragraphs, form)
            if found:
                after = [f for f in found if own and f[0] == own[0] and f[1] >= own[2]]
                at = at or (after or found)[0]
                marks.append(form)
                break
    return at, marks


def line_around(paragraphs: Sequence[str], at: Printed) -> str:
    """The line of a paragraph around one place: :data:`FACT_SIDE` characters each side, cut at a space."""
    n, s, e = at
    para = paragraphs[n]
    start, end = max(0, s - FACT_SIDE), min(len(para), e + FACT_SIDE)
    if start and (space := para.find(" ", start, s)) >= 0:
        start = space + 1
    if end < len(para) and (space := para.rfind(" ", e, end)) >= 0:
        end = space
    return ("…" if start else "") + para[start:end].strip() + ("…" if end < len(para) else "")


def fact_quote(view: View, pid: str, e) -> dict | None:
    """The line a fact is printed on, its date and place marked as printed: what Fix a spelling or date shows
    under the fact's boxes. None when the page prints neither."""
    scan = e.image or first_page(view, pid)
    if not scan or not (e.date or e.place):
        return None
    paragraphs = view.paragraphs(scan) or []
    on_page = [o for o in view.records if o.get("image") == scan]
    own = next((at for rid in view.entries.get(pid, ())
                if (r := view.record_by_id.get(rid) or {}).get("image") == scan
                and (at := own_place(paragraphs, on_page, r)[1]) is not None), None)
    at, marks = fact_printed(paragraphs, own, date_forms(e.date or ""), place_forms(e.place or ""))
    if at is None:
        return None
    return {"scan": scan, "label": page_label(scan), "text": line_around(paragraphs, at), "marks": marks,
            "focus": None, "caption": None}


def _person_quote(view: View, pid: str, scan: str) -> dict:
    return person_quote(view, pid, scan, {"name": view.names.get(pid, ""), "line": who_line(view, pid)})


# ── questions ───────────────────────────────────────────────────────────────────────────────
def item_state(view: View, item: Item, answered: Mapping[str, str], left: set[str]) -> str:
    if item.key in answered:
        return "answered"
    if any(pid in left or pid not in view.people for pid in to_check.named(item)):
        return "changed"
    return "open"


def item_json(view: View, item: Item, *, state: str = "open") -> dict:
    labels = {s: page_label(s) for s in item.pages}
    if item.kind == "only_mentioned":
        marks = mention_marks(view.paragraphs(item.pages[0]), [view.names.get(pid, "") for pid in item.people])
        quotes = [quote(view, item.pages[0], marks)]
    else:
        quotes = [_person_quote(view, pid, scan) for pid, scan in zip(item.people, item.pages, strict=False)]
    kind = item.kind if item.kind != SAME_PERSON_AS else "same_name_nearby"
    shaped = Item(item.key, kind, item.people, item.pages, item.suggestion, item.size)
    names, given, sexes = view.names, view.given, view.sexes
    return {
        "key": item.key, "kind": item.kind, "question": to_check.QUESTION[kind],
        "why": "" if item.kind == SAME_PERSON_AS else to_check.why_text(shaped, names, given, sexes, labels),
        "quotes": quotes,
        "answers": [{"key": k, "label": label} for k, label in
                    [*to_check.answers_of(shaped, sexes), to_check.SKIP]],
        "effect": to_check.effect_text(shaped, names, given, sexes, view.kin),
        "banner": "" if item.kind == SAME_PERSON_AS else to_check.banner_reason(shaped, names, given, labels),
        "people": [{"id": pid, "name": names.get(pid, ""), "first": first_word(view, pid)} for pid in item.people],
        "state": state,
    }


def compare_item(view: View, a: str, b: str) -> dict:
    """Two people the owner chose, as an "Is this the same person?" card (Same person as…)."""
    return item_json(view, Item("", SAME_PERSON_AS, (a, b), (first_page(view, a), first_page(view, b)),
                                {"join": [a, b]}, 2))


def questions_for(view: View, pid: str, changes: Sequence[history.Change]) -> dict:
    answered, left = history.answered(changes), history.left_out(changes)
    open_items = [i for i in view.items if item_state(view, i, answered, left) == "open"]
    shown = to_check.for_family(open_items, shape.circle(view.kin, pid))
    return {"about": view.names.get(pid, ""), "items": [item_json(view, i) for i in shown]}


# ── a person ────────────────────────────────────────────────────────────────────────────────
def _page(scan: str) -> dict | None:
    return {"scan": scan, "label": page_label(scan)} if scan else None


def _pairing_page(view: View, pid: str, spouse: str) -> str:
    """The first page, earliest first, with an entry of one of the two naming the other as spouse: where the book
    pairs them when it gives no marriage of its own."""
    for a, b in ((pid, spouse), (spouse, pid)):
        for rid in view.entries.get(a, ()):
            r = view.record_by_id.get(rid) or {}
            if any(view.person_of_record.get(x, x) == b
                   for n in history.SPOUSE_SLOTS if (x := r.get(f"spouse_{n}_id"))):
                return r.get("image", "")
    return ""


def facts(view: View, pid: str) -> list[dict]:
    p = view.people[pid]
    out = []
    for kind, tag in FACT_TAGS:
        e = _event(p, tag)
        if e is None and kind != "born":
            continue
        out.append({"kind": kind, "date": words.owner_date(e.date or "") if e else "",
                    "place": (e.place or "") if e else "", "spouse": "", "page": _page(e.image) if e else None,
                    "quote": fact_quote(view, pid, e) if e else None})
    married = []
    for key in sorted(p.fams):
        fam = view.families.get(key)
        if fam is None:
            continue
        spouse = next((x for x in (fam.husband_id, fam.wife_id) if x and x != pid), "")
        m = fam.marriage
        scan = (m.image if m else "") or (_pairing_page(view, pid, spouse) if spouse else "")
        married.append({"kind": "married", "date": words.owner_date(m.date or "") if m else "",
                        "place": (m.place or "") if m else "", "spouse": view.names.get(spouse, ""),
                        "page": _page(scan), "quote": None})
    died_at = next((n for n, f in enumerate(out) if f["kind"] in ("died", "buried")), len(out))
    return out[:died_at] + married + out[died_at:]


def left_out_seq(changes: Sequence[history.Change], pid: str) -> int | None:
    return next((c.seq for c in history.active(changes) if c.kind == "leave_out"
                 and pid in c.params.get("people", ())), None)


def person_json(view: View, pid: str, changes: Sequence[history.Change]) -> dict:
    k = view.kin[pid]
    scan = first_page(view, pid)
    return {
        "id": pid, "name": view.names.get(pid, ""), "first": first_word(view, pid), "sex": view.sexes.get(pid, ""),
        "life": life(view, pid), "facts": facts(view, pid),
        "parents": [relative(view, x, pid) for x in k.parents],
        "spouses": [relative(view, x, pid) for x in k.spouses],
        "children": [relative(view, x, pid) for x in k.children],
        "entries": len(view.entries.get(pid, [])), "leftOut": left_out_seq(changes, pid),
        "quote": person_quote(view, pid, scan) if scan else None,
        "questions": questions_for(view, pid, changes),
    }


# ── search ──────────────────────────────────────────────────────────────────────────────────
def _birth_year(p: Individual) -> int:
    m = _YEAR.search(_date(p, "BIRT"))
    return int(m.group(1)) if m else 10_000


def _people_index(view: View) -> finding.Index:
    if view._found_people is None:
        index = finding.Index()
        for pid, p in view.people.items():
            years = {m.group(1) for e in p.events for m in _YEAR.finditer(e.date or "")}
            index.add(pid, names=(p.name, *p.alt_full_names), places=[e.place or "" for e in p.events],
                      numbers=[*years, *{page_label(s) for s in _pages(p)}])
        view._people_order = {pid: (" ".join(finding.words(p.name)), _birth_year(p), pid)
                              for pid, p in view.people.items()}
        view._found_people = index
    return view._found_people


def search(view: View, q: str) -> list[dict]:
    """Everyone ``q`` finds (`finding`: every word of it matches a name, the start of one, a name spelled a
    little differently, a place, a year or a page; everyone when it is empty). Best match first, then by name
    and birth year, so people with one name sit together."""
    found = _people_index(view).find(q)
    order = view._people_order
    # Among people who match as well, the name with fewer words is the closer one ("Amos Reed" before
    # "Amos Lyle Reed"); one name has one count, so people with one name still sit together.
    key = order.__getitem__ if found is None else (lambda pid: (len(order[pid][0].split()), *order[pid]))
    return [person_row(view, pid) for pid in finding.ranked(found, view.people, key)]


# ── entries and places ──────────────────────────────────────────────────────────────────────
def _record_given(r: Mapping[str, str]) -> str:
    w = (r.get("name") or "").split()
    return w[0] if w else ""


def _name_now(view: View, rid: str) -> str:
    pid = view.person_of_record.get(rid, rid)
    return view.names.get(pid) or (view.record_by_id.get(rid) or {}).get("name", "")


def caption(view: View, r: Mapping[str, str]) -> str:
    parents = [x for x in (r.get("father_id"), r.get("mother_id")) if x]
    if parents:
        return "a child of " + " and ".join(_name_now(view, x) for x in parents)
    spouse = next((r.get(f"spouse_{n}_id") for n in history.SPOUSE_SLOTS if r.get(f"spouse_{n}_id")), "")
    if spouse:
        return f"married to {_name_now(view, spouse)}"
    return "named on this page"


def own_entry(view: View, r: Mapping[str, str]) -> dict | None:
    """Another person on the entry's page whose name starts with its given name and who has a printed number:
    where a place cut from a list of children most likely belongs."""
    given = fold(_record_given(r))
    if not given:
        return None
    mine = view.person_of_record.get(r["id"], r["id"])
    linked = {r.get(c) for c in ("father_id", "mother_id", *(f"spouse_{n}_id" for n in history.SPOUSE_SLOTS))}
    for other in view.records:
        if other.get("image") != r.get("image") or other["id"] == r["id"] or other["id"] in linked:
            continue
        pid = view.person_of_record.get(other["id"], other["id"])
        if (pid != mine and pid in view.people and entry_gen(other) is not None
                and fold(other.get("name", "")).split()[:1] == [given]):
            return {"id": pid, "name": view.names.get(pid, ""), "sex": view.sexes.get(pid, "")}
    return None


def place_json(view: View, rid: str) -> dict:
    r = view.record_by_id[rid]
    pid = view.person_of_record.get(rid, rid)
    scan = r.get("image", "")
    return {"entry": rid, "person": pid, "personName": view.names.get(pid) or r.get("name", ""),
            "personPlaces": len(view.entries.get(pid, [])), "scan": scan, "label": page_label(scan),
            "quote": entry_quote(view, r), "caption": caption(view, r),
            "ownEntry": own_entry(view, r)}


def together(view: View) -> list[str]:
    """Every person made from two or more entries: most entries first, then the name, then the id (D34)."""
    many = [pid for pid, e in view.entries.items() if len(e) >= 2 and pid in view.people]
    return sorted(many, key=lambda pid: (-len(view.entries[pid]), fold(view.names.get(pid, "")), pid))


def search_places(view: View, q: str) -> list[str]:
    """The entries ``q`` finds by their printed name or their page, the way `search` finds people: best match
    first, then by name and page."""
    if view._found_places is None:
        index = finding.Index()
        for r in view.records:
            if r.get("id"):
                index.add(r["id"], names=[r.get("name", "")], numbers=[page_label(r.get("image", ""))])
        view._found_places = index

    def order(rid: str) -> tuple:
        r = view.record_by_id[rid]
        return fold(r.get("name", "")), _scan_key(r.get("image", ""))

    return finding.ranked(view._found_places.find(q), view.record_by_id, order)


# ── pages and the history ───────────────────────────────────────────────────────────────────
def page_rows(view: View, scan: str) -> list[dict]:
    return [person_row(view, pid) for pid in view.row_order if scan in _pages(view.people[pid])]


def change_json(c: history.Change) -> dict:
    return {"seq": c.seq, "author": c.author, "kind": c.kind, "label": c.label, "page": c.page,
            "at": c.created_at.isoformat(), "undoneAt": c.undone_at.isoformat() if c.undone_at else None,
            "failed": c.failed, "canUndo": c.undone_at is None and not c.failed}


# ── Tell us ─────────────────────────────────────────────────────────────────────────────────
#: How a message keeps the person it was sent about: their name then, and their id (`routers.changes`).
_SENT_ABOUT = re.compile(r"^(?P<name>.*) \((?P<id>[^()]+)\)$")


def message_json(view: View, m: Message) -> dict:
    """A message to our team, with the person and the page it was sent about, to open: the person by their
    name now, or the name it was sent with when they are no longer in the tree (``id`` then ``""``); the page by
    its number, ``scan`` ``""`` when the book no longer has it."""
    person = None
    if m.person:
        about = _SENT_ABOUT.match(m.person)
        pid = about["id"] if about else ""
        here = pid in view.people
        person = {"id": pid if here else "",
                  "name": view.names.get(pid, "") if here else (about["name"] if about else m.person)}
    page = None
    if m.page:
        page = {"scan": next((s for s in view.scans if page_label(s) == m.page), ""), "label": m.page}
    return {"id": m.id, "text": m.text, "person": person, "page": page, "at": m.created_at.isoformat(),
            "answeredAt": m.answered_at.isoformat() if m.answered_at else None, "note": m.note}
