"""The app's home in this repo: kept off the Pages site and out of git where it must be, on the pinned pipeline."""

import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]


def _excluded() -> set[str]:
    text = (REPO / "_config.yml").read_text()
    return {ln.strip()[2:].strip() for ln in text.splitlines() if ln.strip().startswith("- ")}


def test_pages_never_publishes_the_app_or_the_plan():
    assert {"BRIEF.md", "README.md", "DESIGN.md", "CLAUDE.md"} <= _excluded()  # anti-vacuity: the list was read
    assert {"app/", "book2tree-workbench-plan/"} <= _excluded()


def test_git_never_holds_the_pipeline_the_settings_or_the_plan():
    ignored = set((REPO / ".gitignore").read_text().split())
    assert {"app/pipeline/", "app/backend/.env", "book2tree-workbench-plan/"} <= ignored


def test_the_pipeline_is_the_pinned_commit():
    pin = (REPO / "app" / "PIPELINE_COMMIT").read_text().strip()
    assert re.fullmatch(r"[0-9a-f]{40}", pin)
    head = subprocess.run(["git", "-C", str(REPO / "app" / "pipeline"), "rev-parse", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()
    assert head == pin


def test_the_pipeline_runs_from_its_checkout():
    from book_to_tree import config

    assert Path(config.PROJECT_ROOT) == (REPO / "app" / "pipeline" / "backend").resolve()
