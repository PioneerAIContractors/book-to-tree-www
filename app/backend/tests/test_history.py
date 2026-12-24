"""The history: what may be changed, by whom, and in what words — Task 3a (D20, D22, D33)."""

from __future__ import annotations

from datetime import datetime

import pytest

from book2tree_app.core.history import (
    BY,
    EDITABLE,
    FIELD_WORDS,
    OWNER_KINDS,
    TEAM_KINDS,
    ChangeRefused,
    active,
    added_ids,
    answered,
    dependents,
    label,
    left_out,
    newest_undoable,
    validate,
)
from book2tree_app.core.words import problems
from tests.books import NOW_ISO, change

NOW = datetime.fromisoformat(NOW_ISO)

NAMES = {"OSCAR-101": "Oscar", "OSCAR-104": "Oscar Fenwick", "HENRY": "Henry Amos Fenwick",
         "ADA": "Ada Moss", "ABBOTT-P": "Abbott", "BARLOW-P": "Barlow", "CRANE-P": "Crane",
         "JASPER": "Jasper Hollis", "HOLLIS": "Jasper Reed Hollis", "LENA": "Lena Fenwick",
         "IDA": "Ida Marsh"}
GIVEN = {"OSCAR-101": "Oscar", "OSCAR-104": "Oscar", "HENRY": "Henry Amos", "ADA": "Ada",
         "ABBOTT-P": "Abbott", "BARLOW-P": "Barlow", "CRANE-P": "Crane", "JASPER": "Jasper",
         "HOLLIS": "Jasper Reed", "LENA": "Lena", "IDA": "Ida"}
SEXES = {pid: "M" for pid in NAMES} | {"ADA": "F", "LENA": "F", "IDA": "F"}
PAGES = {"OSCAR-101": "101", "OSCAR-104": "104", "JASPER": "141", "HOLLIS": "244"}
SEVEN = ["J141", "J244", "J312", "J310", "J400", "J512", "J600"]
SIX_OF_SEVEN = SEVEN[1:]
PEOPLE = set(NAMES) | {"added-9-0"}
ENTRIES = {"JASPER": SEVEN, "HOLLIS": ["H244"], "OSCAR-104": ["O104"], "added-9-0": ["added-9-0"]}
FULL = {f"spouse_{k}_id": f"S{k}" for k in (1, 2, 3, 4)}
ROWS = {"OSCAR-104": {"spouse_1_id": "IDA", "spouse_2_id": ""}, "IDA": {"spouse_1_id": "OSCAR-104"},
        "HENRY": FULL, "ADA": {"spouse_1_id": ""}, "LENA": {}}


def ok(kind, params, *, author="owner", people=PEOPLE, left=frozenset()):
    return validate(kind, params, author=author, people=people, left_out=left, rows=ROWS, entries=ENTRIES)


def refused(kind, params, text, **kw):
    with pytest.raises(ChangeRefused) as exc:
        ok(kind, params, **kw)
    assert exc.value.detail == text == str(exc.value)


def lab(kind, params, *, author="owner", page_label="104", **kw):
    return label(kind, params, author=author, names=NAMES, given=GIVEN, sexes=SEXES, person_pages=PAGES,
                 page_label=page_label, **kw)


def test_the_kinds():
    assert OWNER_KINDS == ("edit_person", "join", "not_same", "leave_out", "answer", "move_entry", "split")
    assert TEAM_KINDS == OWNER_KINDS + ("set_parents", "set_spouse", "remove_marriage", "add_person")
    assert set(FIELD_WORDS) == set(EDITABLE)
    assert BY["team"] == {"by": "team", "byName": "Our team"}


def test_an_owner_cannot_send_a_team_kind():
    with pytest.raises(ChangeRefused, match="That cannot be changed here."):
        ok("set_parents", {"children": ["LENA"], "father": "HENRY", "mother": ""}, author="owner")
    assert ok("set_parents", {"children": ["LENA"], "father": "HENRY", "mother": ""}, author="team")


