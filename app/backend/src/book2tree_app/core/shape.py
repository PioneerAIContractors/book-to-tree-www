"""The families of a reviewed tree, read from gedcom's own records: who is joined to whom, and
each person's parents, husbands or wives, children, brothers and sisters."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from book_to_tree.export.gedcom import Family, Individual


@dataclass(frozen=True)
class Kin:
    parents: tuple[str, ...]
    spouses: tuple[str, ...]
    children: tuple[str, ...]
    siblings: tuple[str, ...]


def _members(family: Family) -> list[str]:
    return [i for i in (family.husband_id, family.wife_id, *family.children) if i]


def components(individuals: Mapping[str, Individual], families: Mapping[tuple, Family]) -> list[frozenset[str]]:
    """The connected groups of people, through each family's husband, wife and children; everyone
    is in exactly one, people alone included. Biggest first, then by smallest id."""
    parent = {pid: pid for pid in individuals}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for family in families.values():
        members = _members(family)
        for other in members[1:]:
            a, b = find(members[0]), find(other)
            if a != b:
                parent[max(a, b)] = min(a, b)
    groups: dict[str, set[str]] = {}
    for pid in individuals:
        groups.setdefault(find(pid), set()).add(pid)
    return sorted((frozenset(g) for g in groups.values()), key=lambda g: (-len(g), min(g)))


def piece_of(individuals: Mapping[str, Individual], families: Mapping[tuple, Family]) -> dict[str, int]:
    """Each person's group, as its index in :func:`components` (0 is the biggest)."""
    return {pid: n for n, group in enumerate(components(individuals, families)) for pid in group}


def kin(individuals: Mapping[str, Individual], families: Mapping[tuple, Family]) -> dict[str, Kin]:
    """Everyone's parents (the father first), spouses and children in the families' order, and
    siblings: the other children of each family they are a child in."""
    found = {pid: ([], [], [], []) for pid in individuals}

    def add(pid: str, slot: int, other: str) -> None:
        lists = found.setdefault(pid, ([], [], [], []))
        if other not in lists[slot]:
            lists[slot].append(other)

    for family in families.values():
        couple = [i for i in (family.husband_id, family.wife_id) if i]
        for pid in couple:
            for other in couple:
                if other != pid:
                    add(pid, 1, other)
            for child in family.children:
                add(pid, 2, child)
        for child in family.children:
            for pid in couple:
                add(child, 0, pid)
            for sibling in family.children:
                if sibling != child:
                    add(child, 3, sibling)
    return {pid: Kin(*(tuple(x) for x in lists)) for pid, lists in found.items()}


def circle(kin: Mapping[str, Kin], pid: str) -> frozenset[str]:
    """The person and their parents, spouses, children and siblings."""
    k = kin.get(pid)
    if k is None:
        return frozenset({pid})
    return frozenset({pid, *k.parents, *k.spouses, *k.children, *k.siblings})
