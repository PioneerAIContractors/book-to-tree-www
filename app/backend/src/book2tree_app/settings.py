"""The workbench's settings, and the guard that keeps a workbench process off the console's data (D3, D4).

A workbench process reads `app/backend/.env` (written on a box from `app/backend/.env.example`). It sets the
customer bucket and CUSTOMER_DATABASE_URL, and never DATABASE_URL.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

#: Buckets that hold our corpus. A workbench process on S3 refuses to start against one.
INTERNAL_BUCKETS: frozenset[str] = frozenset({"book-to-tree"})


class CustomerEnvironmentError(RuntimeError):
    """The process is set up to see data the workbench must never see."""


@dataclass(frozen=True)
class CustomerSettings:
    app_origin: str
    store: str
    database_url: str
    session_days: int

    @property
    def secure_cookie(self) -> bool:
        """False only for local development over plain http."""
        return not self.app_origin.startswith("http://localhost")


def load_settings() -> CustomerSettings:
    """The settings, read from the environment when called."""
    return CustomerSettings(
        app_origin=os.environ.get("CUSTOMER_APP_ORIGIN", "http://localhost:5174").rstrip("/"),
        store=os.environ.get("CUSTOMER_STORE", "postgres"),
        database_url=os.environ.get("CUSTOMER_DATABASE_URL", ""),
        session_days=int(os.environ.get("CUSTOMER_SESSION_DAYS", "30")),
    )


def assert_customer_environment(*, bucket: str, backend: str, console_db_url: str | None, dotenv_path: str) -> None:
    """Refuses the internal bucket on S3, any console database URL, and a .env the pipeline loaded (D3, D4).

    Callers pass `config.S3_BUCKET`, `config.STORAGE_BACKEND`, `config.database_url()` and `config.DOTENV_PATH`.
    """
    if backend == "s3" and bucket in INTERNAL_BUCKETS:
        raise CustomerEnvironmentError(
            f"A workbench process must not use the internal bucket {bucket!r}; set S3_BUCKET=book2tree-customers.")
    if console_db_url:
        raise CustomerEnvironmentError("A workbench process must not see DATABASE_URL; use CUSTOMER_DATABASE_URL.")
    if dotenv_path:
        raise CustomerEnvironmentError(
            f"The pipeline loaded {dotenv_path}; the workbench's settings live in app/backend/.env.")
