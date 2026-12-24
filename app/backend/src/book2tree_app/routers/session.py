"""Opening a book from its link, who is looking, and closing it (D8, D32)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from book2tree_app.deps import COOKIE, now, require_session, require_write_header
from book2tree_app.links import LinkRefused, Session, end_session, open_book
from book2tree_app.model import TEAM

router = APIRouter(prefix="/api", dependencies=[Depends(require_write_header)])


class OpenBody(BaseModel):
    key: str = ""


def _who(session: Session) -> dict:
    return {"uid": session.book.uid, "title": session.book.title, "team": session.author == TEAM}


@router.post("/open")
def open_route(body: OpenBody, request: Request, response: Response) -> dict:
    settings = request.app.state.settings
    ip = request.client.host if request.client else ""
    try:
        session, token = open_book(request.app.state.store, settings, body.key, ip=ip, now=now())
    except LinkRefused as e:
        raise HTTPException(status_code=400, detail=e.detail) from None
    response.set_cookie(COOKIE, token, max_age=settings.session_days * 86400, httponly=True,
                        secure=settings.secure_cookie, samesite="lax", path="/")
    return _who(session)


@router.post("/close", status_code=204)
def close_route(request: Request, response: Response) -> Response:
    end_session(request.app.state.store, request.cookies.get(COOKIE, ""))
    out = Response(status_code=204)
    out.delete_cookie(COOKIE, path="/")
    return out


@router.get("/me")
def me_route(session: Session = Depends(require_session)) -> dict:
    return _who(session)
