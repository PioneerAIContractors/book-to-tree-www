"""`book2tree_app.dev_book` writes a made-up book a laptop opens like any other (app/README.md, "Running it
locally")."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest
from book_to_tree import config

from book2tree_app import dev_book, dev_serve
from book2tree_app.core import to_check


def _text(family: dev_book.Family) -> list[str]:
    return [dev_book.readable_text(n, page) for n, page in enumerate(dev_book.book_lines(family), start=1)]


def test_it_refuses_anything_but_local_storage(monkeypatch):
    monkeypatch.setattr(config, "STORAGE_BACKEND", "s3")
    with pytest.raises(RuntimeError, match="local storage only"):
        dev_book.make()


def test_the_same_seed_prints_the_same_book_and_another_seed_another():
    first = _text(dev_book.Family())
    assert first == _text(dev_book.Family()) and len(first) >= 10
    assert first != _text(dev_book.Family(seed=dev_book.SEED + 1))


def test_an_entry_is_numbered_by_its_generation_and_its_childrens_entries_follow_it():
    family = dev_book.Family()
    entries = family.entries()
    assert entries[0] is family.root and entries[0].gen == 1
    for before, after in zip(entries, entries[1:]):
        assert after.gen <= before.gen + 1     # never skips a generation: a child's entry follows its parent's
    assert all(p.father in entries or p.mother in entries for p in entries[1:])
    text = "\n".join(_text(family))
    assert "1. AMOS FENWICK was born 1742" in text and "\n  \u2502 2. " in text


def test_rows_are_read_the_way_extraction_reads_a_page():
    rows = dev_book.rows_of(dev_book.book_lines(dev_book.Family()))
    by_id = {r["id"]: r for r in rows}
    entries = [r for r in rows if r["gen_number"]]
    assert entries and not any(r["father_id"] or r["mother_id"] for r in entries)
    children = [r for r in rows if r["child_number"]]
    assert children and all(by_id[r["father_id"]]["gen_number"] or by_id[r["mother_id"]]["gen_number"]
                            for r in children)
    surnames = {*dev_book.SURNAMES, "Fenwick"}       # the infant the book does not name is listed by surname
    short = [r for r in children if " " not in r["name"] and r["name"] not in surnames]
    assert short and not any(r["birth_date"] for r in short)
    assert {r["name"] for r in rows if not r["sex"] and not r["gen_number"]} >= {"Hiram Tuttle", "Abner Corwin"}


def test_a_made_book_opens_under_its_title_with_the_owners_questions(app_store, settings):
    counts = dev_book.make()
    assert counts["pages"] >= 10 and counts["people"] > 150 and counts["merged rows"] < counts["rows"]
    ext = Path(config.EXTRACTED_DIR) / dev_book.DIR
    with open(ext / config.EXTRACTED_CSV_NAME, encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == counts["rows"]
    pictures = sorted((Path(config.IMAGES_DIR) / dev_book.DIR).iterdir())
    assert [p.name for p in pictures] == [f"{n:04d}.jpg" for n in range(1, counts["pages"] + 1)]
    assert len(list(Path(config.ocr_readable_dir(dev_book.DIR)).iterdir())) == counts["pages"]
    with pytest.raises(FileExistsError):
        dev_book.make()

    [line] = dev_serve.seed_local_books(app_store, settings)
    assert line.startswith(f"{dev_book.DIR}: owner ")
    book = app_store.book_by_dir(dev_book.DIR)
    assert book.title == dev_book.TITLE and book.pages == counts["pages"]

    items = to_check.read(dev_book.DIR)
    kinds = {i.kind for i in items}
    assert {"printed_twice", "over_the_page", "only_mentioned"} <= kinds
    assert {i.suggestion["office"] for i in items if i.kind == "only_mentioned"} == {"generals", "judges"}
    with open(ext / config.EXTRACTED_CSV_NAME, encoding="utf-8") as f:
        names = {r["id"]: r["name"] for r in csv.DictReader(f)}
    pairs = [[names[p] for p in i.people] for i in items if i.kind == "printed_twice"]
    assert any("\u201c" in b and a in b for a, b in pairs)    # the son listed by the name he went by
    # Every child the late branch lists by first name is asked about, though the merge joined their brothers
    # and sisters to their entries: the book's numbers are read where the entries are printed.
    with open(ext / config.EXTRACTED_CSV_NAME, encoding="utf-8") as f:
        first_names = {r["id"] for r in csv.DictReader(f)
                       if r["child_number"] and " " not in r["name"] and not r["birth_date"]}
    asked = {p for i in items for p in i.people}
    assert len(first_names) >= 5 and first_names <= asked
