"""The history compiled onto the reviewed overlay, read back by the console's own readers — Task 3a
(D20, D25, D34)."""

from __future__ import annotations

import copy
from dataclasses import replace
from datetime import datetime

from book_to_tree.export import gedcom, tree_source
from book_to_tree.review import overlay, tree_build

from book2tree_app.core.compile import compile_overlay
from tests.books import BOOK_HEADER, NOW_ISO, change, make_merged_book, rec

NOW = datetime.fromisoformat(NOW_ISO)

A1, A2 = "010-1-GEN", "020-1-GEN"            # one Adam, merged from two pages
EDITED, LEFT = "030-1-GEN", "040-1-GEN"
HAL, WIFE = "050-1-GEN", "050-2-GEN"
C1, C2 = "060-1-GEN", "061-1-GEN"            # two Carls the merge left apart
J141, J244, J312 = "141-1-GEN", "244-1-GEN", "312-1-GEN"   # Jasper, made from three pages
HO = "244-2-GEN"                             # Jasper Reed Hollis, his own entry

RECORDS = [
    rec(A1, "Adam Smith", sex="M", birth_date="1790"),
    rec(A2, "Adam Smith", sex="M", death_date="1850"),
    rec(EDITED, "Eve Jones", sex="F"),
    rec(LEFT, "Stranger"),
    rec(HAL, "Hal Brown", sex="M", spouse_1_id=WIFE, marriage_1_date="1820"),
    rec(WIFE, "Wilma Brown", sex="F", spouse_1_id=HAL, marriage_1_date="1820"),
    rec(C1, "Carl Brown", sex="M", birth_date="1822"),
    rec(C2, "Carl Brown", sex="M", birth_place="Ohio"),
    rec(J141, "Jasper Hollis", sex="M"),
    rec(J244, "Jasper Hollis", sex="M"),
    rec(J312, "Jasper Hollis", sex="M"),
    rec(HO, "Jasper Reed Hollis", sex="M", birth_date="1901"),
]
AUDIT = [(A1, [A1, A2]), (J141, [J141, J244, J312])]


def merged_rows():
    by = {r["id"]: dict(r) for r in RECORDS}
    by[A1].update(death_date="1850", source_images="010|020")
    by[J141]["source_images"] = "141|244|312"
    return [r for rid, r in by.items() if rid not in (A2, J244, J312)]


def book_of(tmp_path, draft=None):
    book = make_merged_book(tmp_path, RECORDS, merged=merged_rows(), audit=AUDIT)
    if draft is not None:
        overlay.save(overlay.overlay_path(book), draft)
    return book


def compiled(book, changes, draft=None):
    draft = overlay.load(overlay.overlay_path(book)) if draft is None else draft
    remap = overlay.effective_remap(book)
    rows = {r["id"]: r for r in tree_source.tree_rows(overlay.people_csv(book))}
    return compile_overlay(draft, changes, remap=remap, rows=rows, header=BOOK_HEADER, now=NOW)


def apply(book, ov):
    overlay.save(overlay.overlay_path(book), ov)
    rows = {r["id"]: r for r in tree_source.tree_rows(overlay.people_csv(book))}
    remap = overlay.effective_remap(book)
    return rows, (lambda rid: remap.get(rid, rid))


def team(seq, kind, params, **kw):
    return change(seq, kind, params, author="team", **kw)


CHANGES_OF_EVERY_KIND = [
    team(1, "edit_person", {"person": EDITED, "fields": {"birth_date": "1812"}}),
    team(2, "split", {"person": A1, "apart": [A2], "places": 2}),
    team(3, "leave_out", {"people": [LEFT]}),
    team(4, "add_person", {"page": "030", "fields": {"name": "Baby Jones", "sex": "F"}, "mother": EDITED}),
    team(5, "set_spouse", {"person": EDITED, "spouse": HAL, "date": "1830", "place": ""}),
    team(6, "remove_marriage", {"a": HAL, "b": WIFE}),
    team(7, "move_entry", {"person": J141, "entries": [J244], "to": HO}),
    team(8, "join", {"people": [C1, C2], "keep": C1}),
    team(9, "set_parents", {"children": [C1], "father": HAL, "mother": ""}),
    team(10, "not_same", {"a": EDITED, "b": HAL}),
    team(11, "answer", {"answer": "keep"}, item="only_mentioned:X"),
]


def test_compile_never_changes_the_draft(tmp_path):
    book = book_of(tmp_path)
    draft = overlay.load(overlay.overlay_path(book))
    draft["regroups"] = {J141: J141, J244: J141, J312: J141}
    before = copy.deepcopy(draft)
    compiled(book, CHANGES_OF_EVERY_KIND, draft=draft)
    assert draft == before


