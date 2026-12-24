"""People a page only mentions — Task 2b."""

from __future__ import annotations

from book_to_tree.extract_catch_all.role_person_filter import ACTION_KEPT, ACTION_TAGGED

from book2tree_app.checks.only_mentioned import (
    OFFICE_PLURALS,
    WORDS_BEFORE,
    Mention,
    kept_by_role_filter,
    mentions,
    office_before,
)

from .rows import row

PRESIDENTS_TEXT = ("6. Mabel Louise Pell, b 1870. In the days of Presidents Abbott, "
                   "Barlow and Crane her father served in the capital.")


def rows_212():
    return [
        row("ROBERT", "0212", "Robert Pell", spouse="SARAH", sex="M"),
        row("SARAH", "0212", "Sarah Thornbury", spouse="ROBERT", sex="F"),
        row("MABEL", "0212", "Mabel Louise Pell", gen="6", father="ROBERT", mother="SARAH"),
        row("ABBOTT-P", "0212", "Abbott"),
        row("BARLOW-P", "0212", "Barlow"),
        row("CRANE-P", "0212", "Crane"),
    ]


def texts_212():
    return {"0212": PRESIDENTS_TEXT}


def test_presidents_on_one_line_are_one_mention():
    [m] = mentions(rows_212(), texts_212(), kept=set())
    assert (m.page, m.people, m.anchor, m.office) == (
        "0212", ("ABBOTT-P", "BARLOW-P", "CRANE-P"), "MABEL", "presidents")


def test_a_kept_role_row_is_a_candidate():
    rows = rows_212()[:3] + [row("REV-AMOS", "0212", "Amos Hale Ward")]
    texts = {"0212": "6. Mabel Louise Pell, b 1870, was married by Amos Hale Ward."}
    assert mentions(rows, texts, kept=set()) == []
    assert mentions(rows, texts, kept={"REV-AMOS"}) == [Mention("0212", ("REV-AMOS",), "MABEL", "")]


def test_an_office_in_the_name_itself():
    rows = rows_212()[:3] + [row("PS", "0212", "President Smith")]
    assert mentions(rows, {"0212": "Mabel met President Smith."}, kept=set()) == [
        Mention("0212", ("PS",), "MABEL", "presidents")]


def test_a_linked_or_dated_row_is_never_a_candidate():
    dated = rows_212()[:3] + [row("PS", "0212", "President Smith", birth="1840")]
    assert mentions(dated, {"0212": "President Smith"}, kept={"PS"}) == []
    linked = rows_212()[:3] + [row("PS", "0212", "President Smith", spouse="X"), row("X", "0212", "Ann")]
    assert mentions(linked, {"0212": "President Smith"}, kept={"PS"}) == []
    named_as_parent = rows_212()[:3] + [row("PS", "0212", "President Smith"),
                                        row("KID", "0212", "Kid Smith", father="PS")]
    assert mentions(named_as_parent, {"0212": "President Smith"}, kept={"PS"}) == []


def test_a_candidate_with_no_anchor_on_its_page_is_dropped():
    rows = rows_212()[:3] + [row("ABBOTT-P", "0213", "Abbott")]
    assert mentions(rows, {"0213": "President Abbott"}, kept=set()) == []
    above = [row("ABBOTT-P", "0212", "Abbott")] + rows_212()[:3]
    assert mentions(above, texts_212(), kept=set()) == []


def test_mixed_offices_share_none():
    rows = rows_212()[:3] + [row("ABBOTT-P", "0212", "Abbott"), row("DUNN-S", "0212", "Dunn")]
    texts = {"0212": "under President Abbott and Senator Dunn"}
    [m] = mentions(rows, texts, kept=set())
    assert m.people == ("ABBOTT-P", "DUNN-S") and m.office == ""


def test_office_six_words_back_and_no_further():
    assert WORDS_BEFORE == 6
    assert office_before("Governor one two three four five Smith", "smith") == "governors"
    assert office_before("Governor one two three four five six Smith", "smith") == ""
    assert office_before(PRESIDENTS_TEXT, "Crane") == "presidents"
    assert office_before("Gen\u00e9ral Moore", "moore") == "generals"
    assert office_before("Judge Smith and Smith", "smith") == "judges"
    assert office_before("no one here", "smith") == ""
    assert OFFICE_PLURALS["congressman"] == "congressmen"


def test_kept_by_role_filter_reads_kept_rows_through_the_remap():
    audit = [{"id": "r1", "action": ACTION_KEPT}, {"id": "r2", "action": ACTION_TAGGED},
             {"id": "r3", "action": ACTION_KEPT}]
    assert kept_by_role_filter(audit, {"r1": "P1", "r2": "P2"}) == {"P1", "r3"}
    assert kept_by_role_filter([], {}) == set()
