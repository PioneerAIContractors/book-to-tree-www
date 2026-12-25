"""The Postgres store meets the same contract, on a scratch schema (Task 1c).

Skips unless CUSTOMER_TEST_DATABASE_URL names a database it may write to, never the console's. CI's backend job
runs a Postgres service and sets it, so the store the app runs on in production is tested on every push.
"""

from __future__ import annotations

import os
import uuid

import pytest

from book2tree_app import db_init
from tests.store_contract import CONTRACT

URL = os.environ.get("CUSTOMER_TEST_DATABASE_URL", "")
pytestmark = pytest.mark.skipif(not URL, reason="CUSTOMER_TEST_DATABASE_URL is not set")


@pytest.fixture
def pg_store():
    import psycopg

    from book2tree_app.store_pg import PgCustomerStore

    schema = f"wbtest_{uuid.uuid4().hex[:10]}"
    with psycopg.connect(URL, autocommit=True) as conn:
        conn.execute(f"CREATE SCHEMA {schema}")
        conn.execute(f"SET search_path TO {schema}")
        for path in db_init.sql_files():
            conn.execute(path.read_text())
    store = PgCustomerStore(f"{URL}{'&' if '?' in URL else '?'}options=-csearch_path%3D{schema}")
    yield store
    store.close()
    with psycopg.connect(URL, autocommit=True) as conn:
        conn.execute(f"DROP SCHEMA {schema} CASCADE")


@pytest.mark.parametrize("check", CONTRACT, ids=lambda f: f.__name__)
def test_pg_store(check, pg_store, now):
    check(pg_store, now)


def test_the_schema_is_a_workbench_database(pg_store):
    from book2tree_app.store_pg import assert_customer_database

    assert_customer_database(pg_store.table_names())
