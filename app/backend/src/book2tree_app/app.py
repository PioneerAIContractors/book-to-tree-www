"""The book2tree workbench's API, served on its own at app.book2tree.com (app/README.md).

`app/py -m uvicorn book2tree_app.app:app --port 8100`. It never mounts a console router (D2). On startup it
refuses the internal bucket, the console's DATABASE_URL, a .env the pipeline loaded, and the console's database
(D3, D4).
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from book_to_tree import config
from fastapi import FastAPI

from book2tree_app.builds import BuildQueue
from book2tree_app.routers import books, changes, session, workbench
from book2tree_app.settings import assert_customer_environment, load_settings
from book2tree_app.store import open_store
from book2tree_app.workbench_views import ViewCache


@asynccontextmanager
async def lifespan(app: FastAPI):
    assert_customer_environment(bucket=config.S3_BUCKET, backend=config.STORAGE_BACKEND,
                                console_db_url=config.database_url(), dotenv_path=config.DOTENV_PATH)
    settings = load_settings()
    store = open_store(settings)
    if hasattr(store, "table_names"):
        from book2tree_app.store_pg import assert_customer_database

        assert_customer_database(store.table_names())
    app.state.settings = settings
    app.state.store = store
    app.state.views = ViewCache()
    app.state.builds = BuildQueue(store, settings)
    app.state.builds.start()
    yield


def create_app() -> FastAPI:
    """A fresh app; the module's `app` is one of these, and a test can start its own."""
    app = FastAPI(title="book2tree", lifespan=lifespan)
    app.include_router(session.router)
    app.include_router(books.router)
    app.include_router(workbench.router)
    app.include_router(changes.router)

    @app.get("/api/health")
    def health() -> dict:
        return {"ok": True}

    return app


app = create_app()
