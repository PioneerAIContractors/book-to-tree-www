"""A made-up workbench book the tests share. No test names a real book or person (D37)."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from book2tree_app.model import CustomerBook

UID = "a" * 32
NOW_ISO = "2026-12-24T10:00:00+00:00"


def make_book(**over) -> CustomerBook:
    """A book row; the link hashes default to distinct placeholders."""
    base = dict(uid=UID, dir_name="Fenwick_History", title="The Fenwick Family History", pages=120,
                link_hash="owner-hash", team_link_hash="team-hash", created_at=datetime.fromisoformat(NOW_ISO))
    base.update(over)
    return CustomerBook(**base)


#: The header every write must carry (D8).
H = {"X-Book2tree": "1"}


def open_with(client, store, *, author: str = "owner", **book) -> CustomerBook:
    """Adds a book with fresh links and opens it with the owner's key, or the team's; returns the book."""
    from book2tree_app.links import new_link

    owner_key, oh = new_link()
    team_key, th = new_link()
    b = make_book(link_hash=oh, team_link_hash=th, **book)
    store.add_book(b)
    r = client.post("/api/open", json={"key": owner_key if author == "owner" else team_key}, headers=H)
    assert r.status_code == 200, r.text
    return b


#: The columns of a hand-made book's CSVs (Task 3a's round trips).
BOOK_HEADER = ["image", "id", "name", "sex", "father_id", "mother_id", "birth_date", "birth_place",
               "christening_date", "christening_place", "death_date", "death_place", "burial_date",
               "burial_place", "spouse_1_id", "marriage_1_date", "marriage_1_place", "spouse_2_id",
               "marriage_2_date", "marriage_2_place", "source_images", "notes"]


def rec(rid: str, name: str, **cells) -> dict:
    """A record on the page its id names (`236-1-GEN` is on page 236)."""
    r = dict.fromkeys(BOOK_HEADER, "")
    r.update(id=rid, name=name, image=rid.split("-")[0], source_images=rid.split("-")[0])
    r.update(cells)
    return r


def _csv_text(rows, header=None) -> str:
    import csv
    import io

    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header or BOOK_HEADER, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def make_merged_book(root: Path, records: list[dict], *, merged: list[dict] | None = None,
                     audit=(), name: str = "bk", header: list[str] | None = None) -> Path:
    """A book dir: its records, the merged CSV (the records themselves unless given) and, for each
    `(canonical, members)` in `audit`, the merge's record of that join: the shape of the pipeline's
    `tests/review/test_inferred_parent_cuts.py::make_book`."""
    from book_to_tree.dedup.pipeline import MERGE_AUDIT_FILENAME

    ext = root / name
    ext.mkdir(parents=True)
    (ext / "extracted.csv").write_text(_csv_text(records, header), encoding="utf-8")
    (ext / "extracted-merged.csv").write_text(_csv_text(records if merged is None else merged, header),
                                              encoding="utf-8")
    lines = ["canonical_id,name,size,merged_ids,pages"]
    lines += [f"{c},x,{len(ms)},{'|'.join(ms)}," for c, ms in audit]
    (ext / MERGE_AUDIT_FILENAME).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ext


def change(seq, kind, params, *, author="owner", made=(), item="", undone_at=None, failed="",
           label="", page=""):
    """A history line as the store keeps it."""
    from book2tree_app.core.history import Change

    return Change(seq=seq, author=author, kind=kind, params=params, label=label, page=page, item=item,
                  made=tuple(made), created_at=datetime.fromisoformat(NOW_ISO), undone_at=undone_at,
                  failed=failed)
