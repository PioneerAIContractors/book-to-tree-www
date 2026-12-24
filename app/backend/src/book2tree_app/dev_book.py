"""DEV ONLY: a made-up family history to run the workbench on a laptop (app/README.md, "Running it locally").

    BOOK_TO_TREE_DATA_DIR=app/backend/data-dev app/py -m book2tree_app.dev_book [--force]

Everyone in it is invented, from the made-up names the tests use, so it may live in this public repo: no real
book's words or pictures are in it (D37). It writes the book the way the pipeline leaves one: a picture of each
page, the page's text as read (`readable/`), and one row for each person on each page, as extraction writes
them. Then it runs the pipeline's own merge and tree build, asking no model, and `dev_serve` opens it like any
other local book, under its title.

The book is a family history of five generations, set the way many printed in 1931 were: an entry for each
family, numbered by its generation, with its children listed under it and the entries for those children
following it. It keeps some of a printed book's habits the workbench has to meet: a branch whose lists give only
first names, so the merge cannot join a child to their own entry and the owner is asked; a son listed by the
name he went by; an entry carried over a page whose continuation names him again; generals and a judge named
only in passing; cousins named for one grandfather; children who died young; and an infant the book does not
name.
"""

from __future__ import annotations

import argparse
import csv
import io
import random
import shutil
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

from book_to_tree import config, storage

DIR = "fenwick-family"
TITLE = "The Fenwick Family of Ohio"
#: The file beside a local book's CSVs that `dev_serve` reads its title from.
TITLE_FILE = "dev-title.txt"
SEED = 1801
LAST_GEN = 5
COMPILED = 1931
LINES_PER_PAGE = 37
WIDTH = 76
BLOCK_PREFIX = "  \u2502 "
NOT_A_LAPTOP = "dev_book writes a local book: local storage only."

HEADER = ["id", "child_number", "name", "gen_number", "relationship", "first_child_id", "birth_place",
          "birth_date", "marriage_1_place", "marriage_1_date", "spouse_1_id", "marriage_2_place", "marriage_2_date",
          "spouse_2_id", "death_place", "death_date", "death_age", "num_children", "father_id", "mother_id", "sex",
          "image"]

MALE = ["Henry", "Oscar", "Silas", "Ezra", "Josiah", "Caleb", "Jasper", "Levi", "Asa", "Reuben", "Elias", "Nathan",
        "Samuel", "Daniel", "Joel", "Abner", "Hiram", "Orrin", "Chester", "Warren", "Clement", "Rufus", "Homer",
        "Wesley", "Edgar", "Arthur", "Frank", "Roy", "Lyman", "Seth"]
FEMALE = ["Ruth", "Ada", "Ida", "Lena", "Mercy", "Nora", "Hannah", "Abigail", "Lydia", "Clarissa", "Phebe", "Sarah",
          "Eliza", "Harriet", "Louisa", "Nell", "Cora", "Mabel", "Ella", "Rhoda", "Electa", "Lucinda", "Amanda",
          "Emma", "Grace", "Edna", "Bertha", "Alice", "Minnie", "Della"]
#: What a son went by, for the one the parents' list prints by it.
NICKNAMES = {"Henry": "Hal", "Samuel": "Sam", "Daniel": "Dan", "Nathan": "Nate", "Chester": "Chet", "Clement": "Clem",
             "Hiram": "Hi", "Arthur": "Art", "Edgar": "Ned", "Abner": "Ab", "Reuben": "Rube", "Elias": "Lias"}
MIDDLE_M = ["Amos", "Reed", "Otis", "Lyle", "Asa", "Dunn", "Pell", "Wesley"]
MIDDLE_F = ["Belle", "Ann", "Jane", "May", "Louise", "Grace", "Ruth", "Eliza"]
SURNAMES = ["Pell", "Marsh", "Dunn", "Reed", "Crane", "Abbott", "Barlow", "Hollis", "Kemp", "Quist", "Moss",
            "Whitcomb", "Lyle", "Tanner", "Ostrander", "Garrow", "Hale", "Pratt", "Wheelock", "Sumner", "Corwin",
            "Dowd", "Eckley", "Farrand", "Gilchrist", "Haskins", "Ingle", "Judd", "Kellum", "Lusk"]
MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
#: Where the family lived, by the year, as it moved west: (until the year, places).
PLACES = [
    (1798, ["Lancaster, Lancaster Co., Pennsylvania", "Strasburg, Lancaster Co., Pennsylvania",
            "York, York Co., Pennsylvania"]),
    (1822, ["Dayton, Montgomery Co., Ohio", "Xenia, Greene Co., Ohio", "Lebanon, Warren Co., Ohio"]),
    (1846, ["Dayton, Montgomery Co., Ohio", "Richmond, Wayne Co., Indiana", "Centerville, Wayne Co., Indiana"]),
    (1866, ["Galesburg, Knox Co., Illinois", "Keokuk, Lee Co., Iowa", "Fairfield, Jefferson Co., Iowa"]),
    (9999, ["Lawrence, Douglas Co., Kansas", "Topeka, Shawnee Co., Kansas", "Fairfield, Jefferson Co., Iowa"]),
]
ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]


@dataclass(eq=False)
class Person:
    given: str
    surname: str
    sex: str
    gen: int = 0
    born_year: int = 0
    born: str = ""
    birth_place: str = ""
    died: str = ""
    death_place: str = ""
    father: Person | None = None
    mother: Person | None = None
    spouse: Person | None = None
    married: str = ""
    marriage_place: str = ""
    children: list[Person] = field(default_factory=list)
    number: int = 0
    note: str = ""
    #: How the parents' list prints this child when it is not the name of their own entry.
    listed_as: str = ""
    #: The parents' list gives only the first name (or ``listed_as``), and no dates.
    listed_short: bool = False
    #: A sentence of the entry's note that names the person again, by first name.
    again: str = ""
    #: Printed as "an infant son": no name.
    unnamed: bool = False
    #: In passing only: a general, a judge.
    mentioned: list[str] = field(default_factory=list)

    @property
    def name(self) -> str:
        return f"{self.given} {self.surname}".strip()

    @property
    def first(self) -> str:
        return (self.given.split() or [""])[0]


