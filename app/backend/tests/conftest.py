import os

import pytest

# Before anything imports the pipeline's config: no developer's .env reaches a test (D4).
os.environ["PYTHON_DOTENV_DISABLED"] = "1"

# The app first, then the pipeline: the app decides which .env the pipeline's config reads (D4).
# isort: off
import book2tree_app  # noqa: E402,F401
from book_to_tree import config, storage  # noqa: E402
# isort: on


@pytest.fixture(autouse=True)
def _local_data(tmp_path, monkeypatch):
    """Every test reads and writes local storage under its own tmp_path, never app/pipeline/ or a bucket, and
    uses the memory store."""
    data = tmp_path / "data"
    monkeypatch.setattr(config, "STORAGE_BACKEND", "local")
    monkeypatch.setattr(config, "DATA_DIR", data)
    monkeypatch.setattr(config, "EXTRACTED_DIR", data / "extracted")
    monkeypatch.setattr(config, "OCR_OUTPUT_DIR", data / "ocr_output")
    monkeypatch.setattr(config, "IMAGES_DIR", data / "images")
    monkeypatch.setattr(config, "OUTPUT_DIR", data / "output")
    monkeypatch.setenv("CUSTOMER_STORE", "memory")
    storage.reset_backend()
    yield
    storage.reset_backend()


@pytest.fixture
def now():
    from datetime import datetime

    from tests.books import NOW_ISO

    return datetime.fromisoformat(NOW_ISO)


@pytest.fixture
def settings(monkeypatch):
    from book2tree_app.settings import load_settings

    monkeypatch.setenv("CUSTOMER_APP_ORIGIN", "http://localhost:5174")
    monkeypatch.setenv("CUSTOMER_SESSION_DAYS", "30")
    return load_settings()


@pytest.fixture
def store():
    from book2tree_app.store_memory import MemoryCustomerStore

    return MemoryCustomerStore()


@pytest.fixture
def client(monkeypatch, settings):
    """A fresh workbench app on the memory store, with no console database visible."""
    from fastapi.testclient import TestClient

    from book2tree_app.app import create_app

    monkeypatch.setattr(config, "database_url", lambda: None)
    with TestClient(create_app()) as c:
        yield c


@pytest.fixture
def app_store(client):
    return client.app.state.store
