"""The workbench's history: every change, the owner's or our team's, as one line (D20)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Change:
    """One line of a book's history, as the store keeps it."""

    seq: int
    author: str
    kind: str
    params: dict
    label: str
    page: str
    item: str
    made: tuple[str, ...]
    created_at: datetime
    undone_at: datetime | None
    failed: str
