"""The workbench's read routes (D17, D23, D34): the book's people, search, questions, pages and history, each
behind the session's own book, each answer carrying the state of the book's builds."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from book2tree_app import workbench_views as wv
from book2tree_app.core import current, history
from book2tree_app.core.labels import page_label
from book2tree_app.deps import book_of_session, require_session, require_write_header
from book2tree_app.links import Session
from book2tree_app.model import TEAM, CustomerBook

router = APIRouter(prefix="/api/books", dependencies=[Depends(require_write_header)])

PAGE_SIZE = 50


def _view(request: Request, book: CustomerBook) -> wv.View:
    return request.app.state.views.get(book)


def _build(request: Request, book: CustomerBook) -> dict:
    return request.app.state.builds.state(book)


def _changes(request: Request, book: CustomerBook) -> list[history.Change]:
    return request.app.state.store.changes(book.uid)


def _person(view: wv.View, pid: str) -> str:
    if pid not in view.people:
        raise HTTPException(status_code=404, detail=history.NOT_IN_TREE)
    return pid


def _page_ref(scan: str | None) -> dict | None:
    return {"scan": scan, "label": page_label(scan)} if scan else None


@router.get("/{uid}/workbench")
def workbench(request: Request, session: Session = Depends(require_session),
              book: CustomerBook = Depends(book_of_session)) -> dict:
    """What every screen's frame shows: the change Undo takes back, the builds, and for our team the number of
    the owner's messages still waiting for an answer."""
    undo = history.newest_undoable(_changes(request, book))
    out = {"undo": wv.change_json(undo) if undo else None, "build": _build(request, book)}
    if session.author == TEAM:
        out["messages"] = len(request.app.state.store.messages(book.uid, open_only=True))
    return out


@router.get("/{uid}/search")
def search(request: Request, q: str = "", offset: int = 0, limit: int = PAGE_SIZE,
           book: CustomerBook = Depends(book_of_session)) -> dict:
    rows = wv.search(_view(request, book), q)
    start = max(offset, 0)
    return {"total": len(rows), "people": rows[start:start + max(limit, 0)], "build": _build(request, book)}


@router.get("/{uid}/people/{pid}")
def get_person(pid: str, request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    view = _view(request, book)
    return {**wv.person_json(view, _person(view, pid), _changes(request, book)), "build": _build(request, book)}


@router.get("/{uid}/people/{pid}/entries")
def get_entries(pid: str, request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    view = _view(request, book)
    _person(view, pid)
    person = {"id": pid, "name": view.names.get(pid, ""), "first": wv.first_word(view, pid),
              "sex": view.sexes.get(pid, "")}
    return {"person": person, "places": [wv.place_json(view, rid) for rid in view.entries.get(pid, [])],
            "build": _build(request, book)}


@router.get("/{uid}/together")
def get_together(request: Request, after: str = "", limit: int = PAGE_SIZE,
                 book: CustomerBook = Depends(book_of_session)) -> dict:
    view = _view(request, book)
    order = wv.together(view)
    start = int(after) if after.isdecimal() else 0
    page = order[start:start + max(limit, 1)]
    nxt = str(start + len(page)) if start + len(page) < len(order) else None
    people = [{"id": pid, "name": view.names.get(pid, ""),
               "places": [wv.place_json(view, rid) for rid in view.entries[pid]]} for pid in page]
    return {"people": people, "next": nxt, "build": _build(request, book)}


@router.get("/{uid}/places")
def get_places(request: Request, q: str = "", offset: int = 0, limit: int = PAGE_SIZE,
               book: CustomerBook = Depends(book_of_session)) -> dict:
    view = _view(request, book)
    hits = wv.search_places(view, q)
    start = max(offset, 0)
    return {"total": len(hits), "places": [wv.place_json(view, rid) for rid in hits[start:start + max(limit, 0)]],
            "build": _build(request, book)}


@router.get("/{uid}/compare")
def get_compare(a: str, b: str, request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    view = _view(request, book)
    return {**wv.compare_item(view, _person(view, a), _person(view, b)), "build": _build(request, book)}


@router.get("/{uid}/pages")
def get_pages(request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    return {"pages": [_page_ref(s) for s in _view(request, book).scans], "build": _build(request, book)}


@router.get("/{uid}/pages/{scan}")
def get_page(scan: str, request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    view = _view(request, book)
    if scan not in view.scans:
        raise HTTPException(status_code=404, detail="No such page.")
    i = view.scans.index(scan)
    return {"scan": scan, "label": page_label(scan), "lines": current.page_lines(book.dir_name, scan, view.readable),
            "rows": wv.page_rows(view, scan), "prev": _page_ref(view.scans[i - 1] if i else None),
            "next": _page_ref(view.scans[i + 1] if i + 1 < len(view.scans) else None), "build": _build(request, book)}


@router.get("/{uid}/changes")
def get_changes(request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    lines = sorted(_changes(request, book), key=lambda c: c.seq, reverse=True)
    return {"changes": [wv.change_json(c) for c in lines], "build": _build(request, book)}
