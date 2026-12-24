"""The workbench's history: every change, the owner's or our team's, as one line (D20).

The tree is never edited directly. Each line is checked here (``validate``), named in the owner's
words (``label``), kept by the store, and compiled onto the reviewed overlay by
``customer.compile`` for every build. Undo of a line is a compile without it (D22).

See app/README.md.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence, Set
from dataclasses import dataclass
from datetime import datetime

OWNER_KINDS = ("edit_person", "join", "not_same", "leave_out", "answer", "move_entry", "split")
TEAM_KINDS = OWNER_KINDS + ("set_parents", "set_spouse", "remove_marriage", "add_person")
EDITABLE = ("name", "birth_date", "birth_place", "christening_date", "christening_place",
            "death_date", "death_place", "burial_date", "burial_place")
FIELD_WORDS = {"name": "name", "birth_date": "birth date", "birth_place": "birthplace",
               "christening_date": "christening date", "christening_place": "christening place",
               "death_date": "death date", "death_place": "place of death", "burial_date": "burial date",
               "burial_place": "burial place"}
BY = {"owner": {"by": "owner", "byName": "You"}, "team": {"by": "team", "byName": "Our team"}}

CANNOT = "That cannot be changed here."
NOT_IN_TREE = "That person is not in your tree any more."
LEFT_OUT = "That person was left out of your tree. Undo that first."
TWO_DIFFERENT = "Choose two different people."
ONE_PLACE = "We made this person from one place in the book, so there is nothing to pull apart."
LEAVE_ONE = "Leave at least one place in the book with this person."
PLACE_GONE = "That place is not with this person any more."
ALREADY_OWN = "These places are already a person of their own."
TELL_US = "Tell us, and our team will move it."
OWN_PARENT = "A person cannot be their own parent."
FOUR_MARRIAGES = "This person already has four marriages."
SAME_CHILDREN = "They are parents of the same children. Move the children first."
REFUSALS = (CANNOT, NOT_IN_TREE, LEFT_OUT, TWO_DIFFERENT, ONE_PLACE, LEAVE_ONE, PLACE_GONE, ALREADY_OWN,
            TELL_US, OWN_PARENT, FOUR_MARRIAGES, SAME_CHILDREN)

#: The keys whose values name people; every string under them (lists included) is a person id.
PERSON_KEYS = ("person", "people", "children", "father", "mother", "spouse", "child", "a", "b", "keep", "to")
ADDED_PREFIX = "added-"
SPOUSE_SLOTS = (1, 2, 3, 4)
_NUMBER_WORDS = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")


class ChangeRefused(ValueError):
    """A change the workbench will not make; ``detail`` is the owner's words, sent as the 400."""

    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


@dataclass(frozen=True)
class Change:
    """One line of a book's history, as the store keeps it."""

    seq: int
    author: str
    kind: str
    params: dict
    label: str
    page: str
    item: str
    made: tuple[str, ...]
    created_at: datetime
    undone_at: datetime | None
    failed: str


def is_added(pid: str) -> bool:
    """Whether an id is a person our team added (an addition has no entries, D25)."""
    return pid.startswith(ADDED_PREFIX)


def named_ids(params: Mapping) -> list[str]:
    """Every person id a line names, in the order its keys list them."""
    out: list[str] = []
    for key in PERSON_KEYS:
        value = params.get(key)
        for v in (value if isinstance(value, (list, tuple)) else [value]):
            if isinstance(v, str) and v and v not in out:
                out.append(v)
    return out