def test_refusals_use_the_owner_words():
    refused("rename_book", {}, "That cannot be changed here.", author="team")
    refused("edit_person", {"person": "OSCAR-104", "fields": {"notes": "x"}}, "That cannot be changed here.")
    refused("edit_person", {"person": "GONE", "fields": {"name": "x"}}, "That person is not in your tree any more.")
    refused("edit_person", {"person": "OSCAR-104", "fields": {"name": "x"}},
            "That person was left out of your tree. Undo that first.", left={"OSCAR-104"})
    refused("not_same", {"a": "OSCAR-104", "b": "OSCAR-104"}, "Choose two different people.")
    refused("join", {"people": ["OSCAR-104", "OSCAR-104"], "keep": "OSCAR-104"}, "Choose two different people.")
    refused("split", {"person": "HOLLIS", "apart": ["H244"]},
            "We made this person from one place in the book, so there is nothing to pull apart.")
    refused("split", {"person": "JASPER", "apart": SEVEN}, "Leave at least one place in the book with this person.")
    refused("move_entry", {"person": "JASPER", "entries": ["H244"], "to": ""},
            "That place is not with this person any more.")
    refused("move_entry", {"person": "JASPER", "entries": [], "to": ""}, "That place is not with this person any more.")
    refused("move_entry", {"person": "JASPER", "entries": SEVEN, "to": ""},
            "These places are already a person of their own.")
    refused("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "added-9-0"},
            "Tell us, and our team will move it.")
    refused("set_parents", {"children": ["LENA"], "father": "LENA", "mother": ""},
            "A person cannot be their own parent.", author="team")
    refused("set_spouse", {"person": "HENRY", "spouse": "ADA"}, "This person already has four marriages.",
            author="team")
    refused("remove_marriage", {"a": "HENRY", "b": "ADA"},
            "They are parents of the same children. Move the children first.", author="team")


def test_validate_returns_the_params_it_keeps():
    assert ok("edit_person", {"person": "OSCAR-104", "fields": {"name": " Oscar S. Fenwick "}, "x": 1}) == {
        "person": "OSCAR-104", "fields": {"name": "Oscar S. Fenwick"}}
    assert ok("join", {"people": ["OSCAR-101", "OSCAR-104"]}) == {"people": ["OSCAR-101", "OSCAR-104"],
                                                              "keep": "OSCAR-101"}
    assert ok("split", {"person": "JASPER", "apart": SIX_OF_SEVEN})["places"] == 7
    assert ok("remove_marriage", {"a": "OSCAR-104", "b": "IDA"}, author="team") == {"a": "OSCAR-104", "b": "IDA"}
    assert ok("set_spouse", {"person": "OSCAR-104", "spouse": "LENA", "date": "1890"}, author="team") == {
        "person": "OSCAR-104", "spouse": "LENA", "date": "1890", "place": ""}
    assert ok("answer", {"answer": "keep"}) == {"answer": "keep"}
    assert ok("leave_out", {"people": ["ABBOTT-P"], "answer": "leave"}) == {"people": ["ABBOTT-P"], "answer": "leave"}


def test_an_id_made_by_an_active_line_is_allowed():
    assert ok("edit_person", {"person": "J244", "fields": {"name": "Walt"}}, people=PEOPLE | {"J244"})