# ── the family ──────────────────────────────────────────────────────────────────────────────
class Family:
    """The made-up family: Amos Fenwick of Lancaster County and his descendants, with their husbands and wives
    and their parents. The same seed makes the same book."""

    def __init__(self, seed: int = SEED):
        self.rng = random.Random(seed)
        self.generals_named = False
        self.surnames = list(SURNAMES)
        self.rng.shuffle(self.surnames)
        self.root = Person("Amos", "Fenwick", "M", gen=1)
        self._born(self.root, 1742)
        self.root.died, self.root.death_place = self._date(1811), PLACES[1][1][1]
        self.root.note = ("He came to Lancaster County as a young man and kept a mill on Pequea Creek. In 1798 he took "
                          "his family over the mountains to the Miami valley in Ohio.")
        self._marry(self.root, 1765)
        self._children(self.root, 1766)
        self._quirks()

    # dates and places
    def _date(self, year: int) -> str:
        r = self.rng.random()
        if r < 0.62:
            return f"{self.rng.randint(1, 28)} {self.rng.choice(MONTHS)} {year}"
        if r < 0.75:
            return f"{self.rng.choice(MONTHS)} {year}"
        if r < 0.87:
            return f"abt. {year}"
        return str(year)

    def _place(self, year: int) -> str:
        return self.rng.choice(next(places for until, places in PLACES if year < until))

    def _born(self, p: Person, year: int) -> None:
        p.born_year, p.born, p.birth_place = year, self._date(year), self._place(year)

    def _dies(self, p: Person, young: bool = False) -> None:
        year = p.born_year + (self.rng.randint(0, 6) if young else self.rng.randint(44, 89))
        if year < COMPILED:
            p.died = self._date(year) if not young else str(year)
            p.death_place = "" if young else self._place(year)

    def _given(self, sex: str, avoid: set[str]) -> str:
        pool = MALE if sex == "M" else FEMALE
        for _ in range(100):
            name = self.rng.choice(pool)
            if name not in avoid:
                return name
        return self.rng.choice(pool)

    # a husband or wife, with their parents
    def _marry(self, p: Person, year: int) -> None:
        sex = "F" if p.sex == "M" else "M"
        surname = self.surnames.pop() if self.surnames else self.rng.choice(SURNAMES)
        s = Person(self._given(sex, {p.given}), surname, sex, gen=p.gen)
        self._born(s, p.born_year + (self.rng.randint(-1, 5) if sex == "F" else self.rng.randint(-6, 1)))
        self._dies(s)
        dad = Person(self._given("M", set()), surname, "M", gen=p.gen)
        maiden = self.rng.choice([x for x in SURNAMES if x != surname])
        mum = Person(self._given("F", set()), f"({maiden}) {surname}", "F", gen=p.gen)
        dad.spouse, mum.spouse = mum, dad
        s.father, s.mother = dad, mum
        p.spouse, s.spouse = s, p
        p.married, p.marriage_place = self._date(year), self._place(year)
        if sex == "F" and self.rng.random() < 0.3:
            s.note = f"She taught school at {s.birth_place.split(',')[0]} before her marriage."

    # the children of a couple
    def _children(self, p: Person, first_year: int) -> None:
        dad, mum = (p, p.spouse) if p.sex == "M" else (p.spouse, p)
        surname = dad.surname
        n = self.rng.randint(4, 7) if p.gen < 3 else self.rng.randint(3, 6)
        year, names = first_year, set()
        for i in range(n):
            sex = self.rng.choice("MF")
            c = Person("", surname, sex, gen=p.gen + 1, father=dad, mother=mum)
            # The first son is often named for his father's father: cousins of one name.
            if sex == "M" and i < 2 and dad.father is not None and dad.father.first not in names \
                    and self.rng.random() < 0.6:
                c.given = dad.father.first
            else:
                c.given = self._given(sex, names)
            if self.rng.random() < 0.35:
                c.given += " " + self.rng.choice([m for m in (MIDDLE_M if sex == "M" else MIDDLE_F) if m != c.given])
            names.add(c.first)
            self._born(c, year)
            young = self.rng.random() < 0.12
            self._dies(c, young=young)
            p.children.append(c)
            year += self.rng.randint(1, 3)
            if young or c.gen >= LAST_GEN or c.born_year > 1872:
                continue
            carry = 0.8 if c.sex == "M" else 0.45
            if c.gen >= 4:
                carry *= 0.55
            if self.rng.random() < carry:
                wed = c.born_year + self.rng.randint(20, 27)
                self._marry(c, wed)
                self._children(c, wed + 1)
            self._note(c)

    def _note(self, p: Person) -> None:
        town = (p.birth_place or "Dayton").split(",")[0]
        if p.sex == "M" and 1780 <= p.born_year <= 1795:
            p.note = "He served in the War of 1812."
            if not self.generals_named and p.children:
                # Two generals, named once, in passing: the owner's question asks whether they are family.
                self.generals_named = True
                p.mentioned = ["Hiram Tuttle", "Rufus Mapes"]
                p.note = f"He served in the War of 1812 under Generals {p.mentioned[0]} and {p.mentioned[1]}."
        elif p.sex == "M" and 1822 <= p.born_year <= 1845:
            p.note = (f"He enlisted in Co. {self.rng.choice('ABCDEFGH')}, {self.rng.randint(12, 98)}th "
                      f"{self.rng.choice(['Ohio', 'Indiana', 'Illinois', 'Iowa'])} Volunteer Infantry, in "
                      f"{self.rng.randint(1861, 1863)}, and served until the close of the war.")
        elif p.sex == "M" and p.children and p.born_year < 1850:
            year = p.children[-1].born_year + self.rng.randint(1, 4)
            place = self._place(year)
            p.again = f"In {year} {p.first} removed with his family to {place}, where he farmed."
            p.note = (f"He was a {self.rng.choice(['carpenter', 'cooper', 'blacksmith', 'teacher'])} at {town} "
                      f"before his marriage, and a member of the Baptist church there. {p.again}")
        elif p.sex == "M":
            p.note = self.rng.choice([f"He was a miller and a deacon of the Presbyterian church at {town}.",
                                      f"He farmed near {town} for many years.",
                                      f"He kept a dry goods store at {town}."])
        elif self.rng.random() < 0.4:
            p.note = f"She was a member of the Methodist church at {town}."

    def _quirks(self) -> None:
        """A printed book's habits, set on the people they fit."""
        everyone = list(self.people())
        # One branch, the largest but the first, sent its records late, and its lists give only first names.
        def entries_under(p: Person) -> int:
            return sum(1 + entries_under(c) for c in p.children if c.children)

        branch = max([c for c in self.root.children if c.children][1:], key=entries_under)
        late, stack = [], list(branch.children)
        while stack:
            c = stack.pop(0)
            if c.children:
                c.listed_short = True
                late.append(c)
            stack.extend(c.children)
        # In it, a son the list prints by the name he went by, whose own entry gives it in quotes after his given
        # name: the owner's question asks whether the two are one man.
        son = next((c for c in late if c.sex == "M" and c.first in NICKNAMES), None)
        if son is not None:
            nick = NICKNAMES[son.first]
            son.listed_as = nick
            son.given = " ".join([son.first, f"\u201c{nick}\u201d", *son.given.split()[1:]])
        # An infant the book does not name.
        parent = next(p for p in everyone if p.children and p.gen == 2)
        baby = Person("", parent.children[0].surname, "M", gen=parent.gen + 1, father=parent.children[0].father,
                      mother=parent.children[0].mother, unnamed=True)
        baby.born_year = parent.children[-1].born_year + 2
        baby.born = baby.died = str(baby.born_year)
        parent.children.append(baby)
        # They were married by a judge, whom the book names only in passing.
        couple = next((p for p in everyone if p.children and p.gen == 3 and not p.mentioned), None)
        if couple is not None:
            couple.mentioned = ["Abner Corwin"]
            couple.note = (couple.note + " " if couple.note else "") + "They were married by Judge Abner Corwin."

    def people(self):
        stack = [self.root]
        while stack:
            p = stack.pop(0)
            yield p
            stack.extend(p.children)

    def entries(self) -> list[Person]:
        """The people with an entry of their own, in the book's order: each entry followed by the entries of its
        children, in the order of its list. ``number`` is the entry's place in that order; the book prints the
        generation."""
        out: list[Person] = []

        def visit(p: Person) -> None:
            out.append(p)
            p.number = len(out)
            for c in p.children:
                if c.children:
                    visit(c)

        visit(self.root)
        return out