def test_compiled_keys_round_trip_through_the_console_readers(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, CHANGES_OF_EVERY_KIND, draft=overlay.empty())
    rows, person = apply(book, ov)
    assert rows[EDITED]["birth_date"] == "1812"
    assert "added-4-0" in rows and rows["added-4-0"]["mother_id"] == EDITED  # our team's addition
    assert rows["added-4-0"]["image"] == "030" and rows["added-4-0"]["sex"] == "F"
    assert person(A2) != person(A1)                                          # the split
    assert LEFT not in rows                                                  # leave_out
    assert rows[EDITED]["spouse_1_id"] == HAL and rows[EDITED]["marriage_1_date"] == "1830"
    assert rows[HAL]["spouse_1_id"] == "" and rows[WIFE]["spouse_1_id"] == ""   # remove_marriage
    assert person(J244) == person(HO) and person(J141) == person(J312) != person(J244)
    assert person(C1) == person(C2)                                          # the join
    assert rows[person(C1)]["father_id"] == HAL                              # set_parents on the joined Carl
    with gedcom.without_a_model():
        built = tree_build.build(book)
    assert {"added-4-0", EDITED} <= set(built.individuals)
    assert ov["treeExcludes"][LEFT]["by"] == "team"


def test_undo_is_a_compile_without_the_line(tmp_path):
    book = book_of(tmp_path)
    split = team(1, "split", {"person": J141, "apart": [J244], "places": 3}, made=(J244,))
    edit = team(2, "edit_person", {"person": J244, "fields": {"birth_date": "1908"}})
    with_both = compiled(book, [split, edit])
    undone = compiled(book, [split, replace(edit, undone_at=NOW)])
    assert undone == compiled(book, [split]) != with_both
    failed = compiled(book, [split, replace(edit, failed="This change could not be made.")])
    assert failed == undone


def test_an_edit_reaches_the_person_whatever_id_the_merge_keeps(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, [change(1, "edit_person", {"person": C2, "fields": {"death_date": "1890"}}),
                         change(2, "join", {"people": [C2, C1], "keep": C2})])
    rows, person = apply(book, ov)
    assert rows[person(C2)]["death_date"] == "1890"


def test_join_of_two_people_is_one_person_carrying_both_pages(tmp_path):
    book = book_of(tmp_path)
    rows, person = apply(book, compiled(book, [change(1, "join", {"people": [C1, C2], "keep": C1})]))
    carl = rows[person(C1)]
    assert carl["birth_date"] == "1822" and carl["birth_place"] == "Ohio"
    assert C1 not in rows or C2 not in rows
    with gedcom.without_a_model():
        built = tree_build.build(book)
    assert {"060", "061"} <= set(built.individuals[person(C1)].source_images)


def test_join_with_an_addition_moves_it_onto_the_other(tmp_path):
    book = book_of(tmp_path)
    add = team(1, "add_person", {"page": "099", "fields": {"name": "Eve Jones", "birth_place": "Ohio",
                                                           "birth_date": "1801", "sex": "F"}, "child": C1})
    join = team(2, "join", {"people": ["added-1-0", EDITED], "keep": EDITED})
    ov = compiled(book, [add, join])
    assert ov["adds"] == []
    rows, person = apply(book, ov)
    assert "added-1-0" not in rows
    assert rows[EDITED]["birth_place"] == "Ohio" and rows[EDITED]["birth_date"] == "1801"
    assert rows[EDITED]["source_images"].split("|") == ["030", "099"]
    assert rows[C1]["mother_id"] == EDITED                                   # the link re-pointed
    assert rows[EDITED]["sex"] == "F"


def test_an_addition_keeps_what_the_other_already_says(tmp_path):
    book = book_of(tmp_path)
    add = team(1, "add_person", {"page": "099", "fields": {"name": "Carl B.", "birth_date": "1830"}})
    rows, _ = apply(book, compiled(book, [add, team(2, "join", {"people": [C1, "added-1-0"], "keep": C1})]))
    assert rows[C1]["birth_date"] == "1822" and rows[C1]["name"] == "Carl Brown"


def test_a_move_takes_a_place_to_another_person(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, [change(1, "move_entry", {"person": J141, "entries": [J244], "to": HO})])
    _, person = apply(book, ov)
    assert person(J244) == person(HO) and person(J141) == person(J312) != person(J244)
    assert ov["regroups"] == {J141: J141, J312: J141, J244: J244, HO: J244}


def test_a_move_to_a_new_person_stands_alone(tmp_path):
    book = book_of(tmp_path)
    _, person = apply(book, compiled(book, [change(1, "move_entry", {"person": J141, "entries": [J244], "to": ""})]))
    assert person(J244) == J244
    assert person(J141) == person(J312) != person(J244)
    assert person(HO) == HO


