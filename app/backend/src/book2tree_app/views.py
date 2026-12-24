"""What the workbench sends about a book: never its directory name or a link hash (D8)."""

from __future__ import annotations

from book2tree_app.core import current
from book2tree_app.model import CustomerBook


def book_json(book: CustomerBook) -> dict:
    counts = current.counts(book.dir_name) or {}
    return {"uid": book.uid, "title": book.title, "pages": book.pages, "createdAt": book.created_at.isoformat(),
            "people": counts.get("people")}
