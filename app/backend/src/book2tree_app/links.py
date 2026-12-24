"""Private links, the team link and sessions (D8, D32).

A link carries a key in its fragment (``/open#<key>``); the store keeps only the key's SHA-256. Opening a link
starts a session for that one book, for the link's author: the owner for the owner's link, our team for the
team link.
"""

from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from book2tree_app.model import CustomerBook

OPENS_PER_IP_PER_HOUR = 20


class LinkRefused(ValueError):
    def __init__(self, detail: str) -> None:
        super().__init__(detail)
        self.detail = detail


@dataclass(frozen=True)
class Session:
    book: CustomerBook
    author: str


def _hash(secret: str) -> str:
    return hashlib.sha256(secret.encode()).hexdigest()


def new_link() -> tuple[str, str]:
    """A fresh key and its SHA-256 hex. Only the hash is stored."""
    key = secrets.token_urlsafe(32)
    return key, _hash(key)


def link_url(settings, key: str) -> str:
    return f"{settings.app_origin}/open#{key}"


def open_book(store, settings, key: str, *, ip: str, now: datetime) -> tuple[Session, str]:
    """Open the book a key belongs to, as its author. Every call counts as a try for ``ip``."""
    tries = store.count_attempts("open", ip, now - timedelta(hours=1))
    store.add_attempt("open", ip, now)
    if tries >= OPENS_PER_IP_PER_HOUR:
        raise LinkRefused("Too many tries. Wait an hour and open the link again.")
    found = store.book_by_link(_hash(key)) if key else None
    if found is None:
        raise LinkRefused("This link does not open a book. Ask for a new one.")
    book, author = found
    token = secrets.token_urlsafe(32)
    store.put_session(_hash(token), book.uid, author, now + timedelta(days=settings.session_days))
    return Session(book=book, author=author), token


def session_for(store, token: str, now: datetime) -> Session | None:
    if not token:
        return None
    found = store.session_of(_hash(token), now)
    return Session(book=found[0], author=found[1]) if found else None


def end_session(store, token: str) -> None:
    if token:
        store.delete_session(_hash(token))
