"""The owner's questions (D17): made once from the reviewed tree, kept in ``_to-check.json``, and
shown on a family's page, at most :data:`FAMILY_MAX` a family, strongest first, never as a list.

Two kinds of question reach the owner: "Is this the same person?" (the book's own numbers, and
two people with one name close together) and "Family, or only mentioned?". Every sentence here is
in the owner's words: ``words.problems`` finds none of the words the workbench never shows.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence, Set
from dataclasses import asdict, dataclass
from pathlib import Path

from book_to_tree import config, storage
from book_to_tree.export.gedcom import Family, Individual

from book2tree_app.checks.book_numbers import WINDOW_SCANS, Pair
from book2tree_app.checks.only_mentioned import Mention
from book2tree_app.core.shape import Kin, components
from book2tree_app.core.words import pronouns

FILENAME = "_to-check.json"
VERSION = 2
OWNER_KINDS = ("printed_twice", "numbered_under", "over_the_page", "only_mentioned", "same_name_nearby")
SAME_KINDS = ("printed_twice", "numbered_under", "over_the_page", "same_name_nearby")
FAMILY_MAX = 3

QUESTION = {**{k: "Is this the same person?" for k in SAME_KINDS}, "only_mentioned": "Family, or only mentioned?"}
WHY = {
    "printed_twice": ("{a} is in {a_his} parents' list of children on page {pa}. "
                      "{a_b} {b} has {b_his} own entry on page {pb}."),
    "numbered_under": "{b}'s number on page {pb} puts {b_him} under {parent}, whose list of children names {a}.",
    "over_the_page": "{a}'s entry runs over from page {pa} to page {pb}, where {b} is.",
    "same_name_nearby": "Two people named {name}, on pages {pa} and {pb}, close together in the book.",
    "only_mentioned": ("Page {p} mentions {n} {office} in {anchor_first}'s entry. "
                       "We don't think they are part of your family."),
}
WHY_ONE_MENTIONED = "Page {p} mentions {name} in {anchor_first}'s entry. We don't think {he_is} part of your family."
ANSWERS = {
    **{k: (("same", "Yes, same person"), ("not_same", "No, two people")) for k in SAME_KINDS},
    "only_mentioned": (("leave", "Only mentioned, leave them out"), ("keep", "Family, keep them")),
}
ANSWERS_ONE_MENTIONED = (("leave", "Only mentioned, leave {him} out"), ("keep", "Family, keep {him}"))
SKIP = ("skip", "Not sure, skip")
BANNER = {
    **{k: "{a_first} may be listed twice in the book." for k in SAME_KINDS},
    "only_mentioned": "Page {p} may only mention {who}.",
}
EFFECT_JOINS = "If you say yes, {list} {verb} part of {parents}'s family. You can undo it."
EFFECT_ONE = "If you say yes, they become one person, with everything both pages say. You can undo it."

_NUMBER_WORDS = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
_YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")


@dataclass(frozen=True)
class Item:
    key: str
    kind: str
    people: tuple[str, ...]
    pages: tuple[str, ...]
    suggestion: dict
    size: int


def _key(kind: str, people: Iterable[str]) -> str:
    return f"{kind}:{'|'.join(sorted(people))}"


def _first_page(person: Individual) -> str:
    return person.source_images[0] if person.source_images else person.image


def _years(person: Individual, tag: str) -> set[str]:
    return {m.group(1) for e in person.events if e.tag == tag and (m := _YEAR.search(e.date or ""))}


def same_name_nearby(individuals: Mapping[str, Individual], piece: Mapping[str, int], *,
                     taken: Set[frozenset[str]]) -> list[Pair]:
    """Two people with the same given name and surname, in different groups, whose first pages are
    within :data:`WINDOW_SCANS` of the scans the tree's people cite, and whose birth and death
    years do not disagree. The weakest reason to think two are one; never offered in bulk."""
    scans = sorted({s for p in individuals.values() for s in (*p.source_images, p.image) if s})
    index = {s: i for i, s in enumerate(scans)}
    people = sorted(individuals.values(), key=lambda p: (index.get(_first_page(p), -1), p.id))
    pairs: list[Pair] = []
    for i, a in enumerate(people):
        name = (a.given.strip().casefold(), a.surname.strip().casefold())
        if not all(name) or _first_page(a) not in index:
            continue
        for b in people[i + 1:]:
            if _first_page(b) not in index or index[_first_page(b)] - index[_first_page(a)] > WINDOW_SCANS:
                break
            if ((b.given.strip().casefold(), b.surname.strip().casefold()) != name
                    or piece.get(a.id) == piece.get(b.id) or frozenset({a.id, b.id}) in taken):
                continue
            if any((ya := _years(a, tag)) and (yb := _years(b, tag)) and ya != yb for tag in ("BIRT", "DEAT")):
                continue
            pairs.append(Pair("same_name_nearby", a.id, b.id, (_first_page(a), _first_page(b)),
                              f"Two people named {a.name}, close together in the book."))
    return pairs


def build_items(*, pairs: Sequence[Pair], mentions: Sequence[Mention],
                individuals: Mapping[str, Individual], families: Mapping[tuple, Family]) -> list[Item]:
    """One question per pair and per mention. A pair's ``size`` is the people in the groups its two
    sit in, a group counted once; a mention's is its number of people."""
    group_of: dict[str, frozenset[str]] = {}
    for group in components(individuals, families):
        for pid in group:
            group_of[pid] = group
    out = []
    for p in pairs:
        groups = {group_of.get(pid, frozenset({pid})) for pid in (p.a, p.b)}
        suggestion: dict = {"join": [p.a, p.b]}
        if p.kind == "numbered_under":
            suggestion["under"] = p.under
        out.append(Item(_key(p.kind, (p.a, p.b)), p.kind, (p.a, p.b), tuple(p.pages), suggestion,
                        sum(len(g) for g in groups)))
    for m in mentions:
        out.append(Item(_key("only_mentioned", m.people), "only_mentioned", tuple(m.people), (m.page,),
                        {"leave": list(m.people), "anchor": m.anchor, "office": m.office}, len(m.people)))
    return out


