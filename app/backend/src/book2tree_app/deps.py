"""Who may open a book: the session cookie, the write header, and `owned_book` (D8).

`owned_book` is the one place that decides whether a session may open a book; the site's sign-in will replace
only it.
"""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import Depends, HTTPException, Request

from book2tree_app.links import Session, session_for
from book2tree_app.model import CustomerBook

COOKIE = "b2t_session"
WRITE_HEADER = "X-Book2tree"


def now() -> datetime:
    return datetime.now(UTC)


def require_session(request: Request) -> Session:
    session = session_for(request.app.state.store, request.cookies.get(COOKIE, ""), now())
    if session is None:
        raise HTTPException(status_code=401, detail="Open your book from its link.")
    return session


def require_write_header(request: Request) -> None:
    """Every non-GET request carries the header, which forces a CORS preflight and so stops cross-site writes."""
    if request.method != "GET" and request.headers.get(WRITE_HEADER) != "1":
        raise HTTPException(status_code=403, detail=f"Missing {WRITE_HEADER} header.")


def owned_book(session: Session, uid: str) -> CustomerBook:
    if uid != session.book.uid:
        raise HTTPException(status_code=404, detail="No such book.")
    return session.book


def book_of_session(uid: str, session: Session = Depends(require_session)) -> CustomerBook:
    """The book in the path, when it is the session's own (`owned_book`): a route's one book check."""
    return owned_book(session, uid)
