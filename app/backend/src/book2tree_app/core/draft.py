"""Making a workbench book (app/README.md): our team's review asked, the source checked, the draft.

A workbench book is made only from a book our team's review approved (D6), and "approved" is the publish job's
own definition: `review_refusals` asks the upload gate's rules through the gate's own functions — a reviewer and
a lead (two people) approved its merge review, a lead who is not the merge reviewer approved its tree review, it
is not held, and the stored tree is the approved version. It never asks the FamilySearch ledger: the workbench
publishes nothing. A file that cannot be read is itself a refusal, naming the file and the exception.

`make_draft` then writes the owner's questions (D17) and the draft — the reviewed overlay, the rows and the
grouping every later rebuild starts from — once. `current.is_workbench_book` reads that draft, and is what lets
the workbench's download write the book's file (`deliverables`).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

from book_to_tree import config, storage
from book_to_tree.batch import machine_hold
from book_to_tree.dedup import source_images
from book_to_tree.dedup.pipeline import MERGE_AUDIT_FILENAME
from book_to_tree.export import place_standardize, tree_source
from book_to_tree.extract_catch_all import role_person_filter
from book_to_tree.review import overlay, tree_build, upload_gate

from book2tree_app.checks import book_numbers, only_mentioned
from book2tree_app.core import current, shape, to_check
from book2tree_app.core.to_check import Item

REQUIRED = ("extracted.csv", "extracted-merged.csv", MERGE_AUDIT_FILENAME)


class NotReady(ValueError):
    """The source book lacks what a workbench book is made from."""


class _CannotRead(Exception):
    pass


def _ext(dir_name: str) -> Path:
    return config.EXTRACTED_DIR / dir_name


def book_prefixes(dir_name: str) -> list[Path]:
    """Where a book lives, in the order `make` copies it: its CSVs and review first (D6), then its OCR, then its
    page images."""
    return [config.EXTRACTED_DIR / dir_name, config.OCR_OUTPUT_DIR / dir_name, config.IMAGES_DIR / dir_name]


def book_files(dir_name: str) -> list[Path]:
    """The book's files outside its prefixes that `make` copies with its CSVs, before the review is asked: the
    place answers stage 49 saved (`OUTPUT_DIR/<book>/`). The approved version's digest covers them
    (`upload_gate.tree_version`), so a copy without them is a tree nobody approved, and the family tree file
    names its places by them."""
    return [place_standardize.audit_path(dir_name)]


def _read(what: str, read: Callable[[], Any]) -> Any:
    try:
        return read()
    except Exception as exc:  # noqa: BLE001 - reported as the refusal, never swallowed
        raise _CannotRead(f"{what} could not be read ({type(exc).__name__}: {exc})") from exc


def review_refusals(dir_name: str, *, same_person: upload_gate.SamePerson) -> list[str]:
    """Why our team's review has not approved ``dir_name`` — ``[]`` when it has. Every reason is named."""
    ext = _ext(dir_name)
    try:
        ov = _read("its review file", lambda: upload_gate.book_overlay(ext))
        reasons = upload_gate.approval_refusals(ov, same_person=same_person)
        held = _read("its machine-stage hold", lambda: machine_hold.read(ext))
        if (why := upload_gate.hold_refusal(held)) is not None:
            reasons.append(why)
        built = _read("the tree stored with it", lambda: tree_build.stored(ext))
        version = (_read("the version of its stored tree", lambda: upload_gate.tree_version(ext, built))
                   if built is not None else None)
        reasons += upload_gate.version_refusals(upload_gate.approved_version(ov), version)
    except _CannotRead as exc:
        return [str(exc)]
    return reasons


def check_source(dir_name: str) -> None:
    """Raise `NotReady` naming every required file the source lacks, and a missing stored tree (D18)."""
    ext = _ext(dir_name)
    missing = [name for name in REQUIRED if not storage.exists(ext / name)]
    if tree_build.stored(ext) is None:
        missing.append("no stored tree")
    if missing:
        raise NotReady(f"{dir_name}: " + ", ".join(missing))


def _scans(rows: Sequence[Mapping[str, str]]) -> list[str]:
    return sorted({s for r in rows for s in (r.get("image", ""), *source_images.split(r.get("source_images")))
                   if s})


def page_texts(dir_name: str, rows: Sequence[Mapping[str, str]]) -> dict[str, str]:
    """``{scan: its printed lines}`` for every scan a row cites whose readable text exists."""
    out = {}
    pages = current.readable_pages(dir_name)
    for scan in _scans(rows):
        lines = current.page_lines(dir_name, scan, pages)
        if lines is not None:
            out[scan] = "\n".join(lines)
    return out


def _role_audit(dir_name: str) -> list[dict]:
    path = _ext(dir_name) / role_person_filter.AUDIT_FILENAME
    return storage.read_rows(path)[1] if storage.exists(path) else []


def _extracted(dir_name: str) -> list[dict]:
    """The rows as extraction read them, before the merge, in its order; ``[]`` when there are none."""
    path = _ext(dir_name) / config.EXTRACTED_CSV_NAME
    return storage.read_rows(path)[1] if storage.exists(path) else []


def make_draft(dir_name: str, *, reasons: dict[str, str] | None = None) -> list[Item]:
    """The owner's questions, ordered strongest first (D17), written with the draft, the current rows and the
    tree's counts. Through the storage facade only. ``reasons``, when given, is filled with each pair's own
    reason (`Pair.why`) by its question's key, for the team to read before the owner's link is sent."""
    ext = _ext(dir_name)
    rows = tree_source.tree_rows(overlay.people_csv(ext))
    built = tree_build.stored(ext)
    if built is None:
        raise NotReady(f"{dir_name}: no stored tree")
    texts = page_texts(dir_name, rows)
    remap = overlay.effective_remap(ext)

    # The book's numbers are read in the book's order: an entry joined to its line in a list of children is
    # read where the entry is printed, not where the merge left it.
    printed = book_numbers.as_printed(rows, _extracted(dir_name), remap)
    pairs = list(book_numbers.printed_twice(printed))
    taken = {pid for p in pairs for pid in (p.a, p.b)}
    under = book_numbers.numbered_under(printed, taken=taken)
    pairs += under
    taken |= {pid for p in under for pid in (p.a, p.b)}
    pairs += book_numbers.over_the_page(printed, texts, taken=taken)
    pairs += to_check.same_name_nearby(built.individuals, shape.piece_of(built.individuals, built.families),
                                       taken={frozenset({p.a, p.b}) for p in pairs})
    kept = only_mentioned.kept_by_role_filter(_role_audit(dir_name), remap)
    mentions = only_mentioned.mentions(rows, texts, kept=kept)

    found = to_check.build_items(pairs=pairs, mentions=mentions, individuals=built.individuals,
                                 families=built.families)
    if reasons is not None:
        # `build_items` gives one question per pair first, in the pairs' order, then the mentions'.
        reasons.update({item.key: pair.why for item, pair in zip(found, pairs, strict=False)})
    items = to_check.ordered(found)
    to_check.write(dir_name, items)
    current.save_draft(dir_name, rows)
    current.write_rows(dir_name, rows)
    current.write_counts(dir_name, built)
    return items