def ordered(items: Iterable[Item]) -> list[Item]:
    """By kind (strongest first), then the bigger effect, then the key."""
    return sorted(items, key=lambda i: (OWNER_KINDS.index(i.kind), -i.size, i.key))


def counts(items: Iterable[Item]) -> dict[str, int]:
    """The number of questions of every kind, zeros included."""
    got = dict.fromkeys(OWNER_KINDS, 0)
    for item in items:
        got[item.kind] += 1
    return got


def named(item: Item) -> tuple[str, ...]:
    """The people a question names: its people, and the person a mention is shown with."""
    anchor = item.suggestion.get("anchor") if item.kind == "only_mentioned" else None
    return (*item.people, anchor) if anchor else item.people


def for_family(items: Sequence[Item], circle: Set[str], *, limit: int = FAMILY_MAX) -> list[Item]:
    """The questions naming anyone in a family, in the items' order, at most ``limit``."""
    return [i for i in items if set(named(i)) & set(circle)][:limit]


def number_word(n: int, *, capital: bool = False) -> str:
    word = _NUMBER_WORDS[n - 1] if 1 <= n <= len(_NUMBER_WORDS) else f"{n:,}"
    return word[:1].upper() + word[1:] if capital else word


def question_text(item: Item) -> str:
    return QUESTION[item.kind]


def _first(given: Mapping[str, str], names: Mapping[str, str], pid: str) -> str:
    words = (given.get(pid) or names.get(pid) or "").split()
    return words[0] if words else ""


def _label(labels: Mapping[str, str], scan: str) -> str:
    return labels.get(scan) or scan


def _mention_who(item: Item, names: Mapping[str, str]) -> str:
    if len(item.people) == 1:
        return names.get(item.people[0], "")
    return f"{number_word(len(item.people))} {item.suggestion.get('office') or 'people'}"


