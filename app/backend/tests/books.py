"""A made-up workbench book the tests share. No test names a real book or person (D37)."""

from __future__ import annotations

from datetime import datetime

from book2tree_app.model import CustomerBook

UID = "a" * 32
NOW_ISO = "2026-12-24T10:00:00+00:00"


def make_book(**over) -> CustomerBook:
    """A book row; the link hashes default to distinct placeholders."""
    base = dict(uid=UID, dir_name="Fenwick_Record", title="The Fenwick Family Record", pages=120,
                link_hash="owner-hash", team_link_hash="team-hash", created_at=datetime.fromisoformat(NOW_ISO))
    base.update(over)
    return CustomerBook(**base)
