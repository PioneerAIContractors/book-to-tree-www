"""The app's settings, its own .env, and the guard that keeps a workbench process off the console's data (D3, D4)."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import book2tree_app
from book2tree_app.settings import CustomerEnvironmentError, assert_customer_environment, load_settings


def test_refuses_the_internal_bucket():
    with pytest.raises(CustomerEnvironmentError, match="book-to-tree"):
        assert_customer_environment(bucket="book-to-tree", backend="s3", console_db_url=None, dotenv_path="")


def test_refuses_the_console_database_variable():
    with pytest.raises(CustomerEnvironmentError, match="DATABASE_URL"):
        assert_customer_environment(bucket="book2tree-customers", backend="s3", console_db_url="postgresql://x",
                                    dotenv_path="")


def test_refuses_a_pipeline_env_file():
    with pytest.raises(CustomerEnvironmentError, match="app/backend/.env"):
        assert_customer_environment(bucket="book2tree-customers", backend="s3", console_db_url=None,
                                    dotenv_path="/somewhere/backend/.env")


def test_accepts_the_customer_bucket():
    assert_customer_environment(bucket="book2tree-customers", backend="s3", console_db_url=None, dotenv_path="")


def test_local_storage_is_allowed_for_development():
    assert_customer_environment(bucket="book-to-tree", backend="local", console_db_url=None, dotenv_path="")


def test_defaults(monkeypatch):
    for n in ("CUSTOMER_SESSION_DAYS", "CUSTOMER_APP_ORIGIN", "CUSTOMER_STORE"):
        monkeypatch.delenv(n, raising=False)
    s = load_settings()
    assert (s.session_days, s.store) == (30, "postgres") and s.secure_cookie is False


def test_a_real_origin_gets_a_secure_cookie(monkeypatch):
    monkeypatch.setenv("CUSTOMER_APP_ORIGIN", "https://app.example.org/")
    s = load_settings()
    assert s.app_origin == "https://app.example.org" and s.secure_cookie is True


def test_the_pipeline_loaded_no_env_file():
    from book_to_tree import config

    assert config.DOTENV_PATH == ""


def _child(code: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "PYTHON_DOTENV_DISABLED"}
    return subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, cwd=cwd)


def test_importing_the_app_switches_the_pipelines_env_loading_off():
    r = _child("import book2tree_app; from book_to_tree import config; print(repr(config.DOTENV_PATH))")
    assert r.returncode == 0 and r.stdout.strip() == "''", r.stderr


def test_a_child_process_inherits_the_switch():
    grandchild = "import os; print(os.environ['PYTHON_DOTENV_DISABLED'])"
    r = _child("import book2tree_app, subprocess, sys; "
               f"print(subprocess.run([sys.executable, '-c', {grandchild!r}], capture_output=True, text=True)"
               ".stdout.strip())")
    assert r.returncode == 0 and r.stdout.strip() == "1", r.stderr


def test_the_pipeline_first_is_refused():
    r = _child("import book_to_tree.config; import book2tree_app")
    assert r.returncode != 0 and "must be imported before the pipeline" in r.stderr


def test_the_app_loads_its_own_env_file_and_only_that():
    """Without the switch, importing the app loads app/backend/.env with override, and nothing else."""
    r = _child("import dotenv; seen = []; "
               "dotenv.load_dotenv = lambda *a, **k: seen.append((str(a[0]), k.get('override'))); "
               "import book2tree_app; print(seen)")
    app_env = Path(book2tree_app.__file__).resolve().parents[2] / ".env"
    assert r.returncode == 0 and r.stdout.strip() == repr([(str(app_env), True)]), r.stderr


def test_the_switch_on_loads_no_env_file():
    r = _child("import os; os.environ['PYTHON_DOTENV_DISABLED'] = 'true'; import dotenv; seen = []; "
               "dotenv.load_dotenv = lambda *a, **k: seen.append(a); import book2tree_app; print(seen)")
    assert r.returncode == 0 and r.stdout.strip() == "[]", r.stderr


def test_every_setting_is_in_the_env_example():
    names = {m for p in Path(book2tree_app.__file__).parent.rglob("*.py")
             for m in re.findall(r'os\.environ\.get\("([A-Z_]+)"', p.read_text())}
    assert "CUSTOMER_STORE" in names  # anti-vacuity: the walk found the code
    example = (Path(book2tree_app.__file__).parents[2] / ".env.example").read_text()
    assert [n for n in sorted(names) if n not in example] == []


def test_the_env_example_holds_no_value_and_no_console_database():
    example = (Path(book2tree_app.__file__).parents[2] / ".env.example").read_text()
    assert example.splitlines()[0] == "# Never set DATABASE_URL here."
    assert not re.search(r"^\s*DATABASE_URL\s*=", example, re.M)
    assert not re.search(r"(?i)(secret|password|token)\s*=\s*\S", example)