def test_an_owner_may_move_a_place_and_say_all_different():
    assert ok("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "HOLLIS"})["to"] == "HOLLIS"
    assert ok("move_entry", {"person": "JASPER", "entries": ["J244", "J312"], "to": ""})["to"] == ""
    assert ok("split", {"person": "JASPER", "apart": SIX_OF_SEVEN})["apart"] == SIX_OF_SEVEN


def test_move_refusals():
    refused("move_entry", {"person": "JASPER", "entries": ["O104"], "to": "HOLLIS"},
            "That place is not with this person any more.")
    refused("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "JASPER"}, "Choose two different people.")
    refused("move_entry", {"person": "JASPER", "entries": SEVEN, "to": ""},
            "These places are already a person of their own.")
    refused("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "added-9-0"},
            "Tell us, and our team will move it.")
    refused("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "GONE"},
            "That person is not in your tree any more.")


def test_labels():
    assert lab("join", {"people": ["OSCAR-101", "OSCAR-104"], "keep": "OSCAR-104"}) == (
        "You said Oscar (page 101) and Oscar Fenwick (page 104) are the same person.")
    assert lab("join", {"people": ["OSCAR-101", "OSCAR-104"], "keep": "OSCAR-104"}, author="team") == (
        "Our team fixed Oscar and Oscar Fenwick: the same person.")
    assert lab("set_parents", {"children": ["OSCAR-104"], "father": "HENRY", "mother": "ADA"},
               author="team") == "Our team fixed Oscar Fenwick's parents."
    assert lab("set_parents", {"children": ["OSCAR-104"], "father": "", "mother": ""}, author="team") == (
        "Our team fixed Oscar Fenwick's parents: none known.")
    assert lab("leave_out", {"people": ["ABBOTT-P", "BARLOW-P", "CRANE-P"]}) == (
        "You left Abbott, Barlow and Crane out of your tree.")
    assert lab("leave_out", {"people": ["ABBOTT-P", "BARLOW-P", "CRANE-P", "JASPER", "IDA"]},
               author="team") == "Our team fixed your tree: left Abbott, Barlow, Crane and 2 more out."
    assert lab("edit_person", {"person": "OSCAR-104", "fields": {"death_place": "Ohio", "birth_date": "1850",
                                                                 "name": "G"}}) == (
        "You fixed Oscar Fenwick's name, birth date and place of death (page 104).")
    assert lab("not_same", {"a": "OSCAR-101", "b": "OSCAR-104"}) == "You said Oscar and Oscar Fenwick are two people."
    assert lab("answer", {"answer": "keep"}, question="Family, or only mentioned?",
               answer_label="Family, keep them") == (
        "You answered \u201cFamily, keep them\u201d to \u201cFamily, or only mentioned?\u201d.")
    assert lab("set_spouse", {"person": "OSCAR-104", "spouse": "IDA"}, author="team") == (
        "Our team fixed Oscar Fenwick's family: married to Ida Marsh.")
    assert lab("remove_marriage", {"a": "OSCAR-104", "b": "IDA"}, author="team") == (
        "Our team fixed Oscar Fenwick's family: not married to Ida Marsh.")
    assert lab("add_person", {"page": "0104", "fields": {"name": "Lena Fenwick"}, "father": "OSCAR-104"},
               author="team", page_label="104") == (
        "Our team fixed Oscar Fenwick's family: added Lena Fenwick from page 104.")
    assert lab("add_person", {"page": "0104", "fields": {"name": "Lena Fenwick"}}, author="team") == (
        "Our team fixed your tree: added Lena Fenwick from page 104.")


def test_move_labels():
    kw = {"page_label": "244"}
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "HOLLIS"}, **kw) == (
        "You moved Jasper on page 244 to Jasper Reed Hollis.")
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244"], "to": ""}, **kw) == (
        "You made Jasper on page 244 a person of their own.")
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244", "J312"], "to": "HOLLIS"}, **kw) == (
        "You moved two places for Jasper to Jasper Reed Hollis.")
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244", "J312"], "to": ""}, **kw) == (
        "You made two places for Jasper one person of their own.")
    assert lab("split", {"person": "JASPER", "apart": SIX_OF_SEVEN, "places": 7}, **kw) == (
        "You said Jasper's seven places are seven different people.")
    assert lab("split", {"person": "JASPER", "apart": ["J244", "J312"], "places": 7}, **kw) == (
        "You separated two people from Jasper.")
    team = {"author": "team", **kw}
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244"], "to": "HOLLIS"}, **team) == (
        "Our team fixed Jasper on page 244: moved to Jasper Reed Hollis.")
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244"], "to": ""}, **team) == (
        "Our team fixed Jasper on page 244: a person of their own.")
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244", "J312"], "to": "HOLLIS"}, **team) == (
        "Our team fixed Jasper: moved two places to Jasper Reed Hollis.")
    assert lab("move_entry", {"person": "JASPER", "entries": ["J244", "J312"], "to": ""}, **team) == (
        "Our team fixed Jasper: two places made one person of their own.")
    assert lab("split", {"person": "JASPER", "apart": SIX_OF_SEVEN, "places": 7}, **team) == (
        "Our team fixed Jasper: seven people, one for each page.")
    assert lab("split", {"person": "JASPER", "apart": ["J244"], "places": 7}, **team) == (
        "Our team fixed Jasper: separated one person.")
    assert lab("split", {"person": "JASPER", "apart": ["J244"], "places": 7}, **kw) == (
        "You separated one person from Jasper.")


