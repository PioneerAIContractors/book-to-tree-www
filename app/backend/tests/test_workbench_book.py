"""`book2tree_app.workbench_book` — Task 5 (D6, D15, D17, D18): a workbench book made from a book our team's
review approved, copied from the internal bucket into the customer bucket, and the subcommands for links,
Tell us messages and removal.

A moto S3 server holds both buckets. The source book is built locally the way the console's tests build one,
then uploaded to the internal bucket key for key; the storage facade then points at the customer bucket, as
the workbench's own processes do, so every read the script makes of the copy is a read of the copy.
"""

from __future__ import annotations

import re
import shutil
from datetime import datetime, timedelta

import boto3
import httpx
import pytest
from book_to_tree import config, storage
from book_to_tree.export import gedcom, place_standardize
from book_to_tree.review import tree_build
from moto.server import ThreadedMotoServer

from book2tree_app import links, workbench_book
from book2tree_app.core import draft
from tests.books import NOW_ISO, make_book, make_merged_book
from tests.test_compile import AUDIT, RECORDS, merged_rows
from tests.test_draft import approve

INTERNAL, CUSTOMER, REGION = "book-to-tree", "book2tree-customers", "us-east-1"
DIR = "bk"
NOW = datetime.fromisoformat(NOW_ISO)
NOT_APPROVED_LINE = "Our team's review has not approved this book:"


@pytest.fixture(scope="module")
def _moto_endpoint():
    server = ThreadedMotoServer(port=0)
    server.start()
    host, port = server.get_host_and_port()
    yield f"http://{host}:{port}"
    server.stop()


def _seed_locally(*, approved: bool) -> None:
    ext = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT, name=DIR)
    with gedcom.without_a_model():
        tree_build.store(ext, tree_build.build(ext))
    # A place answer stage 49 saved: the approved version's digest covers it, and it lives in OUTPUT_DIR.
    storage.write_rows(place_standardize.audit_path(DIR), place_standardize.AUDIT_COLUMNS,
                       [{"value": "Ohio", "status": place_standardize.ACCEPTED, "place_id": "33",
                         "full_name": "Ohio, United States"}])
    if approved:
        approve(ext)
    storage.write_text(config.ocr_readable_dir(DIR) / f"060{config.OCR_READABLE_SUFFIX}", "Carl Brown.\n")
    for scan in ("010", "060", "061"):
        storage.write_bytes(config.IMAGES_DIR / DIR / f"{scan}.jpg", b"jpg")
    make_merged_book(config.EXTRACTED_DIR, RECORDS[:2], name="other")
    storage.write_bytes(config.IMAGES_DIR / "other" / "001.jpg", b"jpg")


def _bucket(client, bucket: str) -> dict[str, bytes]:
    out = {}
    for page in client.get_paginator("list_objects_v2").paginate(Bucket=bucket):
        for obj in page.get("Contents", []):
            out[obj["Key"]] = client.get_object(Bucket=bucket, Key=obj["Key"])["Body"].read()
    return out


@pytest.fixture
def make_buckets(_moto_endpoint, monkeypatch, tmp_path):
    """``make_buckets(approved=True)`` → (the script, the boto3 client), with the source in the internal
    bucket and the storage facade on the customer bucket."""

    def make(*, approved: bool = True):
        _seed_locally(approved=approved)
        httpx.post(f"{_moto_endpoint}/moto-api/reset")
        monkeypatch.setenv("AWS_ENDPOINT_URL_S3", _moto_endpoint)
        monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
        monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
        monkeypatch.setenv("AWS_DEFAULT_REGION", REGION)
        monkeypatch.delenv("AWS_PROFILE", raising=False)
        monkeypatch.delenv("DATABASE_URL", raising=False)
        client = boto3.client("s3", region_name=REGION)
        for bucket in (INTERNAL, CUSTOMER):
            client.create_bucket(Bucket=bucket)
        for f in sorted(config.DATA_DIR.rglob("*")):
            if f.is_file():
                client.put_object(Bucket=INTERNAL, Key=f.relative_to(config.DATA_DIR).as_posix(), Body=f.read_bytes())
        shutil.rmtree(config.DATA_DIR)
        monkeypatch.setattr(config, "STORAGE_BACKEND", "s3")
        monkeypatch.setattr(config, "S3_BUCKET", CUSTOMER)
        monkeypatch.setattr(config, "AWS_PROFILE", None)
        monkeypatch.setattr(config, "database_url", lambda: "")
        storage.reset_backend()
        script = workbench_book
        monkeypatch.setattr(script, "s3_client", lambda profile: client)
        return script, client

    yield make
    storage.reset_backend()