# ── the pages ───────────────────────────────────────────────────────────────────────────────
@dataclass
class Line:
    text: str
    #: The people whose names this line prints, with how the row reads them: (person, role).
    names: list[tuple[Person, str]] = field(default_factory=list)
    indent: int = 0
    centred: bool = False


def _caps(p: Person) -> str:
    return p.name.upper()


def _lineage(p: Person) -> str:
    up, line = p.father if p.father and p.father.number else p.mother, []
    while up is not None and up.number:
        line.append(f"{up.first} {up.gen}")
        up = up.father if up.father and up.father.number else up.mother
    return f" ({', '.join(line)})" if line else ""


def _lived(p: Person, pronoun: str) -> str:
    s = f"was born {p.born}" + (f" at {p.birth_place}" if p.birth_place else "")
    if p.died:
        s += f", and died {p.died}" + (f" at {p.death_place}" if p.death_place else "")
    return f"{pronoun} {s}." if pronoun else s


def _wrap(text: str, names: list[tuple[Person, str]], *, indent: int = 0, hang: int = 0) -> list[Line]:
    """``text`` in lines of the page's width; each name goes on the line where it starts."""
    lines = textwrap.wrap(text, WIDTH - indent, subsequent_indent=" " * hang, break_on_hyphens=False)
    out = [Line(t, indent=indent) for t in lines]
    for p, role in names:
        printed = {"head": _caps(p), "again": p.again}.get(role, p.name)
        at = text.find(printed) if printed in text else text.find(p.first)
        seen = 0
        for line in out:
            seen += len(line.text.strip()) + 1
            if at < seen:
                line.names.append((p, role))
                break
        else:
            out[-1].names.append((p, role))
    return out