def why_text(item: Item, names, given, sexes, labels) -> str:
    """Why we ask, in one or two plain sentences naming printed pages."""
    if item.kind == "only_mentioned":
        anchor_first = _first(given, names, item.suggestion.get("anchor", ""))
        p = _label(labels, item.pages[0])
        if len(item.people) == 1:
            pid = item.people[0]
            return WHY_ONE_MENTIONED.format(p=p, name=names.get(pid, ""), anchor_first=anchor_first,
                                            he_is=pronouns(sexes.get(pid, ""))["he_is"])
        return WHY["only_mentioned"].format(p=p, n=number_word(len(item.people)),
                                            office=item.suggestion.get("office") or "people",
                                            anchor_first=anchor_first)
    a, b = item.people
    return WHY[item.kind].format(
        a=names.get(a, ""), b=names.get(b, ""), name=names.get(a, ""), a_b=article(names.get(b, "")),
        a_his=pronouns(sexes.get(a, ""))["his"], b_his=pronouns(sexes.get(b, ""))["his"],
        b_him=pronouns(sexes.get(b, ""))["him"], parent=names.get(item.suggestion.get("under", ""), ""),
        pa=_label(labels, item.pages[0]), pb=_label(labels, item.pages[1]))


def article(name: str) -> str:
    """ "An" before a name that starts with a vowel ("An Oscar Fenwick"), else "A"."""
    return "An" if name[:1].upper() in "AEIOU" and name[:1] else "A"


def answers_of(item: Item, sexes) -> list[tuple[str, str]]:
    """The two answers, yes first; "Not sure, skip" is :data:`SKIP`, beside them."""
    if item.kind == "only_mentioned" and len(item.people) == 1:
        him = pronouns(sexes.get(item.people[0], ""))["him"]
        return [(k, label.format(him=him)) for k, label in ANSWERS_ONE_MENTIONED]
    return list(ANSWERS[item.kind])


def _join(parts: Sequence[str]) -> str:
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _spouse_word(sex: str) -> str:
    return {"F": "wife", "M": "husband"}.get((sex or "").strip().upper(), "husband or wife")


def _child_word(sex: str) -> str:
    return {"F": "daughter", "M": "son"}.get((sex or "").strip().upper(), "child")


def effect_text(item: Item, names, given, sexes, kin: Mapping[str, Kin]) -> str:
    """What a yes does, in one sentence; ``""`` for a mention."""
    if item.kind not in SAME_KINDS:
        return ""
    none = Kin((), (), (), ())
    with_parents = [pid for pid in item.people if kin.get(pid, none).parents]
    if len(with_parents) != 1:
        return EFFECT_ONE
    p = with_parents[0]
    q = next(pid for pid in item.people if pid != p)
    q_kin = kin.get(q, none)
    parts = [_first(given, names, q)]
    his = pronouns(sexes.get(q, ""))["his"]
    if q_kin.spouses:
        spouse = q_kin.spouses[0]
        parts.append(f"{his} {_spouse_word(sexes.get(spouse, ''))} {_first(given, names, spouse)}")
    owner = "their" if q_kin.spouses else his
    children = q_kin.children
    if len(children) == 1:
        parts.append(f"{owner} {_child_word(sexes.get(children[0], ''))} {_first(given, names, children[0])}")
    elif children:
        shown = [_first(given, names, c) for c in children[:3]]
        rest = len(children) - len(shown)
        listed = ", ".join(shown) + f" and {rest} more" if rest else _join(shown)
        parts.append(f"{owner} children {listed}")
    parents = " and ".join(given.get(pid) or names.get(pid, "") for pid in kin[p].parents)
    return EFFECT_JOINS.format(list=_join(parts), verb="becomes" if len(parts) == 1 else "become",
                               parents=parents)


def banner_reason(item: Item, names, given, labels) -> str:
    """The one line on the page the question is shown with."""
    if item.kind == "only_mentioned":
        return BANNER["only_mentioned"].format(p=_label(labels, item.pages[0]), who=_mention_who(item, names))
    return BANNER[item.kind].format(a_first=_first(given, names, item.people[0]))


def _path(book: str) -> Path:
    return config.EXTRACTED_DIR / book / FILENAME


def write(book: str, items: Sequence[Item]) -> Path:
    path = _path(book)
    storage.write_text(path, json.dumps({"version": VERSION, "items": [asdict(i) for i in items]},
                                        ensure_ascii=False, indent=1))
    return path


def read(book: str) -> list[Item] | None:
    """The book's questions, or None when there is no file or it is from another version."""
    path = _path(book)
    if not storage.exists(path):
        return None
    data = json.loads(storage.read_text(path))
    if data.get("version") != VERSION:
        return None
    return [Item(key=i["key"], kind=i["kind"], people=tuple(i["people"]), pages=tuple(i["pages"]),
                 suggestion=i["suggestion"], size=i["size"]) for i in data["items"]]
