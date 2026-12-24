"""The in-memory CustomerStore: tests and local development. One lock guards every table."""

from __future__ import annotations

import copy
import threading
import uuid
from collections.abc import Sequence
from dataclasses import replace
from datetime import datetime

from book2tree_app.core.history import Change
from book2tree_app.model import OWNER, TEAM, CustomerBook, Message


class MemoryCustomerStore:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._books: dict[str, CustomerBook] = {}
        self._sessions: dict[str, tuple[str, str, datetime]] = {}   # token hash → (uid, author, expires)
        self._attempts: list[tuple[str, str, datetime]] = []
        self._changes: dict[str, list[Change]] = {}
        self._messages: dict[str, Message] = {}

    # books -----------------------------------------------------------------------------
    def add_book(self, book: CustomerBook) -> None:
        with self._lock:
            if book.uid in self._books or any(b.dir_name == book.dir_name for b in self._books.values()):
                raise ValueError(f"book {book.uid} or {book.dir_name} already exists")
            self._books[book.uid] = book
            self._changes[book.uid] = []

    def book_by_uid(self, uid: str) -> CustomerBook | None:
        with self._lock:
            return self._books.get(uid)

    def book_by_dir(self, dir_name: str) -> CustomerBook | None:
        with self._lock:
            return next((b for b in self._books.values() if b.dir_name == dir_name), None)

    def book_by_link(self, link_hash: str) -> tuple[CustomerBook, str] | None:
        with self._lock:
            for b in self._books.values():
                if b.link_hash == link_hash:
                    return b, OWNER
                if b.team_link_hash == link_hash:
                    return b, TEAM
            return None

    def books(self) -> list[CustomerBook]:
        with self._lock:
            return sorted(self._books.values(), key=lambda b: b.created_at, reverse=True)

    def replace_link(self, uid: str, link_hash: str, *, author: str) -> None:
        with self._lock:
            b = self._books[uid]
            self._books[uid] = replace(b, link_hash=link_hash) if author == OWNER else replace(
                b, team_link_hash=link_hash)
            for h, (book_uid, a, _) in list(self._sessions.items()):
                if book_uid == uid and a == author:
                    del self._sessions[h]

    def remove_book(self, uid: str) -> None:
        with self._lock:
            self._books.pop(uid, None)
            self._changes.pop(uid, None)
            self._sessions = {h: s for h, s in self._sessions.items() if s[0] != uid}
            self._messages = {i: m for i, m in self._messages.items() if m.book_uid != uid}

    # sessions --------------------------------------------------------------------------
    def put_session(self, token_hash: str, uid: str, author: str, expires_at: datetime) -> None:
        with self._lock:
            self._sessions[token_hash] = (uid, author, expires_at)

    def session_of(self, token_hash: str, now: datetime) -> tuple[CustomerBook, str] | None:
        with self._lock:
            s = self._sessions.get(token_hash)
            if s is None or s[2] <= now or s[0] not in self._books:
                return None
            return self._books[s[0]], s[1]

    def delete_session(self, token_hash: str) -> None:
        with self._lock:
            self._sessions.pop(token_hash, None)

    # attempts --------------------------------------------------------------------------
    def add_attempt(self, kind: str, key: str, now: datetime) -> None:
        with self._lock:
            self._attempts.append((kind, key, now))

    def count_attempts(self, kind: str, key: str, since: datetime) -> int:
        with self._lock:
            return sum(1 for k, v, at in self._attempts if k == kind and v == key and at >= since)

    # the history -----------------------------------------------------------------------
    def _bump(self, uid: str) -> None:
        b = self._books[uid]
        self._books[uid] = replace(b, edits=b.edits + 1)

    def add_change(self, uid: str, *, author: str, kind: str, params: dict, label: str, page: str, item: str,
                   now: datetime) -> Change:
        with self._lock:
            lines = self._changes[uid]
            seq = (lines[-1].seq if lines else 0) + 1
            c = Change(seq=seq, author=author, kind=kind, params=copy.deepcopy(params), label=label, page=page,
                       item=item, made=(), created_at=now, undone_at=None, failed="")
            lines.append(c)
            self._bump(uid)
            return c

    def changes(self, uid: str) -> list[Change]:
        with self._lock:
            return [replace(c, params=copy.deepcopy(c.params)) for c in self._changes.get(uid, [])]

    def _edit(self, uid: str, seqs: Sequence[int], **fields) -> list[int]:
        done = []
        lines = self._changes[uid]
        for i, c in enumerate(lines):
            if c.seq in seqs:
                lines[i] = replace(c, **fields)
                done.append(c.seq)
        return done

    def undo_changes(self, uid: str, seqs: Sequence[int], now: datetime) -> list[int]:
        with self._lock:
            open_ = [c.seq for c in self._changes[uid] if c.seq in seqs and c.undone_at is None]
            done = self._edit(uid, open_, undone_at=now)
            self._bump(uid)
            return done

    def fail_changes(self, uid: str, seqs: Sequence[int], reason: str) -> None:
        with self._lock:
            self._edit(uid, list(seqs), failed=reason)
            self._bump(uid)

    def set_made(self, uid: str, seq: int, made: tuple[str, ...]) -> None:
        with self._lock:
            self._edit(uid, [seq], made=tuple(made))

    def set_built(self, uid: str, built_seq: int, built_edits: int, error: str) -> None:
        with self._lock:
            b = self._books[uid]
            self._books[uid] = replace(b, built_seq=built_seq, built_edits=built_edits, build_error=error)

    def books_behind(self) -> list[str]:
        with self._lock:
            return [b.uid for b in self._books.values() if b.built_edits < b.edits]

    # messages --------------------------------------------------------------------------
    def add_message(self, uid: str, *, person: str, page: str, text: str, now: datetime) -> Message:
        with self._lock:
            m = Message(id=uuid.uuid4().hex, book_uid=uid, person=person, page=page, text=text, created_at=now,
                        answered_at=None, note="")
            self._messages[m.id] = m
            return m

    def messages(self, uid: str | None = None, *, open_only: bool = False) -> list[Message]:
        with self._lock:
            out = [m for m in self._messages.values()
                   if (uid is None or m.book_uid == uid) and not (open_only and m.answered_at)]
            return sorted(out, key=lambda m: m.created_at, reverse=True)

    def count_messages(self, uid: str, since: datetime) -> int:
        with self._lock:
            return sum(1 for m in self._messages.values() if m.book_uid == uid and m.created_at >= since)

    def answer_message(self, message_id: str, note: str, now: datetime) -> Message | None:
        with self._lock:
            m = self._messages.get(message_id)
            if m is None:
                return None
            self._messages[message_id] = replace(m, answered_at=now, note=note)
            return self._messages[message_id]
