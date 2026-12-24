"""The workbench's own database: one schema file, applied by db_init from CUSTOMER_DATABASE_URL only."""

import re

from book2tree_app import db_init


def test_the_schema_is_the_one_file():
    assert [p.name for p in db_init.sql_files()] == ["0001_workbench_core.sql"]


def test_url_env_reads_the_named_variable(monkeypatch):
    monkeypatch.setenv("CUSTOMER_DATABASE_URL", "postgresql://customer")
    seen = []
    monkeypatch.setattr(db_init, "init_db", lambda path, url: seen.append(url))
    assert db_init.main([]) == 0 and seen == ["postgresql://customer"]


def test_the_console_variable_is_refused(monkeypatch, capsys):
    monkeypatch.setenv("DATABASE_URL", "postgresql://console")
    assert db_init.main(["--url-env", "DATABASE_URL"]) == 2
    assert "use CUSTOMER_DATABASE_URL" in capsys.readouterr().err


def test_an_empty_url_is_refused_naming_the_variable(monkeypatch, capsys):
    monkeypatch.delenv("CUSTOMER_DATABASE_URL", raising=False)
    monkeypatch.setattr(db_init, "init_db", lambda path, url: None)
    assert db_init.main([]) == 2
    assert "CUSTOMER_DATABASE_URL" in capsys.readouterr().err


def test_everything_of_a_book_is_deleted_with_it():
    sql = (db_init.SQL_DIR / "0001_workbench_core.sql").read_text()
    for table in ("customer_sessions", "customer_changes", "customer_messages"):
        block = sql.split(f"CREATE TABLE IF NOT EXISTS {table}")[1].split(";")[0]
        assert "REFERENCES customer_books ON DELETE CASCADE" in block, table


def test_every_statement_can_run_twice():
    sql = (db_init.SQL_DIR / "0001_workbench_core.sql").read_text()
    creates = re.findall(r"CREATE\s+(?:UNIQUE\s+)?(?:TABLE|INDEX)\b[^;]*", sql)
    assert len(creates) >= 7  # anti-vacuity: five tables and two indexes were read
    assert all("IF NOT EXISTS" in c for c in creates)


def test_schema_has_every_column_the_pg_store_writes():
    from book2tree_app import store_pg  # Task 1c

    sql = (db_init.SQL_DIR / "0001_workbench_core.sql").read_text()
    for table, cols in store_pg.COLUMNS.items():
        assert f"CREATE TABLE IF NOT EXISTS {table}" in sql
        for c in cols:
            assert re.search(rf"^\s+{c}\s", sql, re.M), (table, c)
