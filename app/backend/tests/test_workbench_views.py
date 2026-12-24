"""The workbench's views of a book — Task 6b: who a person is in one line, the quotes from the page, and the
entries read the merge's way."""

from __future__ import annotations

import pytest

from book2tree_app import workbench_views as wv
from tests.wb_fixture import C1, C2, ES, GL, GS, HO, HY, J141, J244, UN, make_workbench_book

DIR = "wb"


@pytest.fixture
def view():
    make_workbench_book(DIR)
    return wv.build_view(DIR)


def test_relation_line_names_the_parents(view):
    assert wv.relation_line(view, GL) == "son of Henry Amos Fenwick and Ada Moss"


def test_relation_line_falls_back_to_the_spouse_then_the_children(view):
    assert wv.relation_line(view, GS) == "husband of Ida Marsh"
    assert wv.relation_line(view, C1) == ""


def test_who_line_joins_spouse_and_children(view):
    assert wv.who_line(view, GS) == "husband of Ida Marsh, father of Lena and 1 more"
    assert wv.who_line(view, GL) == "son of Henry Amos Fenwick and Ada Moss"
    assert wv.who_line(view, HY) == "page 50"


def test_person_row_reads_as_the_spec(view):
    row = wv.person_row(view, GS)
    assert row == {"id": GS, "name": "Oscar Fenwick", "line": "died about 1920 · husband of Ida Marsh",
                   "page": "50", "group": "oscar fenwick"}
    assert wv.person_row(view, C2)["line"] == "page 61"


def test_a_quote_is_the_paragraph_holding_the_mark(view):
    q = wv.quote(view, "050", ["Barlow", "Crane"])
    assert q == {"scan": "050", "label": "50", "text": "Pallbearers at his funeral were Barlow and Crane.",
                 "marks": ["Barlow", "Crane"], "caption": None}


def test_a_long_paragraph_is_cut_around_the_mark(view):
    text = "word " * 200 + "Lena was here. " + "more " * 200
    q = wv.quote_of_text("050", "50", [text], ["Lena"], None)
    assert len(q["text"]) <= 302 and q["text"].startswith("…") and q["text"].endswith("…")
    assert "Lena" in q["text"]


def test_a_page_we_could_not_read_quotes_nothing(view):
    assert wv.quote(view, "060", ["Carl"])["text"] == ""


def test_entries_are_earliest_page_first(view):
    assert view.entries[J141] == [J141, J244, "312-1-GEN"]
    assert view.entries[HO] == [HO]


def test_entries_read_the_merge_way():
    """Two rows that print one id on different pages are two entries (CLAUDE.md: a printed id is not a key)."""
    rows = [{"id": "1", "name": "Ivon", "image": "057"}, {"id": "1", "name": "Wulfric", "image": "340"}]
    records = wv.records_of(rows)
    assert len({r["id"] for r in records}) == 2
    entries = wv.entries_by_person(records, {})
    assert sorted(len(v) for v in entries.values()) == [1, 1]


def test_an_unnamed_child_is_not_printed(view):
    assert wv.relative(view, UN, GS)["printed"] is False
    assert wv.relative(view, ES, GS)["printed"] is True


def test_search_orders_people_with_one_name_together(view):
    ids = [r["id"] for r in wv.search(view, "")]
    assert abs(ids.index(C1) - ids.index(C2)) == 1