def test_two_places_moved_to_a_new_person_are_one_person(tmp_path):
    book = book_of(tmp_path)
    _, person = apply(book, compiled(book, [change(1, "move_entry",
                                                   {"person": J141, "entries": [J244, J312], "to": ""})]))
    assert person(J244) == person(J312) != person(J141)


def test_a_move_holds_over_our_teams_regroup(tmp_path):
    book = book_of(tmp_path)
    draft = overlay.load(overlay.overlay_path(book))
    draft["regroups"] = {J141: J141, J244: J141, J312: J141}
    book_draft = copy.deepcopy(draft)
    overlay.save(overlay.overlay_path(book), book_draft)
    ov = compiled(book, [change(1, "move_entry", {"person": J141, "entries": [J244], "to": HO})], draft=draft)
    _, person = apply(book, ov)
    assert person(J244) == person(HO) != person(J141)


def test_a_join_holds_over_our_teams_regroup(tmp_path):
    book = book_of(tmp_path)
    draft = overlay.empty()
    draft["regroups"] = {C1: C1, C2: C2}
    overlay.save(overlay.overlay_path(book), draft)
    _, person = apply(book, compiled(book, [change(1, "join", {"people": [C1, C2], "keep": C1})], draft=draft))
    assert person(C1) == person(C2)


def test_a_split_holds_over_our_teams_regroup(tmp_path):
    book = book_of(tmp_path)
    draft = overlay.empty()
    draft["regroups"] = {J141: J141, J244: J141, J312: J141}
    overlay.save(overlay.overlay_path(book), draft)
    ov = compiled(book, [change(1, "split", {"person": J141, "apart": [J244, J312], "places": 3})], draft=draft)
    _, person = apply(book, ov)
    assert len({person(J141), person(J244), person(J312)}) == 3


def test_written_groups_leave_merges_and_unmerges_as_the_console_does(tmp_path):
    from api.review_state.merges import _evict_legacy

    book = book_of(tmp_path)
    draft = overlay.empty()
    draft["merges"] = [{"mergeId": "m1", "member_ids": [J244, C1, C2]}, {"mergeId": "m2", "member_ids": [J244, HO]}]
    draft["unmerges"] = {J141: [J244], A1: [A2]}
    ov = compiled(book, [change(1, "move_entry", {"person": J141, "entries": [J244], "to": HO})], draft=draft)
    console = copy.deepcopy(draft)
    _evict_legacy(console, {J141, J312, J244, HO})
    assert ov["merges"] == console["merges"] == [{"mergeId": "m1", "member_ids": [C1, C2]}]
    assert ov["unmerges"] == console["unmerges"] == {A1: [A2]}


def test_remove_marriage_drops_it_from_both_rows(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, [team(1, "remove_marriage", {"a": HAL, "b": WIFE})])
    assert overlay.dropped_marriages(ov) == {HAL: {1}, WIFE: {1}}
    rows, _ = apply(book, ov)
    assert rows[HAL]["spouse_1_id"] == "" and rows[WIFE]["spouse_1_id"] == ""


def test_leave_out_records_who_left_them_out(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, [team(1, "leave_out", {"people": [LEFT]}), change(2, "leave_out", {"people": [C2]})])
    assert ov["treeExcludes"][LEFT] == {"name": "Stranger", "verdict": "set", "by": "team", "byName": "Our team",
                                        "at": NOW_ISO}
    assert ov["treeExcludes"][C2]["by"] == "owner"
    assert overlay.tree_left_out(ov) == {LEFT, C2}


def test_set_parents_on_an_addition_writes_the_add_itself(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, [team(1, "add_person", {"page": "030", "fields": {"name": "Baby"}}),
                         team(2, "set_parents", {"children": ["added-1-0"], "father": HAL, "mother": WIFE}),
                         team(3, "edit_person", {"person": "added-1-0", "fields": {"birth_date": "1825"}})])
    [add] = ov["adds"]
    assert (add["father_id"], add["mother_id"], add["birth_date"]) == (HAL, WIFE, "1825")


def test_set_spouse_takes_the_first_empty_slot(tmp_path):
    book = book_of(tmp_path)
    ov = compiled(book, [team(1, "set_spouse", {"person": HAL, "spouse": EDITED, "date": "", "place": "Ohio"})])
    rows, _ = apply(book, ov)
    assert rows[HAL]["spouse_1_id"] == WIFE and rows[HAL]["spouse_2_id"] == EDITED
    assert rows[HAL]["marriage_2_place"] == "Ohio"
