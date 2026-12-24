"""The build queue: one build at a time, coalesced per book, failures marked — Task 3b (D21)."""

from __future__ import annotations

import logging
import sys
import threading
from datetime import datetime

from book2tree_app import builds
from book2tree_app.builds import CHILD_TIMEOUT_S, BuildQueue, run_child
from tests.books import NOW_ISO, UID, make_book

NOW = datetime.fromisoformat(NOW_ISO)


def add(store, n=1):
    for _ in range(n):
        store.add_change(UID, author="owner", kind="answer", params={"answer": "keep"}, label="", page="",
                         item="", now=NOW)


def latest_seq(store, uid):
    lines = store.changes(uid)
    return lines[-1].seq if lines else 0


def test_changes_during_a_build_are_all_built(store, settings):
    store.add_book(make_book())
    gate, started, seen = threading.Event(), threading.Event(), []

    def run(uid):
        seen.append(latest_seq(store, uid))
        started.set()
        gate.wait()
        return True, ""

    q = BuildQueue(store, settings, run=run)
    q.start()
    add(store)
    q.request(UID)
    assert started.wait(5)
    assert q.state(store.book_by_uid(UID))["building"] is True
    add(store, 2)
    q.request(UID)
    q.request(UID)
    gate.set()
    q.drain(5)
    assert seen == [1, 3]  # one build, then one more with both
    assert q.state(store.book_by_uid(UID)) == {"building": False, "builtThrough": 0, "latest": 3, "error": ""}


def test_a_failed_build_keeps_the_tree_and_marks_the_lines(store, settings, caplog):
    store.add_book(make_book())
    add(store, 2)
    answers = iter([(False, "ValueError: boom"), (True, "")])
    calls = []

    def run(uid):
        calls.append([c.seq for c in store.changes(uid) if not c.failed])
        return next(answers)

    q = BuildQueue(store, settings, run=run)
    with caplog.at_level(logging.ERROR, logger=builds.__name__):
        q.start()  # the book is behind, so start() queues it
        q.drain(5)
    assert calls == [[1, 2], []]  # the second build runs without them
    assert [c.failed for c in store.changes(UID)] == ["This change could not be made."] * 2
    errors = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert len(errors) == 1 and UID in errors[0].getMessage() and "boom" in errors[0].getMessage()


def test_a_failure_with_nothing_new_does_not_loop(store, settings):
    store.add_book(make_book())
    add(store, 2)
    store.set_built(UID, 2, 2, "")
    calls = []

    def run(uid):
        calls.append(uid)
        return False, "OSError: disk"

    q = BuildQueue(store, settings, run=run)
    q.start()
    q.request(UID)
    q.drain(5)
    assert calls == [UID]
    book = store.book_by_uid(UID)
    assert (book.built_seq, book.built_edits, book.build_error) == (2, 2, "OSError: disk")
    assert [c.failed for c in store.changes(UID)] == ["", ""]


def test_start_requeues_books_behind(store, settings):
    store.add_book(make_book())
    store.add_book(make_book(uid="b" * 32, dir_name="Other", link_hash="o2", team_link_hash="t2"))
    add(store)
    calls = []
    q = BuildQueue(store, settings, run=lambda uid: (calls.append(uid), (True, ""))[1])
    q.start()
    q.drain(5)
    assert calls == [UID]


def test_run_child_runs_the_rebuild_module(monkeypatch):
    seen = {}

    class Done:
        returncode, stdout, stderr = 2, "", "Traceback ...\nValueError: no rows\n"

    def fake(cmd, **kw):
        seen.update(cmd=cmd, **kw)
        return Done()

    monkeypatch.setattr(builds.subprocess, "run", fake)
    assert run_child(UID) == (False, "ValueError: no rows")
    assert seen["cmd"] == [sys.executable, "-m", "book2tree_app.rebuild_one", "--uid", UID]
    assert seen["timeout"] == CHILD_TIMEOUT_S == 900
    assert "cwd" not in seen  # the module is found through the installed package, from any directory
    Done.returncode = 0
    assert run_child(UID) == (True, "")


def test_run_child_reports_a_timeout(monkeypatch):
    def fake(cmd, **kw):
        raise builds.subprocess.TimeoutExpired(cmd, kw["timeout"])

    monkeypatch.setattr(builds.subprocess, "run", fake)
    assert run_child(UID) == (False, "The build took longer than 900 seconds.")


def test_a_line_that_changes_nothing_leaves_a_current_book_current(store, settings):
    """`not_same` and `answer` move ``edits`` with no build; a book built through the line before must not read
    as behind for ever (the screens would say "Updating your tree…" and poll without end)."""
    store.add_book(make_book())
    calls = []
    q = BuildQueue(store, settings, run=lambda uid: (calls.append(uid), (True, ""))[1])
    add(store)
    q.unchanged(UID)
    assert calls == []
    assert q.state(store.book_by_uid(UID)) == {"building": False, "builtThrough": 1, "latest": 1, "error": ""}


def test_a_line_that_changes_nothing_during_a_build_gets_one_more(store, settings):
    store.add_book(make_book())
    gate, started, seen = threading.Event(), threading.Event(), []

    def run(uid):
        seen.append(latest_seq(store, uid))
        started.set()
        gate.wait()
        return True, ""

    q = BuildQueue(store, settings, run=run)
    q.start()
    add(store)
    q.request(UID)
    assert started.wait(5)
    add(store)
    q.unchanged(UID)
    gate.set()
    q.drain(5)
    assert seen == [1, 2]


def test_a_line_that_changes_nothing_on_a_book_behind_asks_for_a_build(store, settings):
    store.add_book(make_book())
    q = BuildQueue(store, settings, run=lambda uid: (True, ""))
    add(store, 2)
    q.unchanged(UID)
    assert q.state(store.book_by_uid(UID))["building"] is True


def test_the_real_child_starts_from_any_directory(tmp_path, monkeypatch):
    """No stub: the child is found through the installed package. A book the memory store does not hold is a
    failed build naming the error, not a missing module."""
    monkeypatch.chdir(tmp_path)
    ok, err = run_child("0" * 32)
    assert ok is False and err and "No module named" not in err
