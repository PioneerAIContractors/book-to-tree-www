"""Changes, undo and Tell us (D21, D31, D33): every write a screen makes, behind the session's own book.

A change is checked against the current tree, the people active lines made and the people left out, with the
session's author: an owner may make an owner's kind, our team any. It is written with its plain label and the
ids it adds, and a build is asked for — except for an answer that changes nothing in the tree. An undo that
would leave a later line naming a person it made asks first, then takes those lines with it.
"""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from book2tree_app import workbench_views as wv
from book2tree_app.builds import FAILED_LINE
from book2tree_app.core import current, history, to_check
from book2tree_app.core.labels import page_label
from book2tree_app.deps import book_of_session, now, require_session, require_write_header
from book2tree_app.links import Session
from book2tree_app.model import TEAM, CustomerBook

router = APIRouter(prefix="/api/books", dependencies=[Depends(require_write_header)])

#: The longest message to our team, and how many a book may send in a day.
MESSAGE_MAX_CHARS = 2000
MESSAGES_PER_DAY = 20
#: The kinds that change nothing in the tree, so need no build.
NO_BUILD = ("not_same", "answer")

NO_SUCH_CHANGE = "No such change."
ALREADY_UNDONE = "This change was already undone."
EMPTY_MESSAGE = "Write a few words first."
LONG_MESSAGE = f"That is too long. Keep it under {MESSAGE_MAX_CHARS:,} characters."
TOO_MANY = f"You have sent {MESSAGES_PER_DAY} messages today. Write again tomorrow."
NO_SUCH_PAGE = "No such page."
NO_SUCH_QUESTION = "That question is not in your book any more."
NO_SUCH_MESSAGE = "No such message."
TEAM_ANSWERS = "Only our team can answer a message."
ANSWER_NEEDS_WORDS = "Write what our team did first."
LONG_ANSWER = f"That is too long. Keep it under {MESSAGE_MAX_CHARS:,} characters."


class ChangeBody(BaseModel):
    kind: str
    params: dict = Field(default_factory=dict)
    item: str = ""


class UndoBody(BaseModel):
    withDependents: bool = False


class MessageBody(BaseModel):
    text: str = ""
    person: str = ""
    page: str = ""


class AnswerBody(BaseModel):
    note: str = ""


def _fresh(request: Request, book: CustomerBook) -> CustomerBook:
    return request.app.state.store.book_by_uid(book.uid) or book


def _build(request: Request, book: CustomerBook) -> dict:
    return request.app.state.builds.state(_fresh(request, book))


def _line_page(view: wv.View, kind: str, p: dict) -> str:
    """The page a line is about: the place moved or pulled apart, the page a person is added from, else the
    first page of the first person it names."""
    if kind in ("move_entry", "split"):
        moved = p.get("entries") or p.get("apart") or []
        return (view.record_by_id.get(moved[0]) or {}).get("image", "") if moved else ""
    if kind == "add_person":
        return p.get("page", "")
    named = [pid for pid in history.named_ids(p) if pid in view.people]
    return wv.first_page(view, named[0]) if named else ""


def _question(view: wv.View, key: str) -> to_check.Item | None:
    return next((i for i in view.items if i.key == key), None)


@router.post("/{uid}/changes", status_code=201)
def post_change(body: ChangeBody, request: Request, session: Session = Depends(require_session),
                book: CustomerBook = Depends(book_of_session)) -> dict:
    store = request.app.state.store
    view = request.app.state.views.get(book)
    lines = store.changes(book.uid)
    made = {pid for c in history.active(lines) for pid in c.made}
    item = _question(view, body.item) if body.item else None
    if body.item and item is None:
        raise HTTPException(status_code=400, detail=NO_SUCH_QUESTION)
    try:
        params = history.validate(body.kind, body.params, author=session.author, people=set(view.people) | made,
                                  left_out=history.left_out(lines),
                                  rows={r["id"]: r for r in current.read_rows(book.dir_name) if r.get("id")},
                                  entries=view.entries)
    except history.ChangeRefused as e:
        raise HTTPException(status_code=400, detail=e.detail) from None
    page = _line_page(view, body.kind, params)
    question = answer_label = ""
    if item is not None:
        question = to_check.question_text(item)
        answer_label = dict(to_check.answers_of(item, view.sexes)).get(params.get("answer", ""), "")
    label = history.label(body.kind, params, author=session.author, names=view.names, given=view.given,
                          sexes=view.sexes,
                          person_pages={pid: page_label(wv.first_page(view, pid)) for pid in history.named_ids(params)
                                        if pid in view.people},
                          page_label=page_label(page), question=question, answer_label=answer_label)
    line = store.add_change(book.uid, author=session.author, kind=body.kind, params=params, label=label, page=page,
                            item=body.item, now=now())
    if added := history.added_ids(line.seq, body.kind, params):
        store.set_made(book.uid, line.seq, added)
        line = next(c for c in store.changes(book.uid) if c.seq == line.seq)
    if body.kind in NO_BUILD:
        request.app.state.builds.unchanged(book.uid)
    else:
        request.app.state.builds.request(book.uid)
    return {"change": wv.change_json(line), "build": _build(request, book)}


