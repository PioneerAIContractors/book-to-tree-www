"""The family tree file — Task 4b: the current tree, written by the publish job's own writer with a note in
its header saying where it came from (D12: people left out are not in the stored tree, so nothing is
filtered here)."""

from __future__ import annotations

from datetime import date, datetime

import pytest
from book_to_tree import config
from book_to_tree.export import gedcom, tree_source
from book_to_tree.review import overlay, tree_build

from book2tree_app import rebuild_one
from book2tree_app.core import current, words
from book2tree_app.core.deliverables import (
    NoStoredTree,
    NotAWorkbenchBook,
    file_name,
    file_note,
    gedcom_text,
)
from tests.books import NOW_ISO, UID, make_book, make_merged_book

from .test_compile import AUDIT, LEFT, RECORDS, merged_rows

TITLE = "The Fenwick Family History"
TODAY = date(2026, 12, 23)
NOW = datetime.fromisoformat(NOW_ISO)


@pytest.fixture
def tmp_merged_book(store):
    book = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT)
    with gedcom.without_a_model():
        tree_build.store(book, tree_build.build(book))
    current.save_draft("bk", tree_source.tree_rows(overlay.people_csv(book)))
    store.add_book(make_book(dir_name="bk"))
    return book


def _names(text: str) -> list[str]:
    return [ln[len("1 NAME "):] for ln in text.splitlines() if ln.startswith("1 NAME ")]


def test_file_note_words():
    assert file_note(title=TITLE, made=TODAY) == (
        "Made by book2tree on 23 December 2026 from “The Fenwick Family History”, and checked by our team. "
        "Every person cites the page they came from.")


def test_file_note_day_has_no_leading_zero():
    assert file_note(title="T", made=date(2027, 1, 5)).startswith("Made by book2tree on 5 January 2027 from")


def test_the_file_holds_the_stored_tree(tmp_merged_book):
    built = tree_build.stored(tmp_merged_book)
    text = gedcom_text("bk", title=TITLE, today=TODAY)
    assert sum(ln.endswith(" INDI") for ln in text.splitlines()) == len(built.individuals)
    assert f"1 NOTE {file_note(title=TITLE, made=TODAY)}" in text.splitlines()
    assert f"1 TITL {TITLE}" in text.splitlines()


def test_a_person_left_out_is_not_in_the_file(store, tmp_merged_book):
    assert any(n.startswith("Stranger") for n in _names(gedcom_text("bk", title=TITLE, today=TODAY)))
    store.add_change(UID, author="owner", kind="leave_out", params={"people": [LEFT]}, label="", page="",
                     item="", now=NOW)
    assert rebuild_one.rebuild(UID, store=store, now=NOW) == 0
    assert not any(n.startswith("Stranger") for n in _names(gedcom_text("bk", title=TITLE, today=TODAY)))


def test_no_stored_tree_raises(store):
    book = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT)
    current.save_draft("bk", tree_source.tree_rows(overlay.people_csv(book)))
    with pytest.raises(NoStoredTree):
        gedcom_text("bk", title=TITLE, today=TODAY)


def test_a_book_that_never_came_through_make_is_refused(store):
    book = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT)
    with gedcom.without_a_model():
        tree_build.store(book, tree_build.build(book))
    with pytest.raises(NotAWorkbenchBook):
        gedcom_text("bk", title=TITLE, today=TODAY)


def test_the_note_is_in_the_owner_words():
    """Our words only: the title is the owner's own book's, whatever words it holds."""
    assert words.problems(file_note(title="T", made=TODAY)) == []
    assert file_note(title="Family Records", made=TODAY).count("Family Records") == 1


def test_file_name():
    assert file_name(TITLE) == "The-Fenwick-Family-History.ged"
