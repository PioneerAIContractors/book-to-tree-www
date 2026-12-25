"""The Postgres CustomerStore, on the workbench's own database (D3).

The schema is ``app/backend/sql/0001_workbench_core.sql``; ``COLUMNS`` names every column written here, and a
test holds the two together.
"""

from __future__ import annotations

import atexit
import uuid
from collections.abc import Sequence
from datetime import datetime

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

from book2tree_app.core.history import Change
from book2tree_app.model import OWNER, TEAM, CustomerBook, Message
from book2tree_app.settings import CustomerEnvironmentError

COLUMNS: dict[str, tuple[str, ...]] = {
    "customer_books": ("uid", "dir_name", "title", "pages", "link_hash", "team_link_hash", "created_at", "edits",
                       "built_seq", "built_edits", "build_error"),
    "customer_sessions": ("token_hash", "book_uid", "author", "created_at", "expires_at"),
    "customer_changes": ("book_uid", "seq", "author", "kind", "params", "label", "page", "item", "made",
                         "created_at", "undone_at", "failed"),
    "customer_messages": ("id", "book_uid", "person", "page", "text", "created_at", "answered_at", "note"),
    "customer_attempts": ("kind", "key", "at"),
}

_BOOK = ", ".join(COLUMNS["customer_books"])
_CHANGE = ", ".join(c for c in COLUMNS["customer_changes"] if c != "book_uid")
_MESSAGE = ", ".join(COLUMNS["customer_messages"])


def assert_customer_database(table_names: set[str]) -> None:
    """Refuse the console's database, and a database the workbench schema was never applied to."""
    if "books" in table_names or "user_sessions" in table_names:
        raise CustomerEnvironmentError(
            "CUSTOMER_DATABASE_URL points at the console's database; the workbench needs its own.")
    if "customer_books" not in table_names:
        raise CustomerEnvironmentError(
            "The workbench schema is missing; run app/py -m book2tree_app.db_init.")


def _book(r: dict) -> CustomerBook:
    return CustomerBook(**{c: r[c] for c in COLUMNS["customer_books"]})


def _change(r: dict) -> Change:
    return Change(seq=r["seq"], author=r["author"], kind=r["kind"], params=r["params"], label=r["label"],
                  page=r["page"], item=r["item"], made=tuple(r["made"] or ()), created_at=r["created_at"],
                  undone_at=r["undone_at"], failed=r["failed"])


def _message(r: dict) -> Message:
    return Message(**{c: r[c] for c in COLUMNS["customer_messages"]})


