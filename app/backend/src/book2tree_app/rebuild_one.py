"""Rebuild one workbench book's tree from its history (D20, D21), in a child process:

``python -m book2tree_app.rebuild_one --uid <uid>``, run from ``backend/`` by ``builds.run_child``.
It compiles every line in force onto the draft overlay, writes the book's ``review-overlay.json``
(the only writer of a customer book's overlay), builds the tree with no model, stores it, and
records what each join, split and move made. Exit 0 when built, 2 when anything raised, with
``"<type>: <message>"`` on stderr.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone

from book_to_tree import config, storage
from book_to_tree.export import gedcom
from book_to_tree.review import overlay, tree_build

from book2tree_app.core import current
from book2tree_app.core.compile import compile_overlay
from book2tree_app.core.history import active, is_added
from book2tree_app.settings import assert_customer_environment, load_settings
from book2tree_app.store import open_store

_GROUPING_KINDS = ("join", "split", "move_entry")


def _made(kind: str, params: dict, person) -> tuple[str, ...]:
    """The ids a join, split or move left its people under, read from the grouping now."""
    if kind == "join":
        keep = params.get("keep", "")
        if is_added(keep):
            keep = next((p for p in params.get("people", ()) if not is_added(p)), keep)
        return (person(keep),)
    if kind == "split":
        return tuple(person(e) for e in params.get("apart", ()))
    return (person(params["entries"][0]),) if params.get("entries") else ()


def rebuild(uid: str, *, store, now: datetime) -> int:
    book = store.book_by_uid(uid)
    if book is None:
        raise LookupError(f"no workbench book {uid}")
    edits_at_start = book.edits
    changes = store.changes(uid)
    ext = config.EXTRACTED_DIR / book.dir_name
    rows = {r["id"]: r for r in current.read_rows(book.dir_name)}
    rows.update({r["id"]: r for r in current.draft_rows(book.dir_name)})
    header, _ = storage.read_rows(overlay.people_csv(ext))
    ov = compile_overlay(current.draft_overlay(book.dir_name), changes, remap=current.draft_remap(book.dir_name),
                         rows=rows, header=header, now=now)
    overlay.save(overlay.overlay_path(ext), ov)
    with gedcom.without_a_model():
        built = tree_build.build(ext)
    tree_build.store(ext, built)
    current.write_rows(book.dir_name, built.rows)
    current.write_counts(book.dir_name, built)
    lines = active(changes)
    remap = None
    for line in lines:
        if line.kind in _GROUPING_KINDS and not line.made:
            remap = overlay.effective_remap(ext) if remap is None else remap
            store.set_made(uid, line.seq, _made(line.kind, line.params, lambda rid: remap.get(rid, rid)))
    store.set_built(uid, max((c.seq for c in lines), default=0), edits_at_start, "")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--uid", required=True)
    args = parser.parse_args(argv)
    try:
        assert_customer_environment(bucket=config.S3_BUCKET, backend=config.STORAGE_BACKEND,
                                    console_db_url=config.database_url(), dotenv_path=config.DOTENV_PATH)
        return rebuild(args.uid, store=open_store(load_settings()), now=datetime.now(timezone.utc))
    except Exception as e:  # noqa: BLE001 - the parent reads the one line and marks the lines failed
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
