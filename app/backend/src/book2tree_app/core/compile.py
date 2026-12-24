"""The history compiled onto the reviewed overlay (app/README.md; D20, D25, D34).

``compile_overlay`` starts from the draft overlay (the reviewed book's, never altered) and applies
every line in force, in seq order, writing only the keys the console writes:

* ``entries[id]["edits"]`` for an edit, a parent and a spouse;
* ``adds`` for a person our team added;
* ``regroups`` for a join, a split and a move, as merge review's bucket screen writes them: every
  entry of a group keys on its earliest-page entry (``dedup.merge._page_pos``), a group of one on
  itself, and those entries leave ``merges`` and ``unmerges`` as ``_evict_legacy`` takes them out.
  ``overlay._clustering`` lets a regroup win over both, so the owner's join holds over our team's
  own regroups;
* ``droppedMarriages`` (through ``overlay.set_dropped_marriage``, an in-memory writer) and
  ``treeExcludes``.

The merge keeps one entry of a group as the person's id (``build_clusters``' canonical), and which
one can change with a join or a split. So a person's edits are written under EVERY entry of the
group they end in: the one kept as the person takes them, and the others are rows no longer.

Undo is a compile without the line; a line that no longer applies (its places moved away by a line
since undone) writes nothing. It imports ``overlay`` for its key names and that one writer, never
for IO.
"""

from __future__ import annotations

import copy
from collections.abc import Mapping, Sequence
from datetime import datetime

from book_to_tree.dedup.merge import _page_pos
from book_to_tree.dedup.source_images import split as split_pages
from book_to_tree.review import overlay

from book2tree_app.core.history import BY, SPOUSE_SLOTS, Change, active, added_ids

LINK_COLUMNS = ("father_id", "mother_id", *(f"spouse_{k}_id" for k in SPOUSE_SLOTS))
_NOT_FILLED = ("id", "image", "source_images", "addId")


def _page_key(rid: str) -> tuple:
    return (*_page_pos(rid), rid)