@pytest.fixture
def use_store(monkeypatch, store, settings):
    def bind(script):
        monkeypatch.setattr(script, "open_customer_store", lambda: store)
        monkeypatch.setattr(script, "_now", lambda: NOW)
        return script

    return bind


def _make(script, *extra):
    return script.main(["make", "--source", DIR, "--title", "The Fenwick Family History", "--profile", "ops",
                        *extra])


def _book_keys(client) -> list[str]:
    return [k for k in _bucket(client, CUSTOMER) if any(k.startswith(f"{p}/{DIR}/") for p in
                                                          ("extracted", "ocr_output", "images", "output"))]


def test_make_copies_only_that_book_and_never_writes_the_source(make_buckets, use_store, store):
    script, client = make_buckets()
    use_store(script)
    before = _bucket(client, INTERNAL)
    assert _make(script, "--apply") == 0
    assert _bucket(client, INTERNAL) == before
    copied = _bucket(client, CUSTOMER)
    assert {k for k in before if k.split("/")[1] == DIR} <= set(copied)
    assert not [k for k in copied if k.split("/")[1] == "other"]
    assert "output/bk/places-standardized.csv" in copied
    [book] = store.books()
    assert (book.dir_name, book.title, book.pages) == (DIR, "The Fenwick Family History", 3)


def test_the_place_answers_are_copied_before_the_review_is_asked(make_buckets, use_store, monkeypatch):
    """The approved version's digest covers the place answers, so the review is asked of a copy that has them (F2)."""
    script, _client = make_buckets()
    use_store(script)
    seen = []
    asked = draft.review_refusals

    def record(dir_name, **kw):
        seen.append(storage.exists(place_standardize.audit_path(dir_name)))
        return asked(dir_name, **kw)

    monkeypatch.setattr(draft, "review_refusals", record)
    assert _make(script, "--apply") == 0
    assert seen == [True]


def test_an_approved_book_whose_place_answers_are_missing_is_refused(make_buckets, use_store, store, capsys):
    script, client = make_buckets()
    use_store(script)
    client.delete_object(Bucket=INTERNAL, Key=f"output/{DIR}/places-standardized.csv")
    assert _make(script, "--apply") == 1
    out = capsys.readouterr().out
    assert NOT_APPROVED_LINE in out and "not the approved version" in out
    assert _book_keys(client) == [] and store.books() == []


def test_make_refuses_local_storage(store, use_store, monkeypatch, capsys):
    script = use_store(workbench_book)
    monkeypatch.setattr(config, "STORAGE_BACKEND", "local")
    monkeypatch.setattr(config, "database_url", lambda: "")

    def no_reads(_profile):
        raise AssertionError("make read a bucket")

    monkeypatch.setattr(script, "s3_client", no_reads)
    assert _make(script, "--apply") == 1
    assert "make copies between buckets: STORAGE_BACKEND must be s3." in capsys.readouterr().out
    assert store.books() == []


def test_a_book_the_review_has_not_approved_copies_no_pages(make_buckets, use_store, store, capsys):
    script, client = make_buckets(approved=False)
    use_store(script)
    assert _make(script, "--apply") == 1
    out = capsys.readouterr().out
    assert NOT_APPROVED_LINE in out
    assert "no lead approved its merge review" in out
    assert _book_keys(client) == [] and store.books() == []


def test_make_refuses_a_book_already_made(make_buckets, use_store, store, capsys):
    script, client = make_buckets()
    use_store(script)
    store.add_book(make_book(dir_name=DIR))
    assert _make(script, "--apply") == 1
    assert "A workbench book already uses bk; remove it first." in capsys.readouterr().out
    assert _book_keys(client) == []


def test_a_failed_draft_leaves_nothing_behind(make_buckets, use_store, store, monkeypatch, capsys):
    script, client = make_buckets()
    use_store(script)

    def boom(*_a, **_k):
        raise RuntimeError("the draft broke")

    monkeypatch.setattr(draft, "make_draft", boom)
    assert _make(script, "--apply") == 1
    assert "the draft broke" in capsys.readouterr().out
    assert _book_keys(client) == [] and store.books() == []