@router.post("/{uid}/changes/{seq}/undo")
def undo_change(seq: int, body: UndoBody, request: Request, book: CustomerBook = Depends(book_of_session)):
    store = request.app.state.store
    lines = store.changes(book.uid)
    line = next((c for c in lines if c.seq == seq), None)
    if line is None:
        raise HTTPException(status_code=404, detail=NO_SUCH_CHANGE)
    if line.undone_at is not None:
        raise HTTPException(status_code=409, detail=ALREADY_UNDONE)
    if line.failed:
        raise HTTPException(status_code=409, detail=FAILED_LINE)
    deps = history.dependents(lines, seq)
    if deps and not body.withDependents:
        n = len(deps)
        detail = (f"Undoing this also undoes {n} later change that depends on it." if n == 1
                  else f"Undoing this also undoes {n} later changes that depend on it.")
        return JSONResponse(status_code=409, content={"detail": detail,
                                                      "dependents": [wv.change_json(c) for c in deps]})
    undone = store.undo_changes(book.uid, [seq, *(c.seq for c in deps)], now())
    request.app.state.builds.request(book.uid)
    return {"undone": sorted(undone), "build": _build(request, book)}


@router.post("/{uid}/messages", status_code=201)
def post_message(body: MessageBody, request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    store = request.app.state.store
    text = body.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail=EMPTY_MESSAGE)
    if len(text) > MESSAGE_MAX_CHARS:
        raise HTTPException(status_code=400, detail=LONG_MESSAGE)
    view = request.app.state.views.get(book)
    person = ""
    if body.person:
        if body.person not in view.people:
            raise HTTPException(status_code=400, detail=history.NOT_IN_TREE)
        person = f"{view.names.get(body.person, '')} ({body.person})"
    if body.page and body.page not in view.scans:
        raise HTTPException(status_code=400, detail=NO_SUCH_PAGE)
    stamp = now()
    if store.count_messages(book.uid, stamp - timedelta(days=1)) >= MESSAGES_PER_DAY:
        raise HTTPException(status_code=429, detail=TOO_MANY)
    m = store.add_message(book.uid, person=person, page=page_label(body.page) if body.page else "", text=text,
                          now=stamp)
    return {"id": m.id}


@router.get("/{uid}/messages")
def get_messages(request: Request, book: CustomerBook = Depends(book_of_session)) -> dict:
    """The book's messages to our team, newest first, each with our team's answer once it has one: our team's
    list to work through, and the owner's way to see what came of each."""
    view = request.app.state.views.get(book)
    return {"messages": [wv.message_json(view, m) for m in request.app.state.store.messages(book.uid)],
            "build": _build(request, book)}


@router.post("/{uid}/messages/{message_id}/answered")
def answer_message(message_id: str, body: AnswerBody, request: Request, session: Session = Depends(require_session),
                   book: CustomerBook = Depends(book_of_session)) -> dict:
    """Our team says what it did about a message; the owner reads it beside the message. Saying it again
    replaces the words."""
    if session.author != TEAM:
        raise HTTPException(status_code=403, detail=TEAM_ANSWERS)
    store = request.app.state.store
    if not any(m.id == message_id for m in store.messages(book.uid)):
        raise HTTPException(status_code=404, detail=NO_SUCH_MESSAGE)
    note = body.note.strip()
    if not note:
        raise HTTPException(status_code=400, detail=ANSWER_NEEDS_WORDS)
    if len(note) > MESSAGE_MAX_CHARS:
        raise HTTPException(status_code=400, detail=LONG_ANSWER)
    m = store.answer_message(message_id, note, now())
    return {"message": wv.message_json(request.app.state.views.get(book), m), "build": _build(request, book)}
