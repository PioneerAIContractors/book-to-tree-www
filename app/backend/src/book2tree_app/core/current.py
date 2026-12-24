"""A workbench book's own files beside its copy of the reviewed book (D20, D21).

* ``_draft/``: the reviewed overlay, rows and grouping, written ONCE when the workbench book is
  made and never altered. Every build compiles the history onto this draft.
* ``_current-rows.json.gz``: the rows the last build was built from (``TreeBuild.rows``).
* ``_tree-counts.json``: what the book's summary reads, so no summary opens a tree.

And the pages' readable text, found by page number (`readable_pages`).

All of it through the storage facade.
"""

from __future__ import annotations

import gzip
import json
from collections.abc import Mapping, Sequence
from pathlib import Path

from book_to_tree import config, storage
from book_to_tree.ocr.render import readable_lines
from book_to_tree.page_number import page_number
from book_to_tree.review import overlay
from book_to_tree.review.tree_build import TreeBuild

DRAFT_DIR = "_draft"
ROWS_NAME = "_current-rows.json.gz"
REMAP_NAME = "remap.json"
COUNTS_NAME = "_tree-counts.json"
DRAFT_ROWS_NAME = "rows.json.gz"


def _book_dir(book: str) -> Path:
    return config.EXTRACTED_DIR / book


def draft_dir(book: str) -> Path:
    return _book_dir(book) / DRAFT_DIR


def _write_gz(path: Path, rows: Sequence[Mapping[str, str]]) -> None:
    storage.write_bytes(path, gzip.compress(json.dumps([dict(r) for r in rows], ensure_ascii=False).encode()))


def _read_gz(path: Path) -> list[dict]:
    return json.loads(gzip.decompress(storage.read_bytes(path)).decode())


def save_draft(book: str, rows: Sequence[Mapping[str, str]]) -> None:
    """Write the draft: the reviewed overlay, the rows and the grouping. Written once."""
    target = draft_dir(book) / overlay.OVERLAY_FILENAME
    if storage.exists(target):
        raise FileExistsError(f"{book}: the draft is written once and already exists")
    ext = _book_dir(book)
    reviewed = overlay.load(overlay.overlay_path(ext), strict=True)
    _write_gz(draft_dir(book) / DRAFT_ROWS_NAME, rows)
    storage.write_json(draft_dir(book) / REMAP_NAME, overlay.effective_remap(ext))
    overlay.save(target, reviewed)


def is_workbench_book(book: str) -> bool:
    """Whether ``book`` came through the workbench's make: it has a draft. The draft is written once, by
    `draft.make_draft`, which runs only after `draft.review_refusals` found nothing (D6) — so a book with no
    draft is a book our team's review never handed to an owner, and nothing of the workbench writes it."""
    return storage.exists(draft_dir(book) / overlay.OVERLAY_FILENAME)


def draft_overlay(book: str) -> dict:
    path = draft_dir(book) / overlay.OVERLAY_FILENAME
    if not storage.exists(path):
        raise FileNotFoundError(f"{book}: no draft overlay")
    return overlay.load(path, strict=True)


def draft_remap(book: str) -> dict[str, str]:
    return dict(storage.read_json(draft_dir(book) / REMAP_NAME))


def draft_rows(book: str) -> list[dict]:
    return _read_gz(draft_dir(book) / DRAFT_ROWS_NAME)


def write_rows(book: str, rows: Sequence[Mapping[str, str]]) -> Path:
    path = _book_dir(book) / ROWS_NAME
    _write_gz(path, rows)
    return path


def read_rows(book: str) -> list[dict]:
    """The rows of the last build, or none before the first."""
    path = _book_dir(book) / ROWS_NAME
    return _read_gz(path) if storage.exists(path) else []


def write_counts(book: str, built: TreeBuild) -> None:
    storage.write_json(_book_dir(book) / COUNTS_NAME, {"people": len(built.individuals)})


def counts(book: str) -> dict | None:
    path = _book_dir(book) / COUNTS_NAME
    return storage.read_json(path) if storage.exists(path) else None


def readable_pages(book: str) -> dict[int, list[Path]]:
    """``{page number: [readable text file, …]}``, listed once. A row names its scan by the image ("0047.jpg")
    and the OCR names its text by the page ("0047.txt"), so a scan finds its text by page number. A page read
    in parts ("0050.txt", "0050_2.txt") keeps every part, by file name, as the console's page workspace does."""
    out: dict[int, list[Path]] = {}
    for path in sorted(storage.list_keys(config.ocr_readable_dir(book), suffix=config.OCR_READABLE_SUFFIX),
                       key=lambda p: p.name):
        out.setdefault(page_number(path.stem), []).append(path)
    return out


def page_text(book: str, scan: str, pages: Mapping[int, Sequence[Path]] | None = None) -> str | None:
    """The readable text of the page ``scan`` names, its parts joined, or None when the page was not read.
    ``pages`` is `readable_pages`' answer, for a caller that reads many pages."""
    parts = (readable_pages(book) if pages is None else pages).get(page_number(scan))
    return "\n".join(storage.read_text(p) for p in parts) if parts else None


def page_lines(book: str, scan: str, pages: Mapping[int, Sequence[Path]] | None = None) -> list[str] | None:
    """The printed lines of a page's readable text, or None when the page was not read."""
    text = page_text(book, scan, pages)
    return None if text is None else readable_lines(text)
