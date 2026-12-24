"""DEV ONLY: the workbench API with every local book open from a fixed link (app/README.md, "Running it locally").

    BOOK_TO_TREE_DATA_DIR=app/backend/data-dev CUSTOMER_STORE=memory \\
      app/py -m uvicorn book2tree_app.dev_serve:create_app --factory --reload --port 8100

On start it adds every book directory under the local data's extracted/ to the memory store and prints its
owner's link and team link, the same on every start, under the title in the book's `dev-title.txt` when it has
one (`dev_book` writes it), else its directory's name. A book with no draft is given one by `draft.make_draft`
WITHOUT asking our team's review: on a laptop there is no review store to ask, and that is the only reason a
local book can exist. It is also why this refuses anything but local storage and the memory store. The real way in
is `workbench_book make`, which asks the review gate first (D6). No unit runs this file
(tests/test_deploy_files.py). A restart empties the memory store, so a book whose files still hold the changes it
forgot is built again from its draft (`forgotten_builds`).
"""

from __future__ import annotations

import hashlib
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path

from book_to_tree import config
from book_to_tree.review import overlay
from fastapi import FastAPI

from book2tree_app import app as app_module
from book2tree_app import dev_book
from book2tree_app.core import current, draft
from book2tree_app.links import link_url
from book2tree_app.model import CustomerBook

NOT_A_LAPTOP = "dev_serve is for a laptop: local storage and CUSTOMER_STORE=memory only."


def dev_key(role: str, dir_name: str) -> str:
    """A local book's link key, the same on every start so a bookmarked link keeps working."""
    return hashlib.sha256(f"{role}:{dir_name}".encode()).hexdigest()[:32]


def _hash(key: str) -> str:
    # links.new_link's hash of a key: what /api/open looks a key up by.
    return hashlib.sha256(key.encode()).hexdigest()


def seed_local_books(store, settings) -> list[str]:
    """Add every local book not in ``store`` yet; one printed line each, with its links or why it is not open."""
    if config.STORAGE_BACKEND != "local" or settings.store != "memory":
        raise RuntimeError(NOT_A_LAPTOP)
    root = Path(config.EXTRACTED_DIR)
    lines: list[str] = []
    for dir_name in sorted(p.name for p in root.iterdir() if p.is_dir()) if root.is_dir() else []:
        if store.book_by_dir(dir_name) is not None:
            continue
        if not current.is_workbench_book(dir_name):
            try:
                draft.make_draft(dir_name)
            except Exception as exc:  # noqa: BLE001 - a book that cannot be made is named and skipped; the rest open
                lines.append(f"{dir_name}: not opened ({type(exc).__name__}: {exc})")
                continue
        images = Path(draft.book_prefixes(dir_name)[2])
        named = root / dir_name / dev_book.TITLE_FILE
        title = (named.read_text(encoding="utf-8").strip() if named.is_file() else "") or dir_name
        owner, team = dev_key("owner", dir_name), dev_key("team", dir_name)
        store.add_book(CustomerBook(
            uid=hashlib.sha256(dir_name.encode()).hexdigest()[:32], dir_name=dir_name, title=title,
            pages=sum(1 for f in images.rglob("*") if f.is_file()) if images.is_dir() else 0,
            link_hash=_hash(owner), team_link_hash=_hash(team), created_at=datetime.now(UTC)))
        lines.append(f"{dir_name}: owner {link_url(settings, owner)}  team {link_url(settings, team)}")
    return lines


def forgotten_builds(store) -> list[str]:
    """The local books whose files hold a build of changes ``store`` does not have. The memory store empties on
    every restart (and ``--reload`` restarts on every save), but a book's last build stays written: its overlay
    then differs from its draft's, and the screens would show changes that no Undo can reach. Each is built
    again, from its draft and the changes there are now."""
    uids = []
    for dir_name in sorted(p.name for p in Path(config.EXTRACTED_DIR).iterdir() if p.is_dir()):
        book = store.book_by_dir(dir_name)
        if book is None or store.changes(book.uid):
            continue
        written = overlay.overlay_path(config.EXTRACTED_DIR / dir_name)
        if overlay.load(written) != current.draft_overlay(dir_name):
            uids.append(book.uid)
    return uids


def create_app() -> FastAPI:
    """The workbench's app (`app.create_app`), with the local books added once it has started. A factory, so
    importing this file changes nothing: only `uvicorn --factory` runs it."""
    app = app_module.create_app()
    real = app.router.lifespan_context

    @asynccontextmanager
    async def lifespan(a):
        async with real(a):
            for line in seed_local_books(a.state.store, a.state.settings):
                print(line, flush=True)
            for uid in forgotten_builds(a.state.store):
                a.state.builds.request(uid)
            yield

    app.router.lifespan_context = lifespan
    return app
