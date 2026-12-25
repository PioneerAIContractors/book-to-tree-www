"""`book2tree_app.dev_serve` opens every local book on a laptop, and refuses anything else (F7; app/README.md,
"Running it locally")."""

from __future__ import annotations

import dataclasses
import shutil

import pytest
from book_to_tree import config

from book2tree_app import dev_serve
from book2tree_app.core import current
from book2tree_app.store_memory import MemoryCustomerStore
from tests.books import H
from tests.wb_fixture import make_workbench_book


def test_it_refuses_s3(monkeypatch, settings):
    monkeypatch.setattr(config, "STORAGE_BACKEND", "s3")
    with pytest.raises(RuntimeError, match="laptop"):
        dev_serve.seed_local_books(MemoryCustomerStore(), settings)


def test_it_refuses_the_postgres_store(settings):
    with pytest.raises(RuntimeError, match="laptop"):
        dev_serve.seed_local_books(MemoryCustomerStore(), dataclasses.replace(settings, store="postgres"))


def _keys(line: str) -> tuple[str, str]:
    owner, team = line.split("/open#")[1:]
    return owner.split()[0], team.split()[0]


def test_two_local_books_open_from_their_printed_links(client, app_store, settings):
    for name in ("fenwick", "pell"):
        make_workbench_book(name)
    lines = dev_serve.seed_local_books(app_store, settings)
    assert [line.split(":")[0] for line in lines] == ["fenwick", "pell"]
    assert lines[0].startswith("fenwick: owner http://localhost:5174/open#")
    for line, name in zip(lines, ("fenwick", "pell"), strict=True):
        owner_key, team_key = _keys(line)
        book = app_store.book_by_dir(name)
        assert book is not None and owner_key != team_key
        r = client.post("/api/open", json={"key": team_key}, headers=H)
        assert r.status_code == 200 and r.json() == {"uid": book.uid, "title": name, "team": True}
        r = client.post("/api/open", json={"key": owner_key}, headers=H)
        assert r.status_code == 200 and r.json()["team"] is False


def test_two_starts_print_the_same_links(settings):
    make_workbench_book("fenwick")
    first = dev_serve.seed_local_books(MemoryCustomerStore(), settings)
    second = dev_serve.seed_local_books(MemoryCustomerStore(), settings)
    assert first == second and len(first) == 1
    assert _keys(first[0]) == (dev_serve.dev_key("owner", "fenwick"), dev_serve.dev_key("team", "fenwick"))


def test_a_book_already_open_is_not_added_twice(app_store, settings):
    make_workbench_book("fenwick")
    assert len(dev_serve.seed_local_books(app_store, settings)) == 1
    assert dev_serve.seed_local_books(app_store, settings) == []


def test_a_book_with_no_draft_gets_one_and_a_book_that_cannot_be_made_is_named(app_store, settings):
    make_workbench_book("fenwick")
    shutil.rmtree(current.draft_dir("fenwick"))
    assert not current.is_workbench_book("fenwick")
    (config.EXTRACTED_DIR / "empty").mkdir(parents=True)
    lines = dev_serve.seed_local_books(app_store, settings)
    assert current.is_workbench_book("fenwick") and app_store.book_by_dir("fenwick") is not None
    assert any(line.startswith("empty: not opened (") for line in lines)
    assert app_store.book_by_dir("empty") is None


def test_the_factory_is_a_fresh_app_that_seeds_on_start(monkeypatch, settings, capsys):
    from fastapi.testclient import TestClient

    monkeypatch.setattr(config, "database_url", lambda: None)
    make_workbench_book("fenwick")
    app = dev_serve.create_app()
    from book2tree_app.app import app as module_app

    assert app is not module_app
    with TestClient(app) as c:
        assert c.app.state.store.book_by_dir("fenwick") is not None
    assert "fenwick: owner " in capsys.readouterr().out


def test_a_restart_rebuilds_a_book_whose_files_kept_changes_it_forgot(settings):
    """The memory store empties on every restart, but the last build stays written: that book is built again from
    its draft, so no change shows that the Undo menu cannot reach."""
    from datetime import UTC, datetime

    from book2tree_app import rebuild_one
    from book2tree_app.builds import in_process
    from tests.wb_fixture import HY

    make_workbench_book("fenwick")
    before = MemoryCustomerStore()
    dev_serve.seed_local_books(before, settings)
    uid = before.book_by_dir("fenwick").uid
    assert dev_serve.forgotten_builds(before) == []
    before.add_change(uid, author="owner", kind="leave_out", params={"people": [HY]}, label="", page="", item="",
                      now=datetime.now(UTC))
    rebuild_one.rebuild(uid, store=before, now=datetime.now(UTC))
    assert dev_serve.forgotten_builds(before) == []  # its store still has the change
    assert HY not in {r["id"] for r in current.read_rows("fenwick")}

    after = MemoryCustomerStore()
    dev_serve.seed_local_books(after, settings)
    assert dev_serve.forgotten_builds(after) == [uid]
    assert in_process(after)(uid) == (True, "")
    assert dev_serve.forgotten_builds(after) == []
    assert HY in {r["id"] for r in current.read_rows("fenwick")}