class PgCustomerStore:
    def __init__(self, url: str, *, min_size: int = 1, max_size: int = 4) -> None:
        self._pool = ConnectionPool(conninfo=url, min_size=min_size, max_size=max_size, open=True,
                                    check=ConnectionPool.check_connection, name="customer",
                                    kwargs={"row_factory": dict_row})
        atexit.register(self.close)

    def close(self) -> None:
        self._pool.close()

    def _all(self, sql: str, args: Sequence = ()) -> list[dict]:
        with self._pool.connection() as conn:
            return conn.execute(sql, args).fetchall()

    def _one(self, sql: str, args: Sequence = ()) -> dict | None:
        with self._pool.connection() as conn:
            return conn.execute(sql, args).fetchone()

    def _run(self, sql: str, args: Sequence = ()) -> None:
        with self._pool.connection() as conn:
            conn.execute(sql, args)

    def table_names(self) -> set[str]:
        return {r["table_name"] for r in self._all(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = current_schema()")}

    # books -----------------------------------------------------------------------------
    def add_book(self, book: CustomerBook) -> None:
        cols = COLUMNS["customer_books"]
        self._run(f"INSERT INTO customer_books ({_BOOK}) VALUES ({', '.join(['%s'] * len(cols))})",
                  [getattr(book, c) for c in cols])

    def book_by_uid(self, uid: str) -> CustomerBook | None:
        r = self._one(f"SELECT {_BOOK} FROM customer_books WHERE uid = %s", [uid])
        return _book(r) if r else None

    def book_by_dir(self, dir_name: str) -> CustomerBook | None:
        r = self._one(f"SELECT {_BOOK} FROM customer_books WHERE dir_name = %s", [dir_name])
        return _book(r) if r else None

    def book_by_link(self, link_hash: str) -> tuple[CustomerBook, str] | None:
        r = self._one(f"SELECT {_BOOK} FROM customer_books WHERE link_hash = %s OR team_link_hash = %s",
                      [link_hash, link_hash])
        if r is None:
            return None
        return _book(r), (OWNER if r["link_hash"] == link_hash else TEAM)

    def books(self) -> list[CustomerBook]:
        return [_book(r) for r in self._all(f"SELECT {_BOOK} FROM customer_books ORDER BY created_at DESC")]

    def replace_link(self, uid: str, link_hash: str, *, author: str) -> None:
        column = "link_hash" if author == OWNER else "team_link_hash"
        with self._pool.connection() as conn, conn.transaction():
            conn.execute(f"UPDATE customer_books SET {column} = %s WHERE uid = %s", [link_hash, uid])
            conn.execute("DELETE FROM customer_sessions WHERE book_uid = %s AND author = %s", [uid, author])

    def remove_book(self, uid: str) -> None:
        self._run("DELETE FROM customer_books WHERE uid = %s", [uid])

    # sessions --------------------------------------------------------------------------
    def put_session(self, token_hash: str, uid: str, author: str, expires_at: datetime) -> None:
        self._run("INSERT INTO customer_sessions (token_hash, book_uid, author, created_at, expires_at) "
                  "VALUES (%s, %s, %s, now(), %s)", [token_hash, uid, author, expires_at])

    def session_of(self, token_hash: str, now: datetime) -> tuple[CustomerBook, str] | None:
        r = self._one(f"SELECT s.author AS session_author, {', '.join('b.' + c for c in COLUMNS['customer_books'])} "
                      "FROM customer_sessions s JOIN customer_books b ON b.uid = s.book_uid "
                      "WHERE s.token_hash = %s AND s.expires_at > %s", [token_hash, now])
        return (_book(r), r["session_author"]) if r else None

    def delete_session(self, token_hash: str) -> None:
        self._run("DELETE FROM customer_sessions WHERE token_hash = %s", [token_hash])

    # attempts --------------------------------------------------------------------------
    def add_attempt(self, kind: str, key: str, now: datetime) -> None:
        self._run("INSERT INTO customer_attempts (kind, key, at) VALUES (%s, %s, %s)", [kind, key, now])

    def count_attempts(self, kind: str, key: str, since: datetime) -> int:
        r = self._one("SELECT count(*) AS n FROM customer_attempts WHERE kind = %s AND key = %s AND at >= %s",
                      [kind, key, since])
        return int(r["n"])

    # the history -----------------------------------------------------------------------
    def add_change(self, uid: str, *, author: str, kind: str, params: dict, label: str, page: str, item: str,
                   now: datetime) -> Change:
        with self._pool.connection() as conn, conn.transaction():
            conn.execute("SELECT uid FROM customer_books WHERE uid = %s FOR UPDATE", [uid])
            seq = conn.execute("SELECT coalesce(max(seq), 0) + 1 AS seq FROM customer_changes WHERE book_uid = %s",
                               [uid]).fetchone()["seq"]
            r = conn.execute(
                f"INSERT INTO customer_changes (book_uid, seq, author, kind, params, label, page, item, created_at) "
                f"VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING {_CHANGE}",
                [uid, seq, author, kind, Jsonb(params), label, page, item, now]).fetchone()
            conn.execute("UPDATE customer_books SET edits = edits + 1 WHERE uid = %s", [uid])
            return _change(r)

    def changes(self, uid: str) -> list[Change]:
        return [_change(r) for r in self._all(
            f"SELECT {_CHANGE} FROM customer_changes WHERE book_uid = %s ORDER BY seq", [uid])]

    def undo_changes(self, uid: str, seqs: Sequence[int], now: datetime) -> list[int]:
        with self._pool.connection() as conn, conn.transaction():
            rows = conn.execute(
                "UPDATE customer_changes SET undone_at = %s WHERE book_uid = %s AND seq = ANY(%s) "
                "AND undone_at IS NULL RETURNING seq", [now, uid, list(seqs)]).fetchall()
            conn.execute("UPDATE customer_books SET edits = edits + 1 WHERE uid = %s", [uid])
            return sorted(r["seq"] for r in rows)

    def fail_changes(self, uid: str, seqs: Sequence[int], reason: str) -> None:
        with self._pool.connection() as conn, conn.transaction():
            conn.execute("UPDATE customer_changes SET failed = %s WHERE book_uid = %s AND seq = ANY(%s)",
                         [reason, uid, list(seqs)])
            conn.execute("UPDATE customer_books SET edits = edits + 1 WHERE uid = %s", [uid])

    def set_made(self, uid: str, seq: int, made: tuple[str, ...]) -> None:
        self._run("UPDATE customer_changes SET made = %s WHERE book_uid = %s AND seq = %s", [list(made), uid, seq])

    def set_built(self, uid: str, built_seq: int, built_edits: int, error: str) -> None:
        self._run("UPDATE customer_books SET built_seq = %s, built_edits = %s, build_error = %s WHERE uid = %s",
                  [built_seq, built_edits, error, uid])

    def books_behind(self) -> list[str]:
        return [r["uid"] for r in self._all("SELECT uid FROM customer_books WHERE built_edits < edits")]

    # messages --------------------------------------------------------------------------
    def add_message(self, uid: str, *, person: str, page: str, text: str, now: datetime) -> Message:
        r = self._one(f"INSERT INTO customer_messages (id, book_uid, person, page, text, created_at) "
                      f"VALUES (%s, %s, %s, %s, %s, %s) RETURNING {_MESSAGE}",
                      [uuid.uuid4().hex, uid, person, page, text, now])
        return _message(r)

    def messages(self, uid: str | None = None, *, open_only: bool = False) -> list[Message]:
        where, args = [], []
        if uid is not None:
            where.append("book_uid = %s")
            args.append(uid)
        if open_only:
            where.append("answered_at IS NULL")
        clause = f"WHERE {' AND '.join(where)} " if where else ""
        return [_message(r) for r in self._all(
            f"SELECT {_MESSAGE} FROM customer_messages {clause}ORDER BY created_at DESC", args)]

    def count_messages(self, uid: str, since: datetime) -> int:
        r = self._one("SELECT count(*) AS n FROM customer_messages WHERE book_uid = %s AND created_at >= %s",
                      [uid, since])
        return int(r["n"])

    def answer_message(self, message_id: str, note: str, now: datetime) -> Message | None:
        r = self._one(f"UPDATE customer_messages SET answered_at = %s, note = %s WHERE id = %s RETURNING {_MESSAGE}",
                      [now, note, message_id])
        return _message(r) if r else None
