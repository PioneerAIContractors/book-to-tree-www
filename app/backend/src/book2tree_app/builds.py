"""The build queue (D21): one build at a time, in a child process, coalesced per book. On the memory store,
which a child cannot see, the build runs in the queue's own thread instead (:func:`in_process`).

A change, an undo or a failed line moves the book's ``edits``; the API then asks for a build, or, for a line
that changes nothing in the tree, marks the book built through it (:meth:`BuildQueue.unchanged`).
Requests for a book already waiting add nothing, and a request during its build gives exactly
one more build after it. A failed build keeps the previous tree: the lines after the last build
are marked failed, logged at ERROR with the book, and the book is built again without them.
"""

from __future__ import annotations

import logging
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from datetime import datetime, timezone

from book2tree_app.core.history import active
from book2tree_app.model import CustomerBook

log = logging.getLogger(__name__)

#: The slowest measured tree-review build is 272.5 s.
CHILD_TIMEOUT_S = 900
FAILED_LINE = "This change could not be made."


def run_child(uid: str) -> tuple[bool, str]:
    """Runs `book2tree_app.rebuild_one` for one book with the API's own interpreter; `(built, the error's last
    line)`. The child inherits the environment, the app's settings and its switch that keeps the pipeline from
    loading a .env included (D4)."""
    try:
        proc = subprocess.run([sys.executable, "-m", "book2tree_app.rebuild_one", "--uid", uid],
                              capture_output=True, text=True, timeout=CHILD_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return False, f"The build took longer than {CHILD_TIMEOUT_S} seconds."
    if proc.returncode == 0:
        return True, ""
    lines = [line for line in (proc.stderr or "").splitlines() if line.strip()]
    return False, lines[-1].strip() if lines else f"exit {proc.returncode}"


def in_process(store) -> Callable[[str], tuple[bool, str]]:
    """Builds in the API's own process, for the memory store: its books live in this process only, so a child
    would find none (a laptop run; the customer app uses Postgres and `run_child`)."""
    from book2tree_app import rebuild_one

    def run(uid: str) -> tuple[bool, str]:
        try:
            rebuild_one.rebuild(uid, store=store, now=datetime.now(timezone.utc))
        except Exception as e:  # noqa: BLE001 - the queue marks the lines failed, as for a child's error
            return False, f"{type(e).__name__}: {e}"
        return True, ""

    return run


class BuildQueue:
    def __init__(self, store, settings, *, run: Callable[[str], tuple[bool, str]] | None = None):
        if run is None:
            run = in_process(store) if settings.store == "memory" else run_child
        self._store, self._settings, self._run = store, settings, run
        self._cond = threading.Condition()
        self._pending: list[str] = []
        self._building: str | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """One daemon thread; first every book whose last build is behind its changes."""
        for uid in self._store.books_behind():
            self.request(uid)
        self._thread = threading.Thread(target=self._loop, name="workbench-builds", daemon=True)
        self._thread.start()

    def request(self, uid: str) -> None:
        with self._cond:
            if uid not in self._pending:
                self._pending.append(uid)
            self._cond.notify_all()

    def unchanged(self, uid: str) -> None:
        """A line that changes nothing in the tree has moved ``edits``. A book built through the line before it
        is marked built through this one, with no build. Any other book is behind already (a build is waiting or
        running for an earlier line), so it gets one more, which takes this line in."""
        book = self._store.book_by_uid(uid)
        if book is None:
            return
        if book.built_edits == book.edits - 1:
            self._store.set_built(uid, book.built_seq, book.edits, book.build_error)
            return
        self.request(uid)

    def state(self, book: CustomerBook) -> dict:
        with self._cond:
            building = book.uid == self._building or book.uid in self._pending
        return {"building": building, "builtThrough": book.built_edits, "latest": book.edits,
                "error": book.build_error}

    def drain(self, timeout: float) -> None:
        deadline = time.monotonic() + timeout
        with self._cond:
            while self._pending or self._building:
                left = deadline - time.monotonic()
                if left <= 0:
                    return
                self._cond.wait(left)

    def _loop(self) -> None:
        while True:
            with self._cond:
                while not self._pending:
                    self._cond.wait()
                uid = self._pending.pop(0)
                self._building = uid
            try:
                self._build(uid)
            except Exception:  # noqa: BLE001 - logged; one book's failure must not stop every book's builds
                log.exception("workbench build of book %s could not be handled", uid)
            finally:
                with self._cond:
                    self._building = None
                    self._cond.notify_all()

    def _build(self, uid: str) -> None:
        ok, err = self._run(uid)
        if ok:
            return
        book = self._store.book_by_uid(uid)
        if book is None:
            return
        new = [c.seq for c in active(self._store.changes(uid)) if c.seq > book.built_seq]
        log.error("workbench build of book %s failed: %s", uid, err)
        if new:
            self._store.fail_changes(uid, new, FAILED_LINE)
            self.request(uid)
        else:
            self._store.set_built(uid, book.built_seq, book.edits, err)