def test_make_prints_two_links_that_open_the_book_as_owner_and_team(make_buckets, use_store, store, settings,
                                                                     capsys):
    script, _client = make_buckets()
    use_store(script)
    assert _make(script, "--apply") == 0
    out = capsys.readouterr().out
    [owner_url] = re.findall(r"^Owner's link: (\S+)$", out, re.M)
    [team_url] = re.findall(r"^Team link: (\S+)$", out, re.M)
    for url, author in ((owner_url, "owner"), (team_url, "team")):
        session, _token = links.open_book(store, settings, url.split("#", 1)[1], ip="1.2.3.4", now=NOW)
        assert session.author == author
    [book] = store.books()
    assert owner_url.split("#", 1)[1] not in (book.link_hash, book.team_link_hash)


def test_make_prints_every_kind_with_zeros(make_buckets, use_store, capsys):
    script, _client = make_buckets()
    use_store(script)
    assert _make(script, "--apply") == 0
    out = capsys.readouterr().out
    assert "over_the_page: 0" in out and "same_name_nearby: 1" in out
    assert "Two people named Carl Brown, close together in the book." in out
    assert "on pages 60 and 61" in out


def test_dry_run_copies_nothing(make_buckets, use_store, store, capsys):
    script, client = make_buckets()
    use_store(script)
    assert _make(script) == 0
    out = capsys.readouterr().out
    assert "images/bk: 3" in out and "ocr_output/bk: 1" in out
    assert _bucket(client, CUSTOMER) == {} and store.books() == []


def test_link_team_leaves_the_owners_sessions(store, use_store, settings, capsys):
    script = use_store(workbench_book)
    store.add_book(make_book())
    owner = make_book()
    store.put_session("owner-token", owner.uid, "owner", NOW + timedelta(days=1))
    store.put_session("team-token", owner.uid, "team", NOW + timedelta(days=1))
    assert script.main(["link", "--uid", owner.uid, "--team", "--apply"]) == 0
    assert store.session_of("owner-token", NOW) is not None
    assert store.session_of("team-token", NOW) is None
    [url] = re.findall(r"^Team link: (\S+)$", capsys.readouterr().out, re.M)
    session, _token = links.open_book(store, settings, url.split("#", 1)[1], ip="1.2.3.4", now=NOW)
    assert session.author == "team"


def test_link_without_apply_changes_nothing(store, use_store):
    script = use_store(workbench_book)
    store.add_book(make_book())
    assert script.main(["link", "--uid", make_book().uid]) == 0
    assert store.book_by_uid(make_book().uid).link_hash == "owner-hash"


def test_messages_and_answered(store, use_store, capsys):
    script = use_store(workbench_book)
    store.add_book(make_book())
    m = store.add_message(make_book().uid, person="Carl Brown", page="", text="Carl is my grandfather.", now=NOW)
    assert script.main(["messages"]) == 0
    out = capsys.readouterr().out
    assert m.id in out and "Carl is my grandfather." in out and "page: none" in out
    assert script.main(["answered", m.id, "--note", "Joined them.", "--apply"]) == 0
    capsys.readouterr()
    script.main(["messages"])
    assert m.id not in capsys.readouterr().out
    script.main(["messages", "--all"])
    assert "Joined them." in capsys.readouterr().out


def test_remove_leaves_nothing(make_buckets, use_store, store):
    script, client = make_buckets()
    use_store(script)
    assert _make(script, "--apply") == 0
    [book] = store.books()
    store.add_message(book.uid, person="", page="", text="hi", now=NOW)
    store.add_change(book.uid, author="owner", kind="answer", params={"item": "x", "answer": "yes"}, label="",
                     page="", item="", now=NOW)
    store.put_session("tok", book.uid, "owner", NOW + timedelta(days=1))
    assert f"output/{DIR}/places-standardized.csv" in _book_keys(client)
    assert script.main(["remove", "--uid", book.uid, "--apply"]) == 0
    assert _book_keys(client) == []
    assert store.book_by_uid(book.uid) is None and store.messages() == []
    assert store.changes(book.uid) == [] and store.session_of("tok", NOW) is None


def test_list_names_each_book(store, use_store, capsys):
    script = use_store(workbench_book)
    store.add_book(make_book())
    assert script.main(["list"]) == 0
    out = capsys.readouterr().out
    assert make_book().uid in out and "The Fenwick Family History" in out and "Fenwick_History" in out
