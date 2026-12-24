"""Rebuilding a workbench book's tree from its history, in the child process — Task 3b (D20, D21)."""

from __future__ import annotations

from datetime import datetime

import pytest
from book_to_tree import config
from book_to_tree.export import gedcom, tree_source
from book_to_tree.review import overlay, tree_build

from book2tree_app import rebuild_one
from book2tree_app.core import current
from tests.books import NOW_ISO, UID, make_book, make_merged_book

from .test_compile import AUDIT, C1, C2, EDITED, HAL, HO, J141, J244, J312, RECORDS, WIFE, merged_rows

NOW = datetime.fromisoformat(NOW_ISO)


@pytest.fixture
def tmp_merged_book(store):
    book = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT)
    with gedcom.without_a_model():
        tree_build.store(book, tree_build.build(book))
    current.save_draft("bk", tree_source.tree_rows(overlay.people_csv(book)))
    store.add_book(make_book(dir_name="bk"))
    return book


def add(store, kind, params, author="owner"):
    return store.add_change(UID, author=author, kind=kind, params=params, label="", page="", item="", now=NOW)


def test_rebuild_with_no_changes_keeps_the_reviewed_tree(store, tmp_merged_book):
    before = tree_build.stored(tmp_merged_book)
    assert rebuild_one.rebuild(UID, store=store, now=NOW) == 0
    after = tree_build.stored(tmp_merged_book)
    assert set(after.individuals) == set(before.individuals)
    assert set(after.families) == set(before.families)
    assert current.counts("bk") == {"people": len(after.individuals)}
    assert store.book_by_uid(UID).built_seq == 0


def test_rebuild_applies_every_line_and_records_built_seq(store, tmp_merged_book):
    add(store, "edit_person", {"person": EDITED, "fields": {"birth_date": "1812"}})
    add(store, "join", {"people": [C1, C2], "keep": C1})
    rebuild_one.rebuild(UID, store=store, now=NOW)
    built = tree_build.stored(tmp_merged_book)
    assert {r["id"]: r for r in current.read_rows("bk")}[EDITED]["birth_date"] == "1812"
    assert len([p for p in built.individuals.values() if p.name == "Carl Brown"]) == 1
    book = store.book_by_uid(UID)
    assert (book.built_seq, book.built_edits, book.build_error) == (2, 2, "")
    assert [c.made for c in store.changes(UID)] == [(), (C1,)]


def test_rebuild_records_what_a_split_made(store, tmp_merged_book):
    add(store, "split", {"person": J141, "apart": [J244, J312], "places": 3})
    rebuild_one.rebuild(UID, store=store, now=NOW)
    [line] = store.changes(UID)
    assert line.made == (J244, J312)
    assert {J244, J312} <= set(tree_build.stored(tmp_merged_book).individuals)


def test_rebuild_records_what_a_move_made(store, tmp_merged_book):
    add(store, "move_entry", {"person": J141, "entries": [J244], "to": HO})
    rebuild_one.rebuild(UID, store=store, now=NOW)
    [line] = store.changes(UID)
    remap = overlay.effective_remap(tmp_merged_book)
    assert line.made == (remap[J244],) == (remap[HO],)


def test_an_undo_alone_puts_the_book_behind(store, tmp_merged_book):
    for year in ("1801", "1802", "1803"):
        add(store, "edit_person", {"person": EDITED, "fields": {"death_date": year}})
    add(store, "edit_person", {"person": C1, "fields": {"death_date": "1900"}})
    rebuild_one.rebuild(UID, store=store, now=NOW)
    assert store.books_behind() == []
    store.undo_changes(UID, [3], NOW)
    assert store.books_behind() == [UID]
    rebuild_one.rebuild(UID, store=store, now=NOW)
    assert {r["id"]: r for r in current.read_rows("bk")}[EDITED]["death_date"] == "1802"
    assert store.books_behind() == []


def test_the_build_runs_without_a_model(store, tmp_merged_book, monkeypatch):
    seen = []
    real = tree_build.build

    def build(ext, **kw):
        seen.append(gedcom._MODEL_ALLOWED.get())
        return real(ext, **kw)

    monkeypatch.setattr(tree_build, "build", build)
    rebuild_one.rebuild(UID, store=store, now=NOW)
    assert seen == [False]


def test_main_exits_2_naming_the_error(store, tmp_merged_book, monkeypatch, capsys):
    monkeypatch.setattr(rebuild_one, "open_store", lambda settings: store)
    monkeypatch.setattr(rebuild_one.config, "database_url", lambda: "")

    def boom(ext, **kw):
        raise ValueError("no rows")

    monkeypatch.setattr(tree_build, "build", boom)
    assert rebuild_one.main(["--uid", UID]) == 2
    assert capsys.readouterr().err.strip().endswith("ValueError: no rows")


def test_main_refuses_the_internal_bucket(monkeypatch, capsys):
    monkeypatch.setattr(rebuild_one.config, "STORAGE_BACKEND", "s3")
    monkeypatch.setattr(rebuild_one.config, "S3_BUCKET", "book-to-tree")
    monkeypatch.setattr(rebuild_one.config, "database_url", lambda: "")
    assert rebuild_one.main(["--uid", UID]) == 2
    assert "CustomerEnvironmentError" in capsys.readouterr().err


def test_the_first_rebuild_reads_the_draft_rows(store, tmp_merged_book):
    """Before any build of its own the compile reads cells from the draft's rows: a marriage is found
    in the slot the draft prints it in."""
    add(store, "remove_marriage", {"a": HAL, "b": WIFE}, author="team")
    rebuild_one.rebuild(UID, store=store, now=NOW)
    rows = {r["id"]: r for r in current.read_rows("bk")}
    assert rows[HAL]["spouse_1_id"] == "" and rows[WIFE]["spouse_1_id"] == ""


def test_the_memory_store_builds_in_the_apis_own_process(store, tmp_merged_book, settings):
    """A child process could not see the memory store's books, so a laptop run builds in the queue's thread."""
    from book2tree_app.builds import BuildQueue

    assert settings.store == "memory"
    add(store, "edit_person", {"person": EDITED, "fields": {"birth_date": "1812"}})
    q = BuildQueue(store, settings)
    q.start()
    q.drain(60)
    assert {r["id"]: r for r in current.read_rows("bk")}[EDITED]["birth_date"] == "1812"
    book = store.book_by_uid(UID)
    assert (book.built_seq, book.built_edits, book.build_error) == (1, 1, "")
    assert not store.changes(UID)[0].failed


def test_an_in_process_build_names_its_error(store):
    from book2tree_app.builds import in_process

    assert in_process(store)("0" * 32) == (False, f"LookupError: no workbench book {'0' * 32}")
