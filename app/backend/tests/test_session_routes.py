"""Opening a book from its link, the session cookie, and closing it (Task 1d)."""

from __future__ import annotations

from book2tree_app.links import new_link
from tests.books import UID, H, make_book, open_with


def test_writes_need_the_header(client):
    r = client.post("/api/open", json={"key": "x"})
    assert r.status_code == 403 and r.json() == {"detail": "Missing X-Book2tree header."}


def test_no_session_reads_as_open_from_the_link(client):
    r = client.get("/api/me")
    assert r.status_code == 401 and r.json() == {"detail": "Open your book from its link."}


def test_open_round_trip(client, app_store):
    open_with(client, app_store)
    r = client.get("/api/me")
    assert r.status_code == 200 and r.json() == {"uid": UID, "title": "The Fenwick Family History", "team": False}
    assert client.post("/api/close", headers=H).status_code == 204
    assert client.get("/api/me").status_code == 401


def test_the_cookie_is_http_only(client, app_store):
    key, h = new_link()
    app_store.add_book(make_book(link_hash=h))
    r = client.post("/api/open", json={"key": key}, headers=H)
    cookie = r.headers["set-cookie"].lower()
    assert "b2t_session=" in cookie and "httponly" in cookie and "samesite=lax" in cookie
    assert "max-age=2592000" in cookie


def test_the_team_link_says_team(client, app_store):
    open_with(client, app_store, author="team")
    assert client.get("/api/me").json()["team"] is True


def test_a_wrong_key_is_400_in_plain_words(client, app_store):
    app_store.add_book(make_book())
    r = client.post("/api/open", json={"key": "nope"}, headers=H)
    assert r.status_code == 400 and r.json() == {"detail": "This link does not open a book. Ask for a new one."}


def test_a_removed_book_closes_its_session(client, app_store):
    open_with(client, app_store)
    app_store.remove_book(UID)
    r = client.get("/api/me")
    assert r.status_code == 401 and r.json() == {"detail": "Open your book from its link."}


def test_owned_book_refuses_another_uid():
    import pytest
    from fastapi import HTTPException

    from book2tree_app.deps import owned_book
    from book2tree_app.links import Session

    s = Session(book=make_book(), author="owner")
    assert owned_book(s, UID).uid == UID
    with pytest.raises(HTTPException) as e:
        owned_book(s, "0" * 32)
    assert e.value.status_code == 404 and e.value.detail == "No such book."
