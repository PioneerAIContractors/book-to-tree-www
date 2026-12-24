"""Private links, the team link and sessions (Task 1c; D8, D32)."""

from __future__ import annotations

import hashlib
from datetime import timedelta

import pytest

from book2tree_app.links import (
    OPENS_PER_IP_PER_HOUR,
    LinkRefused,
    end_session,
    link_url,
    new_link,
    open_book,
    session_for,
)
from tests.books import UID, make_book


def test_new_link_keeps_only_the_hash():
    key, h = new_link()
    assert len(key) >= 40 and h == hashlib.sha256(key.encode()).hexdigest() and key not in h


def test_link_url_puts_the_key_in_the_fragment(settings):
    assert link_url(settings, "abc") == "http://localhost:5174/open#abc"


def test_a_link_opens_its_book_as_the_owner(store, settings, now):
    key, h = new_link()
    store.add_book(make_book(link_hash=h))
    session, token = open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert (session.book.uid, session.author) == (UID, "owner")
    assert session_for(store, token, now).book.uid == UID


def test_the_team_link_opens_the_same_book_as_the_team(store, settings, now):
    key, h = new_link()
    store.add_book(make_book(team_link_hash=h))
    session, _ = open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert (session.book.uid, session.author) == (UID, "team")


def test_replacing_one_link_ends_only_its_own_sessions(store, settings, now):
    owner_key, oh = new_link()
    team_key, th = new_link()
    store.add_book(make_book(link_hash=oh, team_link_hash=th))
    _, owner_token = open_book(store, settings, owner_key, ip="1.2.3.4", now=now)
    _, team_token = open_book(store, settings, team_key, ip="1.2.3.4", now=now)
    store.replace_link(UID, new_link()[1], author="owner")
    assert session_for(store, owner_token, now) is None and session_for(store, team_token, now) is not None
    with pytest.raises(LinkRefused):
        open_book(store, settings, owner_key, ip="1.2.3.4", now=now)


def test_a_wrong_key_is_refused_in_plain_words(store, settings, now):
    store.add_book(make_book())
    with pytest.raises(LinkRefused) as e:
        open_book(store, settings, "not-a-key", ip="1.2.3.4", now=now)
    assert e.value.detail == "This link does not open a book. Ask for a new one."


def test_the_21st_try_in_an_hour_is_refused(store, settings, now):
    key, h = new_link()
    store.add_book(make_book(link_hash=h))
    for _ in range(OPENS_PER_IP_PER_HOUR):
        with pytest.raises(LinkRefused):
            open_book(store, settings, "wrong", ip="1.2.3.4", now=now)
    with pytest.raises(LinkRefused) as e:
        open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert e.value.detail == "Too many tries. Wait an hour and open the link again."
    session, _ = open_book(store, settings, key, ip="1.2.3.4", now=now + timedelta(hours=1, minutes=1))
    assert session.book.uid == UID


def test_a_session_expires(store, settings, now):
    key, h = new_link()
    store.add_book(make_book(link_hash=h))
    _, token = open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert session_for(store, token, now + timedelta(days=29)) is not None
    assert session_for(store, token, now + timedelta(days=31)) is None


def test_end_session(store, settings, now):
    key, h = new_link()
    store.add_book(make_book(link_hash=h))
    _, token = open_book(store, settings, key, ip="1.2.3.4", now=now)
    end_session(store, token)
    assert session_for(store, token, now) is None


def test_the_token_is_stored_only_as_its_hash(store, settings, now):
    key, h = new_link()
    store.add_book(make_book(link_hash=h))
    _, token = open_book(store, settings, key, ip="1.2.3.4", now=now)
    assert store.session_of(token, now) is None
    assert store.session_of(hashlib.sha256(token.encode()).hexdigest(), now) is not None
