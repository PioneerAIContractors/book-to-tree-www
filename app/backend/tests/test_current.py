"""The draft and the current rows and counts of a workbench book — Task 3b."""

from __future__ import annotations

import pytest
from book_to_tree import config, storage
from book_to_tree.export import tree_source
from book_to_tree.review import overlay

from book2tree_app.core import current
from tests.books import make_merged_book

from .test_compile import AUDIT, J141, J244, RECORDS, merged_rows


@pytest.fixture
def tmp_book():
    book = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT)
    ov = overlay.empty()
    ov["regroups"] = {J141: J141, J244: J141}
    overlay.save(overlay.overlay_path(book), ov)
    return book


def test_draft_is_written_once(tmp_book):
    rows = tree_source.tree_rows(overlay.people_csv(tmp_book))
    current.save_draft("bk", rows)
    assert current.draft_dir("bk") == config.EXTRACTED_DIR / "bk" / current.DRAFT_DIR
    assert current.draft_overlay("bk")["regroups"] == {J141: J141, J244: J141}
    assert current.draft_rows("bk") == rows
    assert current.draft_remap("bk") == overlay.effective_remap(tmp_book)
    with pytest.raises(FileExistsError):
        current.save_draft("bk", rows)


def test_a_book_with_no_draft_has_no_draft_overlay(tmp_book):
    with pytest.raises(FileNotFoundError):
        current.draft_overlay("bk")


def test_rows_and_counts_round_trip(tmp_book):
    assert current.read_rows("bk") == [] and current.counts("bk") is None
    path = current.write_rows("bk", [{"id": "a", "name": "A"}])
    assert path == config.EXTRACTED_DIR / "bk" / current.ROWS_NAME
    assert current.read_rows("bk") == [{"id": "a", "name": "A"}]

    class Built:
        individuals = {"a": 1, "b": 2}

    current.write_counts("bk", Built())
    assert current.counts("bk") == {"people": 2}


def test_page_lines_of_an_unread_page_is_none(tmp_book):
    assert current.page_lines("bk", "0047") is None
    storage.write_text(config.ocr_readable_dir("bk") / f"0047{config.OCR_READABLE_SUFFIX}",
                       "5. Ruth Calloway, b 1800.\n\nShe married Henry.\n")
    assert current.page_lines("bk", "0047") == ["5. Ruth Calloway, b 1800.", "She married Henry."]


def test_a_scan_finds_its_text_by_page_number(tmp_book):
    # Real books name a scan by its image ("0047.jpg") and its text by the page ("0047.txt").
    storage.write_text(config.ocr_readable_dir("bk") / f"0047{config.OCR_READABLE_SUFFIX}", "5. Ruth Calloway.\n")
    assert current.page_lines("bk", "0047.jpg") == ["5. Ruth Calloway."]


def test_a_page_read_in_parts_gives_every_part_in_order(tmp_book):
    for name, text in (("0050_2", "Second column.\n"), ("0050", "First column.\n")):
        storage.write_text(config.ocr_readable_dir("bk") / f"{name}{config.OCR_READABLE_SUFFIX}", text)
    pages = current.readable_pages("bk")
    assert [p.name for p in pages[50]] == ["0050.txt", "0050_2.txt"]
    assert current.page_lines("bk", "0050.jpg", pages) == ["First column.", "Second column."]