class _Compile:
    def __init__(self, draft: dict, *, remap: Mapping[str, str], rows: Mapping[str, Mapping[str, str]],
                 header: Sequence[str], now: datetime):
        self.ov = copy.deepcopy(draft)
        self.rows, self.header, self.now = rows, list(header), now
        self.groups: dict[str, list[str]] = {}
        self.entry_group: dict[str, str] = {}
        for rid, pid in remap.items():
            self.groups.setdefault(pid, []).append(rid)
            self.entry_group[rid] = pid
        for pid, members in self.groups.items():
            members.sort(key=_page_key)
            self.entry_group.setdefault(pid, pid)
        self.cells: dict[str, dict[str, str]] = {}
        self.added: dict[str, dict] = {}
        self.alias: dict[str, str] = {}

    # ── who is who ──────────────────────────────────────────────────────────────────────────

    def resolve(self, pid: str) -> str:
        """The group a person id is in now: through a moved-onto addition, then by entry."""
        seen = set()
        while pid in self.alias and pid not in seen:
            seen.add(pid)
            pid = self.alias[pid]
        if pid in self.added:
            return pid
        key = self.entry_group.get(pid)
        if key is None:
            self.groups[pid] = [pid]
            self.entry_group[pid] = key = pid
        return key

    def current(self, pid: str, col: str) -> str:
        """A cell as the compile has it so far: its own edit, else the row's."""
        pid = self.alias.get(pid, pid)
        if pid in self.added:
            return self.added[pid].get(col, "") or ""
        key = self.resolve(pid)
        if col in self.cells.get(key, {}):
            return self.cells[key][col]
        for rid in (pid, key, *self.groups.get(key, ())):
            row = self.rows.get(rid)
            if row is not None:
                return (row.get(col) or "").strip()
        return ""

    def write(self, pid: str, col: str, value: str) -> None:
        pid = self.alias.get(pid, pid)
        if pid in self.added:
            self.added[pid][col] = value
        else:
            self.cells.setdefault(self.resolve(pid), {})[col] = value

    # ── groups, as the bucket screen writes them ────────────────────────────────────────────

    def write_group(self, members: Sequence[str]) -> None:
        if not members:
            return
        anchor = min(members, key=_page_key)
        regroups = self.ov.setdefault("regroups", {})
        for e in members:
            regroups[e] = anchor
        self.evict(set(members))

    def evict(self, controlled: set[str]) -> None:
        """``api.review_state.merges._evict_legacy``: the written entries leave the legacy keys."""
        um = self.ov.get("unmerges") or {}
        for c in list(um):
            kept = [m for m in (um[c] or []) if m not in controlled]
            if kept:
                um[c] = kept
            else:
                del um[c]
        pruned = []
        for grp in self.ov.get("merges") or []:
            members = [m for m in (grp.get("member_ids") or []) if m not in controlled]
            if len(members) >= 2:
                pruned.append({**grp, "member_ids": members})
        self.ov["merges"] = pruned

    def set_group(self, key: str, members: Sequence[str]) -> None:
        self.groups[key] = sorted(members, key=_page_key)
        for e in members:
            self.entry_group[e] = key

    def take(self, key: str, leaving: Sequence[str], seq: int) -> None:
        """What stays with a person when some of their entries leave: one group, written."""
        rest = [e for e in self.groups.get(key, ()) if e not in leaving]
        cells = self.cells.pop(key, None)
        self.groups.pop(key, None)
        if not rest:
            return
        rest_key = key if key not in leaving else f"rest-{seq}"
        self.set_group(rest_key, rest)
        if cells:
            self.cells[rest_key] = cells
        self.write_group(rest)

    # ── the kinds ───────────────────────────────────────────────────────────────────────────

    def apply(self, line: Change) -> None:
        getattr(self, f"_{line.kind}")(line, line.params)

    def _edit_person(self, line, p):
        for col, value in p.get("fields", {}).items():
            self.write(p["person"], col, value)

    def _add_person(self, line, p):
        [i] = added_ids(line.seq, line.kind, p)
        row = dict.fromkeys(self.header, "")
        row.update(p.get("fields", {}))
        row.update(id=i, image=p.get("page", ""))
        if "source_images" in row:
            row["source_images"] = p.get("page", "")
        add = {"addId": i, **row}
        self.ov.setdefault("adds", []).append(add)
        self.added[i] = add
        for col, key in (("father_id", "father"), ("mother_id", "mother")):
            if p.get(key):
                add[col] = p[key]
        if p.get("spouse"):
            self._marry(i, p["spouse"], "", "")
        if p.get("child"):
            sex = (row.get("sex") or "").strip().upper()
            col = {"M": "father_id", "F": "mother_id"}.get(sex)
            if col is None:
                col = "father_id" if not self.current(p["child"], "father_id") else "mother_id"
            self.write(p["child"], col, i)

    def _set_parents(self, line, p):
        for child in p.get("children", ()):
            self.write(child, "father_id", p.get("father", ""))
            self.write(child, "mother_id", p.get("mother", ""))

    def _marry(self, person: str, spouse: str, date: str, place: str) -> None:
        for k in SPOUSE_SLOTS:
            col = f"spouse_{k}_id"
            if col in self.header and not self.current(person, col):
                self.write(person, col, spouse)
                for part, value in (("date", date), ("place", place)):
                    if value and f"marriage_{k}_{part}" in self.header:
                        self.write(person, f"marriage_{k}_{part}", value)
                return

    def _set_spouse(self, line, p):
        self._marry(p["person"], p["spouse"], p.get("date", ""), p.get("place", ""))

    def _same(self, a: str, b: str) -> bool:
        return bool(a) and (a == b or self.resolve(a) == self.resolve(b))

    def _remove_marriage(self, line, p):
        for x, y in ((p["a"], p["b"]), (p["b"], p["a"])):
            for k in SPOUSE_SLOTS:
                col = f"spouse_{k}_id"
                if not self._same(self.current(x, col), y):
                    continue
                if self.alias.get(x, x) in self.added:
                    for c in (col, f"marriage_{k}_date", f"marriage_{k}_place"):
                        if c in self.header:
                            self.write(x, c, "")
                else:
                    overlay.set_dropped_marriage(self.ov, x, k, True)

    def _join(self, line, p):
        people = [self.alias.get(x, x) for x in p.get("people", ())]
        keep = self.alias.get(p.get("keep", ""), p.get("keep", ""))
        real = [x for x in people if x not in self.added]
        additions = [x for x in dict.fromkeys(people) if x in self.added]
        target = keep if keep not in self.added else (real[0] if real else keep)
        keys = list(dict.fromkeys(self.resolve(x) for x in real))
        if target in real:
            keys.remove(self.resolve(target))
            keys.append(self.resolve(target))
        if len(keys) > 1:
            new_key = keys[-1]
            members: list[str] = []
            merged_cells: dict[str, str] = {}
            for k in keys:
                members += self.groups.pop(k, [k])
                merged_cells.update(self.cells.pop(k, {}))
            self.set_group(new_key, list(dict.fromkeys(members)))
            for k in keys:
                self.entry_group[k] = new_key
            if merged_cells:
                self.cells[new_key] = merged_cells
            self.write_group(self.groups[new_key])
        for a in additions:
            if a != target:
                self._move_onto(a, target)

    def _move_onto(self, a: str, target: str) -> None:
        """D25: what our team added, moved onto the person it is: empty fields filled, its page
        added, links to it re-pointed, and the addition removed."""
        src = self.added[a]
        for col in self.header:
            value = (src.get(col) or "").strip()
            if col not in _NOT_FILLED and value and not self.current(target, col):
                self.write(target, col, value)
        page = (src.get("image") or "").strip()
        if page and "source_images" in self.header:
            pages = split_pages(self.current(target, "source_images")) or (
                [self.current(target, "image")] if self.current(target, "image") else [])
            if page not in pages:
                self.write(target, "source_images", "|".join([*pages, page]))
        del self.added[a]
        self.alias[a] = target
        self.ov["adds"] = [x for x in self.ov.get("adds", []) if x.get("id") != a]
        for pid in [*self.rows, *self.added]:
            for col in LINK_COLUMNS:
                if col in self.header and self.current(pid, col) == a:
                    self.write(pid, col, target)
        for cells in self.cells.values():
            for col in LINK_COLUMNS:
                if cells.get(col) == a:
                    cells[col] = target

    def _split(self, line, p):
        key = self.resolve(p["person"])
        apart = [e for e in p.get("apart", ()) if e in self.groups.get(key, ())]
        if not apart:
            return
        self.take(key, apart, line.seq)
        for e in apart:
            self.set_group(e, [e])
            self.write_group([e])

    def _move_entry(self, line, p):
        key = self.resolve(p["person"])
        moved = [e for e in p.get("entries", ()) if e in self.groups.get(key, ())]
        if not moved:
            return
        self.take(key, moved, line.seq)
        if p.get("to"):
            to_key = self.resolve(p["to"])
            members = [*self.groups.get(to_key, [to_key]), *moved]
            self.set_group(to_key, members)
            self.write_group(self.groups[to_key])
        else:
            new_key = line.made[0] if line.made else f"moved-{line.seq}"
            self.set_group(new_key, moved)
            self.write_group(moved)

    def _leave_out(self, line, p):
        excludes = self.ov.setdefault("treeExcludes", {})
        for pid in p.get("people", ()):
            excludes[pid] = {"name": self.current(pid, "name"), "verdict": overlay.TREE_EXCLUDE_SET,
                             **BY[line.author], "at": self.now.isoformat()}

    def _not_same(self, line, p):
        """Nothing to write: two people stay two people."""

    def _answer(self, line, p):
        """Nothing to write: "Family, keep them" keeps them."""

    # ── the overlay ─────────────────────────────────────────────────────────────────────────

    def finish(self) -> dict:
        entries = self.ov.setdefault("entries", {})
        for key, cells in self.cells.items():
            if not cells:
                continue
            for e in self.groups.get(key) or [key]:
                ent = entries.setdefault(e, {"edits": {}, "deleted": False, "comments": []})
                ent.setdefault("edits", {}).update(cells)
        return self.ov


def compile_overlay(draft: dict, changes: Sequence[Change], *, remap: Mapping[str, str],
                    rows: Mapping[str, Mapping[str, str]], header: Sequence[str], now: datetime) -> dict:
    """The overlay a build reads: the draft, deep-copied, with every line in force applied."""
    c = _Compile(draft, remap=remap, rows=rows, header=header, now=now)
    for line in active(changes):
        c.apply(line)
    return c.finish()
