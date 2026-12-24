"""The workbench is its own app: no console route or session, the library apart from the app and the console,
the console read only through its read helpers, and no model client (Task 1d; D2, the Layers constraint)."""

from __future__ import annotations

import ast
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from book_to_tree import config
from fastapi.testclient import TestClient

import book2tree_app
from book2tree_app.app import create_app
from book2tree_app.settings import CustomerEnvironmentError

CUSTOMER_PREFIXES = ("/api/open", "/api/close", "/api/me", "/api/books", "/api/health")

PKG = Path(book2tree_app.__file__).parent
LIBRARY = [p for d in ("core", "checks") for p in (PKG / d).rglob("*.py")]
CONSOLE_READS = {"api.data", "api.guest", "api.store", "api.routers.books"}
MODEL_CLIENTS = ("google.genai", "google.generativeai", "anthropic", "openai")


def imported_modules(path: Path) -> set[str]:
    """Every absolute module a file imports, read from its syntax tree, so prose never counts.

    `from x import y` gives `x`, not `x.y`: `from api import data` reads as `api`, which no rule allows.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            out.add(node.module)
    return out


def _console(m: str) -> bool:
    return m == "api" or m.startswith("api.")


def test_imported_modules_ignores_prose(tmp_path):
    f = tmp_path / "m.py"
    f.write_text('"""import api.guest"""\n# from api import data\nimport os\nfrom api import data\n')
    assert imported_modules(f) == {"os", "api"}


def test_customer_app_mounts_no_console_route():
    from book2tree_app.app import app

    paths = [r.path for r in app.routes if hasattr(r, "path") and r.path.startswith("/api")]
    assert paths and all(p.startswith(CUSTOMER_PREFIXES) for p in paths)


def test_the_library_imports_neither_the_app_nor_the_console():
    assert PKG / "core" / "history.py" in LIBRARY  # anti-vacuity: the walk found the library (Task 1c's file)
    offenders = [(p, m) for p in LIBRARY for m in imported_modules(p)
                 if _console(m) or (m.startswith("book2tree_app")
                                    and not m.startswith(("book2tree_app.core", "book2tree_app.checks")))]
    assert offenders == []


def test_the_console_is_used_only_through_its_read_helpers():
    assert PKG / "app.py" in list(PKG.rglob("*.py"))  # anti-vacuity: the walk found the app
    used = {m for p in PKG.rglob("*.py") for m in imported_modules(p) if _console(m)}
    assert used <= CONSOLE_READS


def test_nothing_imports_a_model_client():
    offenders = [(p, m) for p in PKG.rglob("*.py") for m in imported_modules(p) if m.startswith(MODEL_CLIENTS)]
    assert offenders == []


def test_a_pipeline_env_file_stops_the_app(monkeypatch):
    monkeypatch.setattr(config, "database_url", lambda: None)
    monkeypatch.setattr(config, "DOTENV_PATH", "/somewhere/backend/.env")
    with pytest.raises(CustomerEnvironmentError, match="app/backend/.env"):
        with TestClient(create_app()):
            pass


def test_the_console_database_variable_stops_the_app(monkeypatch):
    monkeypatch.setattr(config, "database_url", lambda: "postgresql://console")
    with pytest.raises(CustomerEnvironmentError, match="DATABASE_URL"):
        with TestClient(create_app()):
            pass


def test_the_internal_bucket_stops_the_app(monkeypatch):
    monkeypatch.setattr(config, "database_url", lambda: None)
    monkeypatch.setattr(config, "STORAGE_BACKEND", "s3")
    monkeypatch.setattr(config, "S3_BUCKET", "book-to-tree")
    with pytest.raises(CustomerEnvironmentError, match="internal bucket"):
        with TestClient(create_app()):
            pass


def test_a_console_session_opens_nothing_here(client):
    from api import session_store  # the console's own sessions: a test may reach it, the app may not

    session_store.put("console-token", "adm-test", datetime.now(UTC) + timedelta(hours=1))
    client.cookies.set("b2t_session", "console-token")
    assert client.get("/api/me").status_code == 401


def test_health(client):
    assert client.get("/api/health").json() == {"ok": True}