def _s(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def _ids(value) -> list[str]:
    return list(dict.fromkeys(_s(v) for v in (value or []) if _s(v))) if isinstance(value, list) else []


def _fields(raw, allowed: Sequence[str]) -> dict[str, str]:
    if not isinstance(raw, dict) or any(k not in allowed for k in raw):
        raise ChangeRefused(CANNOT)
    return {k: _s(v) for k, v in raw.items()}


def _slots(row: Mapping[str, str]) -> dict[int, str]:
    return {k: _s(row.get(f"spouse_{k}_id")) for k in SPOUSE_SLOTS}


def validate(kind: str, params: dict, *, author: str, people: Set[str], left_out: Set[str],
             rows: Mapping[str, Mapping[str, str]], entries: Mapping[str, Sequence[str]]) -> dict:
    """The params a line keeps, or ``ChangeRefused`` in the owner's words.

    ``people`` is everyone a line may name: the people of the tree now, and the ids active lines
    made. ``entries`` is each person's entry ids, earliest page first."""
    allowed = OWNER_KINDS if author == "owner" else TEAM_KINDS if author == "team" else ()
    if kind not in allowed:
        raise ChangeRefused(CANNOT)
    p = params if isinstance(params, dict) else {}
    out = _shape(kind, p)
    for pid in named_ids(out):
        if pid not in people:
            raise ChangeRefused(NOT_IN_TREE)
        if pid in left_out:
            raise ChangeRefused(LEFT_OUT)
    _check(kind, out, rows=rows, entries=entries)
    if _s(p.get("answer")):
        out["answer"] = _s(p["answer"])
    return out


def _shape(kind: str, p: dict) -> dict:
    """Only the keys a kind keeps, stripped."""
    if kind == "edit_person":
        fields = _fields(p.get("fields"), EDITABLE)
        if not fields:
            raise ChangeRefused(CANNOT)
        return {"person": _s(p.get("person")), "fields": fields}
    if kind == "join":
        people = _ids(p.get("people"))
        return {"people": people, "keep": _s(p.get("keep")) or (people[0] if people else "")}
    if kind in ("not_same", "remove_marriage"):
        return {"a": _s(p.get("a")), "b": _s(p.get("b"))}
    if kind == "leave_out":
        return {"people": _ids(p.get("people"))}
    if kind == "answer":
        return {}
    if kind == "move_entry":
        return {"person": _s(p.get("person")), "entries": _ids(p.get("entries")), "to": _s(p.get("to"))}
    if kind == "split":
        return {"person": _s(p.get("person")), "apart": _ids(p.get("apart"))}
    if kind == "set_parents":
        return {"children": _ids(p.get("children")), "father": _s(p.get("father")), "mother": _s(p.get("mother"))}
    if kind == "set_spouse":
        return {"person": _s(p.get("person")), "spouse": _s(p.get("spouse")), "date": _s(p.get("date")),
                "place": _s(p.get("place"))}
    # add_person
    out = {"page": _s(p.get("page")), "fields": _fields(p.get("fields") or {}, (*EDITABLE, "sex"))}
    for key in ("father", "mother", "spouse", "child"):
        if _s(p.get(key)):
            out[key] = _s(p[key])
    if not out["page"] or not out["fields"].get("name"):
        raise ChangeRefused(CANNOT)
    return out


def _check(kind: str, p: dict, *, rows, entries) -> None:
    if kind == "join" and len(p["people"]) < 2:
        raise ChangeRefused(TWO_DIFFERENT)
    if kind == "join" and p["keep"] not in p["people"]:
        raise ChangeRefused(CANNOT)
    if kind in ("not_same", "remove_marriage") and (not p["a"] or p["a"] == p["b"]):
        raise ChangeRefused(TWO_DIFFERENT)
    if kind in ("edit_person", "move_entry", "split", "set_spouse") and not p["person"]:
        raise ChangeRefused(NOT_IN_TREE)
    if kind in ("leave_out", "set_parents") and not p.get("people", p.get("children")):
        raise ChangeRefused(NOT_IN_TREE)
    if kind == "split":
        own = list(entries.get(p["person"], ()))
        if len(own) < 2:
            raise ChangeRefused(ONE_PLACE)
        if not p["apart"] or any(e not in own for e in p["apart"]):
            raise ChangeRefused(PLACE_GONE)
        if set(p["apart"]) >= set(own):
            raise ChangeRefused(LEAVE_ONE)
        p["places"] = len(own)
    if kind == "move_entry":
        own = list(entries.get(p["person"], ()))
        if not p["entries"] or any(e not in own for e in p["entries"]):
            raise ChangeRefused(PLACE_GONE)
        if p["to"] == p["person"]:
            raise ChangeRefused(TWO_DIFFERENT)
        if is_added(p["to"]) or is_added(p["person"]):
            raise ChangeRefused(TELL_US)
        if not p["to"] and set(p["entries"]) >= set(own):
            raise ChangeRefused(ALREADY_OWN)
    if kind == "set_parents" and any(c in (p["father"], p["mother"]) for c in p["children"]):
        raise ChangeRefused(OWN_PARENT)
    if kind == "add_person" and p.get("child") and p.get("child") in (p.get("father"), p.get("mother")):
        raise ChangeRefused(OWN_PARENT)
    if kind == "set_spouse":
        if p["person"] == p["spouse"] or not p["spouse"]:
            raise ChangeRefused(TWO_DIFFERENT)
        if all(_slots(rows.get(p["person"], {})).values()):
            raise ChangeRefused(FOUR_MARRIAGES)
    if kind == "remove_marriage":
        a_names_b = p["b"] in _slots(rows.get(p["a"], {})).values()
        b_names_a = p["a"] in _slots(rows.get(p["b"], {})).values()
        if not (a_names_b or b_names_a):
            raise ChangeRefused(SAME_CHILDREN)


def number_word(n: int) -> str:
    return _NUMBER_WORDS[n - 1] if 1 <= n <= len(_NUMBER_WORDS) else f"{n:,}"


def _and(parts: Sequence[str]) -> str:
    parts = list(parts)
    if len(parts) <= 1:
        return "".join(parts)
    return ", ".join(parts[:-1]) + " and " + parts[-1]


def _names(names: Mapping[str, str], ids: Sequence[str]) -> str:
    shown = [names.get(i, "") for i in ids[:3]]
    rest = len(ids) - len(shown)
    return ", ".join(shown) + f" and {rest} more" if rest else _and(shown)


def label(kind: str, params: dict, *, author: str, names: Mapping[str, str], given: Mapping[str, str],
          sexes: Mapping[str, str], person_pages: Mapping[str, str], page_label: str,
          question: str = "", answer_label: str = "") -> str:
    """The line's one plain sentence, as My changes shows it."""
    team = author == "team"
    p = params

    def name(pid: str) -> str:
        return names.get(pid, "")

    def first(pid: str) -> str:
        words = (given.get(pid) or names.get(pid) or "").split()
        return words[0] if words else ""

    if kind == "edit_person":
        words = _and([FIELD_WORDS[c] for c in EDITABLE if c in p["fields"]])
        who = "Our team fixed" if team else "You fixed"
        return f"{who} {name(p['person'])}'s {words} (page {page_label})."
    if kind == "join":
        if team:
            return f"Our team fixed {_and([name(i) for i in p['people']])}: the same person."
        said = _and([f"{name(i)} (page {person_pages.get(i, '')})" for i in p["people"]])
        return f"You said {said} are the same person."
    if kind == "not_same":
        pair = f"{name(p['a'])} and {name(p['b'])}"
        return f"Our team fixed {pair}: two people." if team else f"You said {pair} are two people."
    if kind == "leave_out":
        who = _names(names, p["people"])
        return f"Our team fixed your tree: left {who} out." if team else f"You left {who} out of your tree."
    if kind == "answer":
        who = "Our team" if team else "You"
        return f"{who} answered \u201c{answer_label}\u201d to \u201c{question}\u201d."
    if kind == "set_parents":
        children = _names(names, p["children"])
        if not p.get("father") and not p.get("mother"):
            return f"Our team fixed {children}'s parents: none known."
        return f"Our team fixed {children}'s parents."
    if kind == "set_spouse":
        return f"Our team fixed {name(p['person'])}'s family: married to {name(p['spouse'])}."
    if kind == "remove_marriage":
        return f"Our team fixed {name(p['a'])}'s family: not married to {name(p['b'])}."
    if kind == "add_person":
        added = p["fields"].get("name", "")
        linked = next((p[k] for k in ("father", "mother", "spouse", "child") if p.get(k)), "")
        if linked:
            return f"Our team fixed {name(linked)}'s family: added {added} from page {page_label}."
        return f"Our team fixed your tree: added {added} from page {page_label}."
    if kind == "split":
        f, k, places = first(p["person"]), len(p["apart"]), p.get("places", 0)
        if places and k == places - 1:
            n = number_word(places)
            return (f"Our team fixed {f}: {n} people, one for each page." if team
                    else f"You said {f}'s {n} places are {n} different people.")
        some = f"{number_word(k)} {'person' if k == 1 else 'people'}"
        return f"Our team fixed {f}: separated {some}." if team else f"You separated {some} from {f}."
    # move_entry
    f, n, to = first(p["person"]), len(p["entries"]), p["to"]
    if n == 1:
        if team:
            return (f"Our team fixed {f} on page {page_label}: moved to {name(to)}." if to
                    else f"Our team fixed {f} on page {page_label}: a person of their own.")
        return (f"You moved {f} on page {page_label} to {name(to)}." if to
                else f"You made {f} on page {page_label} a person of their own.")
    places = f"{number_word(n)} places"
    if team:
        return (f"Our team fixed {f}: moved {places} to {name(to)}." if to
                else f"Our team fixed {f}: {places} made one person of their own.")
    return (f"You moved {places} for {f} to {name(to)}." if to
            else f"You made {places} for {f} one person of their own.")


def added_ids(seq: int, kind: str, params: dict) -> tuple[str, ...]:
    """The ids a line adds, known when it is written."""
    return (f"{ADDED_PREFIX}{seq}-0",) if kind == "add_person" else ()


def active(changes: Sequence[Change]) -> list[Change]:
    """The lines in force: not undone, not failed, by seq."""
    return sorted((c for c in changes if c.undone_at is None and not c.failed), key=lambda c: c.seq)


def newest_undoable(changes: Sequence[Change]) -> Change | None:
    lines = active(changes)
    return lines[-1] if lines else None


def dependents(changes: Sequence[Change], seq: int) -> list[Change]:
    """The active lines after ``seq`` that name a person line ``seq`` made."""
    line = next((c for c in changes if c.seq == seq), None)
    if line is None or not line.made:
        return []
    made = set(line.made)
    return [c for c in active(changes) if c.seq > seq and made & set(named_ids(c.params))]


def answered(changes: Sequence[Change]) -> dict[str, str]:
    """Each question answered by a line in force: item key → answer key."""
    return {c.item: c.params.get("answer", "") for c in active(changes) if c.item}


def left_out(changes: Sequence[Change]) -> set[str]:
    """The people of the ``leave_out`` lines in force."""
    return {pid for c in active(changes) if c.kind == "leave_out" for pid in c.params.get("people", ())}
