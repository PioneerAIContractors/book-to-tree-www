"""People a page only mentions: the presidents of an entry's times, a minister who married a
couple, a neighbour. Each is a question for the owner ("Family, or only mentioned?"); nothing
here leaves anyone out.

A **candidate** is a row with no parent, spouse or child link and no birth or death date, which
either the role filter KEPT (it read a role word but found a reason to keep the row) or carries
an office: in its own name ("President Smith"), or within :data:`WORDS_BEFORE` words before its
surname on the page ("In the days of Governors Abbott, Barlow and Crane").

A candidate is shown on a family, so it needs an **anchor**: the nearest row above it on the same
page that has a link, or, when that row is printed in someone else's numbered entry, the person of
that entry. An entry names a husband or wife and their parents before its notes, so the row just
above a mention is often the wife's mother, and the entry may have begun on the page before.
Candidates sharing a page and an anchor are one :class:`Mention`.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Mapping, Sequence, Set
from dataclasses import dataclass

from book_to_tree.extract_catch_all.role_person_filter import ACTION_KEPT

from book2tree_app.checks.book_numbers import book_order, entry_gen

OFFICE_PLURALS = {"president": "presidents", "presidents": "presidents", "governor": "governors",
                  "governors": "governors", "senator": "senators", "senators": "senators",
                  "congressman": "congressmen", "congressmen": "congressmen", "judge": "judges", "judges": "judges",
                  "general": "generals", "generals": "generals"}
WORDS_BEFORE = 6

_SPOUSE_COLUMNS = ("spouse_1_id", "spouse_2_id", "spouse_3_id", "spouse_4_id")
_WORD = re.compile(r"[^\W\d_]+(?:['\u2019][^\W\d_]+)*")


@dataclass(frozen=True)
class Mention:
    page: str
    people: tuple[str, ...]
    anchor: str
    office: str


def kept_by_role_filter(audit_rows: Iterable[Mapping[str, str]], remap: Mapping[str, str]) -> set[str]:
    """The people whose rows the role filter read a role word on and KEPT, by person id."""
    return {remap.get(r["id"], r["id"]) for r in audit_rows if r.get("action") == ACTION_KEPT}


def _words(text: str) -> list[str]:
    decomposed = unicodedata.normalize("NFKD", text)
    folded = "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()
    return _WORD.findall(folded)


def office_before(text: str, word: str) -> str:
    """The plural office named within :data:`WORDS_BEFORE` words before ``word``, nearest first,
    at its first occurrence that has one; ``""`` when none does."""
    target = _words(word)
    if len(target) != 1:
        return ""
    words = _words(text)
    for i, w in enumerate(words):
        if w != target[0]:
            continue
        for before in reversed(words[max(0, i - WORDS_BEFORE):i]):
            if before in OFFICE_PLURALS:
                return OFFICE_PLURALS[before]
    return ""


def _ids(row: Mapping[str, str], columns: Sequence[str]) -> list[str]:
    return [v for c in columns if (v := (row.get(c) or "").strip())]


def mentions(rows: Sequence[Mapping[str, str]], texts: Mapping[str, str], *, kept: Set[str]) -> list[Mention]:
    """Every group of people one page only mentions, in book order."""
    ordered = book_order(rows)
    named = {i for r in ordered for i in _ids(r, ("father_id", "mother_id", *_SPOUSE_COLUMNS))}
    parents = {i for r in ordered for i in _ids(r, ("father_id", "mother_id"))}

    def linked(r: Mapping[str, str]) -> bool:
        return bool(_ids(r, ("father_id", "mother_id", *_SPOUSE_COLUMNS))) or r["id"] in parents

    by_id = {r["id"]: r for r in ordered}
    children: dict[str, list[Mapping[str, str]]] = {}
    for r in ordered:
        for pid in _ids(r, ("father_id", "mother_id")):
            children.setdefault(pid, []).append(r)

    def entry_of(a: Mapping[str, str]) -> Mapping[str, str]:
        """The person whose numbered entry prints ``a``: ``a`` itself, the husband or wife ``a`` married, or
        the one their child married; ``a`` when no entry is found."""
        if entry_gen(a) is not None:
            return a
        for who in (a, *children.get(a["id"], ())):
            for s in _ids(who, _SPOUSE_COLUMNS):
                z = by_id.get(s)
                if z is not None and entry_gen(z) is not None:
                    return z
        return a

    groups: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for i, r in enumerate(ordered):
        if linked(r) or r["id"] in named or (r.get("birth_date") or "").strip() \
                or (r.get("death_date") or "").strip():
            continue
        name_words = _words(r.get("name", ""))
        office = next((OFFICE_PLURALS[w] for w in name_words if w in OFFICE_PLURALS), "")
        page = r.get("image", "")
        if not office and name_words:
            office = office_before(texts.get(page, ""), name_words[-1])
        if not office and r["id"] not in kept:
            continue
        anchor = next((a for a in reversed(ordered[:i]) if a.get("image", "") == page and linked(a)), None)
        if anchor is None:
            continue
        groups.setdefault((page, entry_of(anchor)["id"]), []).append((r["id"], office))
    out = []
    for (page, anchor), people in groups.items():
        offices = {o for _, o in people}
        shared = offices.pop() if len(offices) == 1 else ""
        out.append(Mention(page, tuple(p for p, _ in people), anchor, shared))
    return out
