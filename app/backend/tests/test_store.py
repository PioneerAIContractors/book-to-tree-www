"""The memory store meets the store contract (Task 1c)."""

from __future__ import annotations

import pytest

from tests.store_contract import CONTRACT


def test_the_contract_is_not_empty():
    assert len(CONTRACT) >= 12


@pytest.mark.parametrize("check", CONTRACT, ids=lambda f: f.__name__)
def test_memory_store(check, store, now):
    check(store, now)


def test_open_store_picks_the_memory_store(settings):
    from book2tree_app.store import open_store
    from book2tree_app.store_memory import MemoryCustomerStore

    assert isinstance(open_store(settings), MemoryCustomerStore) or settings.store != "memory"


def test_open_store_refuses_an_empty_database_url(monkeypatch):
    from book2tree_app.settings import CustomerEnvironmentError, load_settings
    from book2tree_app.store import open_store

    monkeypatch.setenv("CUSTOMER_STORE", "postgres")
    monkeypatch.delenv("CUSTOMER_DATABASE_URL", raising=False)
    with pytest.raises(CustomerEnvironmentError):
        open_store(load_settings())


def test_the_console_database_is_refused():
    from book2tree_app.settings import CustomerEnvironmentError
    from book2tree_app.store_pg import assert_customer_database

    for tables in ({"books", "customer_books"}, {"user_sessions", "customer_books"}, set()):
        with pytest.raises(CustomerEnvironmentError):
            assert_customer_database(tables)
    assert_customer_database({"customer_books", "customer_changes"})