def entry_lines(p: Person) -> list[Line]:
    s = p.spouse
    pronoun = "He" if p.sex == "M" else "She"
    head = f"{p.gen}. {_caps(p)}{_lineage(p)} {_lived(p, '')}."
    names: list[tuple[Person, str]] = [(p, "head")]
    if s is not None:
        dad, mum = s.father, s.mother
        child_of = "daughter" if s.sex == "F" else "son"
        head += (f" {pronoun} married, {p.married}" + (f" at {p.marriage_place}" if p.marriage_place else "")
                 + f", {s.name}, born {s.born}" + (f" at {s.birth_place}" if s.birth_place else "")
                 + f", {child_of} of {dad.first} and {mum.given} {mum.surname}.")
        names += [(s, "spouse"), (dad, "in-law"), (mum, "in-law")]
        if s.died:
            head += f" {'She' if s.sex == 'F' else 'He'} died {s.died}" + (
                f" at {s.death_place}." if s.death_place else ".")
        if s.note:
            head += " " + s.note
    if p.note:
        head += " " + p.note
        names += [(Person(m, "", "M"), "mentioned") for m in p.mentioned]
        if p.again and p.again in p.note:
            names.append((p, "again"))
    lines = _wrap(head, names)
    lines.append(Line(""))
    if s is not None and p.children:
        dad, mum = (p, s) if p.sex == "M" else (s, p)
        lines.append(Line(f"Children of {dad.given} and {mum.given} ({mum.surname}) {dad.surname}:", indent=4))
        for i, c in enumerate(p.children):
            if c.unnamed:
                text = f"{ROMAN[i]}. An infant son, b. and d. {c.born}."
            elif c.listed_short:
                text = f"{ROMAN[i]}. {c.listed_as or c.first}."
            else:
                text = f"{ROMAN[i]}. {c.listed_as or c.name}, b. {c.born}" + (f"; d. {c.died}" if c.died else "") + "."
            lines += _wrap(f"{'':>5} {text}", [(c, "child")], indent=4, hang=10)
        lines.append(Line(""))
    return lines


def book_lines(family: Family) -> list[list[Line]]:
    """The pages, each a list of lines: the title page, the foreword, then the generations."""
    title = [Line(""), Line(""), Line(""), Line("THE FENWICK FAMILY", centred=True), Line(""),
             Line("OF OHIO", centred=True), Line(""), Line(""),
             Line("Descendants of Amos Fenwick of Lancaster County,", centred=True),
             Line("Pennsylvania, 1742-1811", centred=True), Line(""), Line(""), Line(""),
             Line("Compiled by", centred=True), Line("Nora Belle Quist", centred=True), Line(""), Line(""),
             Line("Dayton, Ohio", centred=True), Line(str(COMPILED), centred=True)]
    foreword = [Line("FOREWORD", centred=True), Line("")]
    foreword += _wrap("This record was begun by my mother, who kept the family Bible and wrote to every branch "
                      "of the family she could find. Many of the dates were copied from that Bible and from "
                      "the stones in the old burying ground at Xenia; others were sent by cousins in Indiana, "
                      "Iowa and Kansas, and I have printed them as they were sent.", [])
    foreword.append(Line(""))
    foreword += _wrap("Each person who has children of his or her own is given an entry, numbered by generation "
                      "from Amos Fenwick, who is the first, and the entries for a family's children follow its "
                      "own, so that a line may be followed down from Amos Fenwick to the present day. The "
                      "records of one branch came late, and its children are listed by their first names only.",
                      [])
    foreword.append(Line(""))
    foreword += _wrap("I shall be grateful for any correction.", [])
    foreword += [Line(""), Line("N. B. Q.", indent=50), Line(f"Dayton, Ohio, March, {COMPILED}", indent=40)]

    body: list[Line] = []
    for p in family.entries():
        body += entry_lines(p)
    pages = [title, foreword]
    while body:
        cut = LINES_PER_PAGE
        while cut < len(body) and body[cut - 1].centred:   # no heading at the foot of a page
            cut -= 1
        page, body = body[:cut], body[cut:]
        while body and not body[0].text:
            body = body[1:]
        pages.append(page)
    return pages


