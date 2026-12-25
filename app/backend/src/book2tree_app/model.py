"""The workbench's records: a customer book and a Tell us message (D31)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

OWNER, TEAM = "owner", "team"

#: Tell us: the longest message, and how many a book may send in 24 hours (D31).
MESSAGE_MAX_CHARS = 2000
MESSAGES_PER_DAY = 20


@dataclass(frozen=True)
class CustomerBook:
    uid: str
    dir_name: str
    title: str
    pages: int
    link_hash: str
    team_link_hash: str
    created_at: datetime
    edits: int = 0
    built_seq: int = 0
    built_edits: int = 0
    build_error: str = ""


@dataclass(frozen=True)
class Message:
    id: str
    book_uid: str
    person: str
    page: str
    text: str
    created_at: datetime
    answered_at: datetime | None
    note: str
