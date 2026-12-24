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
