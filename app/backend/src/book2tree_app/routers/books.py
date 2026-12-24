"""The book, its page images and its family tree file (D14), each behind the session's own book (D8).

Every call into `api.data` and the library takes the book's directory name, never its uid. No route asks the
console's book list (`data.book_ids`): the customer store says which books exist, so a book made a moment ago
on another box is served at once.
"""

from __future__ import annotations

from datetime import UTC, datetime

import api.data as data
from api.routers.books import attachment_headers
from book_to_tree import storage
from book_to_tree.page_number import page_number
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import FileResponse, RedirectResponse

from book2tree_app.core import deliverables
from book2tree_app.deps import book_of_session, require_write_header
from book2tree_app.model import CustomerBook
from book2tree_app.views import book_json

router = APIRouter(prefix="/api/books", dependencies=[Depends(require_write_header)])

GEDCOM_MEDIA_TYPE = "text/plain; charset=utf-8"


@router.get("/{uid}")
def get_book(book: CustomerBook = Depends(book_of_session)) -> dict:
    return book_json(book)


@router.get("/{uid}/pages/{scan}/image")
def get_page_image(scan: str, variant: str = "full", book: CustomerBook = Depends(book_of_session)) -> Response:
    """The scan at ``thumb``, ``preview`` or ``full``: a short-lived presigned redirect on S3, minted only here
    after the book check (never cached by the browser), the file itself locally."""
    img = data.page_image_variant_path(book.dir_name, page_number(scan), variant)
    if img is None:
        raise HTTPException(status_code=404, detail="No such page.")
    if storage.backend().name == "s3":
        return RedirectResponse(data.page_image_url(img), status_code=302, headers={"Cache-Control": "no-store"})
    return FileResponse(img)


@router.get("/{uid}/files/gedcom")
def get_gedcom(book: CustomerBook = Depends(book_of_session)) -> Response:
    """The family tree file of the book's current tree, as a download named for the book."""
    try:
        text = deliverables.gedcom_text(book.dir_name, title=book.title, today=datetime.now(UTC).date())
    except (deliverables.NoStoredTree, deliverables.NotAWorkbenchBook):
        raise HTTPException(status_code=404, detail="No such book.") from None
    return Response(text, media_type=GEDCOM_MEDIA_TYPE, headers=attachment_headers(deliverables.file_name(book.title)))
