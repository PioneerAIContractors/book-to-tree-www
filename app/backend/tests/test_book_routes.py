"""The book routes — Task 6a (D8, D14): the book, its page images and its family tree file, each behind the
session's own book. Someone else's book reads exactly as a book that does not exist."""

from __future__ import annotations

import pytest
from book_to_tree import config, storage
from book_to_tree.export import gedcom, tree_source
from book_to_tree.review import overlay, tree_build

from book2tree_app.core import current
from book2tree_app.core.deliverables import file_name
from tests.books import make_book, make_merged_book, open_with
from tests.test_compile import AUDIT, RECORDS, merged_rows

BOOK_ROUTES = ["", "/pages/21/image", "/files/gedcom"]
TITLE = "The Fenwick Family History"


def _workbench_book(dir_name: str) -> None:
    ext = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT, name=dir_name)
    with gedcom.without_a_model():
        built = tree_build.build(ext)
    tree_build.store(ext, built)
    rows = tree_source.tree_rows(overlay.people_csv(ext))
    current.save_draft(dir_name, rows)
    current.write_counts(dir_name, built)
    storage.write_bytes(config.IMAGES_DIR / dir_name / "021.jpg", b"\xff\xd8\xff\xe0jpg")


@pytest.fixture
def ann_book(app_store):
    _workbench_book("ann")
    book = make_book(uid="a" * 32, dir_name="ann", link_hash="ann-owner", team_link_hash="ann-team")
    app_store.add_book(book)
    return book


@pytest.fixture
def client_bob(client, app_store):
    _workbench_book("bob")
    open_with(client, app_store, uid="b" * 32, dir_name="bob")
    return client


@pytest.fixture
def bob(client_bob, app_store):
    return app_store.book_by_uid("b" * 32)


@pytest.mark.parametrize("suffix", BOOK_ROUTES)
def test_someone_elses_book_reads_as_missing(client_bob, ann_book, suffix):
    other = client_bob.get(f"/api/books/{ann_book.uid}{suffix}")
    unknown = client_bob.get(f"/api/books/{'0' * 32}{suffix}")
    assert other.status_code == unknown.status_code == 404 and other.json() == unknown.json()


@pytest.mark.parametrize("suffix", BOOK_ROUTES)
def test_no_session_opens_nothing(client, ann_book, suffix):
    assert client.get(f"/api/books/{ann_book.uid}{suffix}").status_code == 401


def test_book_json_never_carries_the_directory_or_a_link(client_bob, bob):
    body = client_bob.get(f"/api/books/{bob.uid}").json()
    assert set(body) == {"uid", "title", "pages", "createdAt", "people"}
    assert body["uid"] == bob.uid and body["people"] == len(tree_build.stored(config.EXTRACTED_DIR / "bob").individuals)
    text = str(body)
    assert "bob" not in text.replace(bob.uid, "") and bob.link_hash not in text and bob.team_link_hash not in text


def test_the_file_is_an_attachment_named_for_the_book(client_bob, bob):
    r = client_bob.get(f"/api/books/{bob.uid}/files/gedcom")
    assert r.status_code == 200
    assert r.headers["content-disposition"].startswith("attachment")
    assert file_name(TITLE) in r.headers["content-disposition"]
    assert r.text.startswith("0 HEAD") and "1 NOTE Made by book2tree on " in r.text


def test_image_served_locally_after_the_book_check(client_bob, bob, ann_book):
    r = client_bob.get(f"/api/books/{bob.uid}/pages/021/image?variant=full")
    assert r.status_code == 200 and r.headers["content-type"] == "image/jpeg"
    assert client_bob.get(f"/api/books/{ann_book.uid}/pages/021/image?variant=full").status_code == 404


def test_a_page_with_no_scan_is_404(client_bob, bob):
    assert client_bob.get(f"/api/books/{bob.uid}/pages/099/image").status_code == 404


def test_a_book_made_meanwhile_is_served_without_the_console_book_list(client_bob, bob, monkeypatch):
    """Ownership is the customer store's (D8): no route asks the console's cached book list, so a book
    `workbench_book` made a moment ago on another box is served at once."""
    from api import data

    def no_list():
        raise AssertionError("a workbench route asked data.book_ids")

    monkeypatch.setattr(data, "book_ids", no_list)
    for suffix in ("", "/pages/021/image?variant=full", "/files/gedcom"):
        assert client_bob.get(f"/api/books/{bob.uid}{suffix}").status_code == 200, suffix
