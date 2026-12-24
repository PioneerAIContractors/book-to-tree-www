"""Applies the workbench's schema, `sql/*.sql` in order, to its own database (D3).

Run as `app/py -m book2tree_app.db_init`. The URL comes from CUSTOMER_DATABASE_URL, never from the console's
DATABASE_URL. Each file is one transaction, and every statement is IF NOT EXISTS, so a second run changes nothing.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"
URL_ENV = "CUSTOMER_DATABASE_URL"
CONSOLE_URL_ENV = "DATABASE_URL"


def sql_files(directory: Path = SQL_DIR) -> list[Path]:
    return sorted(directory.glob("*.sql"))


def init_db(path: Path, url: str) -> None:
    """Runs one file in one transaction: it is committed when the block ends, and rolled back on any error."""
    import psycopg

    with psycopg.connect(url) as conn:
        conn.execute(path.read_text())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="app/py -m book2tree_app.db_init",
                                     description="Apply the workbench's schema to its own database.")
    parser.add_argument("--url-env", default=URL_ENV, help=f"the variable holding the URL (default {URL_ENV})")
    args = parser.parse_args(argv)
    if args.url_env == CONSOLE_URL_ENV:
        print(f"The workbench never uses {CONSOLE_URL_ENV}; use {URL_ENV}.", file=sys.stderr)
        return 2
    url = os.environ.get(args.url_env, "").strip()
    if not url:
        print(f"{args.url_env} is empty; it must name the workbench's own database.", file=sys.stderr)
        return 2
    for path in sql_files():
        init_db(path, url)
        print(f"applied {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
