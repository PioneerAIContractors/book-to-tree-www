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