EVERY_KIND = {
    "edit_person": {"person": "OSCAR-104", "fields": {"birth_date": "1850"}},
    "join": {"people": ["OSCAR-101", "OSCAR-104"], "keep": "OSCAR-104"},
    "not_same": {"a": "OSCAR-101", "b": "OSCAR-104"},
    "leave_out": {"people": ["ABBOTT-P"]},
    "answer": {"answer": "keep"},
    "move_entry": {"person": "JASPER", "entries": ["J244"], "to": "HOLLIS"},
    "split": {"person": "JASPER", "apart": ["J244"], "places": 7},
    "set_parents": {"children": ["LENA"], "father": "OSCAR-104", "mother": "IDA"},
    "set_spouse": {"person": "OSCAR-104", "spouse": "IDA"},
    "remove_marriage": {"a": "OSCAR-104", "b": "IDA"},
    "add_person": {"page": "0104", "fields": {"name": "Lena Fenwick"}, "father": "OSCAR-104"},
}


def test_every_team_label_starts_our_team():
    assert set(EVERY_KIND) == set(TEAM_KINDS)
    for kind, params in EVERY_KIND.items():
        text = lab(kind, params, author="team", question="Q?", answer_label="A")
        assert text.startswith("Our team "), (kind, text)


def test_every_label_and_refusal_is_in_the_owner_words():
    texts = [lab(k, p, author=a, question="Family, or only mentioned?", answer_label="Family, keep them")
             for k, p in EVERY_KIND.items() for a in (("owner", "team") if k in OWNER_KINDS else ("team",))]
    texts += list(FIELD_WORDS.values())
    import book2tree_app.core.history as history

    texts += list(history.REFUSALS)
    assert [t for t in texts if problems(t)] == []


def test_added_ids_are_known_when_written():
    assert added_ids(4, "add_person", {"page": "1", "fields": {}}) == ("added-4-0",)
    assert added_ids(4, "edit_person", {}) == ()


def test_active_and_newest_undoable():
    lines = [change(2, "answer", {"answer": "keep"}, item="k2"), change(1, "answer", {"answer": "x"}),
             change(3, "answer", {}, undone_at=NOW), change(4, "answer", {}, failed="This change could not be made.")]
    assert [c.seq for c in active(lines)] == [1, 2]
    assert newest_undoable(lines).seq == 2
    assert newest_undoable([]) is None


def test_answered_and_left_out_read_active_lines():
    lines = [change(1, "join", {"people": ["A", "B"], "keep": "A", "answer": "same"}, item="printed_twice:A|B"),
             change(2, "answer", {"answer": "keep"}, item="only_mentioned:C"),
             change(3, "leave_out", {"people": ["D", "E"], "answer": "leave"}, item="only_mentioned:D|E",
                    undone_at=NOW),
             change(4, "leave_out", {"people": ["F"]})]
    assert answered(lines) == {"printed_twice:A|B": "same", "only_mentioned:C": "keep"}
    assert left_out(lines) == {"F"}


def test_dependents_of_a_move_to_a_new_person():
    move = change(1, "move_entry", {"person": "W", "entries": ["W2"], "to": ""}, made=("W2",))
    edit = change(2, "edit_person", {"person": "W2", "fields": {"birth_date": "1920"}})
    assert [c.seq for c in dependents([move, edit], 1)] == [2]


def test_dependents_are_later_lines_naming_what_a_line_made():
    split = change(1, "split", {"person": "W", "apart": ["W2", "W3"]}, author="team", made=("W2", "W3"))
    edit = change(2, "edit_person", {"person": "W2", "fields": {"birth_date": "1908"}})
    other = change(3, "edit_person", {"person": "X", "fields": {"name": "X Y"}})
    undone = change(4, "edit_person", {"person": "W3", "fields": {"name": "X Y"}}, undone_at=NOW)
    parents = change(5, "set_parents", {"children": ["Q"], "father": "W3", "mother": ""}, author="team")
    assert [c.seq for c in dependents([split, edit, other, undone, parents], 1)] == [2, 5]
    assert dependents([split, edit], 2) == []