# ── what extraction would have read ─────────────────────────────────────────────────────────
def rows_of(pages: list[list[Line]]) -> list[dict]:
    """One row per person on each page, ids by page and order (``I012_3``), linked the way extraction links
    them: a child to the parents in whose entry they are listed, a husband or wife to the person of the entry
    and to their own parents. An entry is not linked to its parents. A sentence at the top of a page that
    names the person of an entry begun on the page before is read as a new person, as extraction reads it."""
    rows: list[dict] = []
    row_of: dict[tuple[int, str], str] = {}     # (person, role) -> row id
    for n, page in enumerate(pages, start=1):
        if n <= 2:
            continue
        k, entry_begun = 0, False
        for line in page:
            for p, role in line.names:
                entry_begun = entry_begun or role == "head"
                if role == "again" and entry_begun:
                    continue        # read with its entry, on the page the entry begins
                k += 1
                rid = f"I{n:03d}_{k}"
                row_of[(id(p), role)] = rid
                r = dict.fromkeys(HEADER, "")
                r.update(id=rid, image=f"{n:04d}.jpg", sex=p.sex if role != "mentioned" else "")
                if role in ("mentioned", "again"):
                    r["name"] = p.given if role == "mentioned" else p.first
                    rows.append(r)
                    continue
                r["name"] = p.name
                if role == "child":
                    r["name"] = (p.listed_as or p.first) if p.listed_short else (p.listed_as or p.name)
                if p.unnamed:
                    r["name"] = p.surname
                if role in ("head", "spouse") or (role == "child" and not p.listed_short):
                    r.update(birth_date=p.born, birth_place=p.birth_place if role != "child" else "",
                             death_date=p.died, death_place=p.death_place if role != "child" else "")
                if role == "head":
                    r["gen_number"] = str(p.gen)
                    if p.spouse is not None:
                        r.update(marriage_1_date=p.married, marriage_1_place=p.marriage_place)
                    r["num_children"] = str(len(p.children)) if p.children else ""
                if role == "child":
                    r["child_number"] = ROMAN[p.father.children.index(p) if p in p.father.children
                                              else p.mother.children.index(p)]
                rows.append(r)
    # The links, now every row has its id.
    by_id = {r["id"]: r for r in rows}
    for n, page in enumerate(pages, start=1):
        for line in page:
            for p, role in line.names:
                rid = row_of.get((id(p), role))
                if rid is None or role in ("mentioned", "again"):
                    continue
                r = by_id[rid]
                if role == "head" and p.spouse is not None and (id(p.spouse), "spouse") in row_of:
                    r["spouse_1_id"] = row_of[(id(p.spouse), "spouse")]
                if role == "spouse":
                    r["spouse_1_id"] = row_of.get((id(p.spouse), "head"), "")
                    r["father_id"] = row_of.get((id(p.father), "in-law"), "")
                    r["mother_id"] = row_of.get((id(p.mother), "in-law"), "")
                if role == "in-law" and p.spouse is not None:
                    r["spouse_1_id"] = row_of.get((id(p.spouse), "in-law"), "")
                # An entry carries no parents: extraction reads it alone, and only the book's numbering ties it
                # to the list of children that names it, which the merge and the owner's questions then read.
                if role == "child" and p.father is not None:
                    parent_role = "head" if p.father.number else "spouse"
                    mother_role = "head" if p.mother.number and not p.father.number else "spouse"
                    r["father_id"] = row_of.get((id(p.father), parent_role), "")
                    r["mother_id"] = row_of.get((id(p.mother), mother_role), "")
    return rows


# ── writing the book ────────────────────────────────────────────────────────────────────────
def readable_text(n: int, page: list[Line]) -> str:
    """The page as the pipeline's `readable/` text: its header, then its lines, blank lines kept."""
    out = [f"\u2550\u2550\u2550 {n:04d}.jpg \u2550\u2550\u2550", ""]
    if n > 2:
        out += [BLOCK_PREFIX + (f"THE FENWICK FAMILY{'':>40}{n}" if n % 2 else f"{n}{'':>40}THE FENWICK FAMILY"),
                ""]
    for line in page:
        out.append(BLOCK_PREFIX + line.text.strip() if line.text.strip() else "")
    return "\n".join(out).rstrip() + "\n"


