"""The book2tree workbench (app/README.md).

Importing the package decides where its settings come from, before anything reads the pipeline's config (D4):
the app's own `app/backend/.env`, never a `.env` the pipeline's config would find by walking up from itself.
"""

import os
import sys
from pathlib import Path

if "book_to_tree.config" in sys.modules:
    raise RuntimeError("book2tree_app must be imported before the pipeline.")

APP_ENV = Path(__file__).resolve().parents[2] / ".env"

# The spellings python-dotenv and the pipeline's config read as "off".
if os.environ.get("PYTHON_DOTENV_DISABLED", "").casefold() not in {"1", "true", "t", "yes", "y"}:
    from dotenv import load_dotenv

    load_dotenv(APP_ENV, override=True)

# The pipeline's config loads no .env of its own, and every child process (the rebuild, D21) inherits that.
os.environ["PYTHON_DOTENV_DISABLED"] = "1"