def picture(n: int, page: list[Line], rng: random.Random):
    """The page as a scan: paper, the running head, the lines in a book face, a little tilt and shade."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    w, h = 1100, 1500
    paper = Image.new("RGB", (w, h), (244, 238, 222))
    noise = Image.effect_noise((w // 4, h // 4), 18).resize((w, h)).convert("L")
    paper = Image.composite(paper, Image.new("RGB", (w, h), (232, 224, 204)), noise.point(lambda v: 170 + v // 3))
    draw = ImageDraw.Draw(paper)
    face = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
    body, small, head = ImageFont.truetype(face, 21), ImageFont.truetype(face, 17), ImageFont.truetype(bold, 26)
    ink = (38, 32, 26)
    left, top, step = 96, 118, 34
    if n > 2:
        draw.text((w // 2, 62), "THE FENWICK FAMILY", font=small, fill=ink, anchor="mm")
        draw.text((w - 96 if n % 2 else 96, 62), str(n), font=small, fill=ink, anchor="rm" if n % 2 else "lm")
    for i, line in enumerate(page):
        y = top + i * step
        text = line.text.strip()
        if not text:
            continue
        if line.centred:
            draw.text((w // 2, y), text, font=head if n == 1 else body, fill=ink, anchor="mm")
        else:
            draw.text((left + line.indent * 11, y), line.text.rstrip(), font=body, fill=ink, anchor="lm")
    shade = Image.linear_gradient("L").rotate(90 if n % 2 else -90).resize((90, h))
    gutter = Image.new("RGB", (90, h), (205, 196, 176))
    paper.paste(gutter, (0 if n % 2 else w - 90, 0), shade.point(lambda v: v // 3))
    paper = paper.rotate(rng.uniform(-0.5, 0.5), resample=Image.Resampling.BICUBIC, fillcolor=(236, 229, 211))
    return paper.filter(ImageFilter.GaussianBlur(0.4))


def _csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def make(dir_name: str = DIR, *, force: bool = False) -> dict[str, int]:
    """Write the book, run the merge and the tree build, and say how much there is."""
    if config.STORAGE_BACKEND != "local":
        raise RuntimeError(NOT_A_LAPTOP)
    ext, images, readable = (Path(config.EXTRACTED_DIR) / dir_name, Path(config.IMAGES_DIR) / dir_name,
                             Path(config.ocr_readable_dir(dir_name)))
    if ext.exists() and not force:
        raise FileExistsError(f"{ext} exists; pass --force to make it again")
    for d in (ext, images, Path(config.OCR_OUTPUT_DIR) / dir_name, Path(config.OUTPUT_DIR) / dir_name):
        shutil.rmtree(d, ignore_errors=True)
    for d in (ext, images, readable):
        d.mkdir(parents=True, exist_ok=True)

    family = Family()
    pages = book_lines(family)
    rng = random.Random(SEED)
    for n, page in enumerate(pages, start=1):
        (readable / f"{n:04d}{config.OCR_READABLE_SUFFIX}").write_text(readable_text(n, page), encoding="utf-8")
        picture(n, page, rng).save(images / f"{n:04d}.jpg", quality=84)
    rows = rows_of(pages)
    (ext / config.EXTRACTED_CSV_NAME).write_text(_csv(rows), encoding="utf-8")
    (ext / TITLE_FILE).write_text(TITLE + "\n", encoding="utf-8")

    from book_to_tree.dedup.pipeline import run_dedup
    from book_to_tree.export import gedcom
    from book_to_tree.review import tree_build

    merged, _stats = run_dedup(ext / config.EXTRACTED_CSV_NAME)
    with gedcom.without_a_model():
        built = tree_build.build(ext)
    tree_build.store(ext, built)
    _header, merged_rows = storage.read_rows(merged)
    return {"pages": len(pages), "rows": len(rows), "merged rows": len(merged_rows),
            "people": len(built.individuals), "families": len(built.families)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dev_book", description=__doc__.splitlines()[0])
    ap.add_argument("--dir", default=DIR, help="the local book's directory name")
    ap.add_argument("--force", action="store_true", help="make it again over the one there")
    args = ap.parse_args(argv)
    counts = make(args.dir, force=args.force)
    print(f"{args.dir}: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
    print("Restart dev_serve to open it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
