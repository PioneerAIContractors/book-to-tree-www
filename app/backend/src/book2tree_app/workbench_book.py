"""Ops: make, link, answer and remove workbench books (app/README.md, "Making a workbench book").

A workbench book is made only from a book our team's review approved (D6): `make` copies the book's
EXTRACTED_DIR prefix and its place answers from the internal bucket into the customer bucket (server-side
copy_object, the same keys), asks the upload gate's own rules of the COPY (`draft.review_refusals`), and only
then copies the OCR and the page images, writes the owner's questions and the draft, and prints two links: the
owner's and our team's. Any refusal or failure after the copy starts deletes the copy and adds no book (D18).
The internal bucket is only ever read.

Run from the repo root on the processor box, with the workbench's settings in app/backend/.env
(S3_BUCKET=book2tree-customers, CUSTOMER_DATABASE_URL, no DATABASE_URL). make, link, answered and remove are
dry runs until --apply:
    app/py -m book2tree_app.workbench_book make --source <dir> --title "<title>" --profile <ops profile>
    app/py -m book2tree_app.workbench_book link --uid <uid> [--team]
    app/py -m book2tree_app.workbench_book messages [--uid <uid>] [--all]
    app/py -m book2tree_app.workbench_book answered <message id> --note "<what we did>"
    app/py -m book2tree_app.workbench_book remove --uid <uid>
    app/py -m book2tree_app.workbench_book list
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from book_to_tree import config, storage
from book_to_tree.review import tree_build
from book_to_tree.storage.keys import key_for

from book2tree_app.core import draft, history, to_check

#: The console's bucket: the source of every workbench book, read and never written.
INTERNAL_BUCKET = "book-to-tree"
NOT_APPROVED = "Our team's review has not approved this book:"


class _Stop(Exception):
    """A refusal or failure after the copy started: the copy is deleted."""


def s3_client(profile: str):
    """The ops profile's S3 client: it may read the internal bucket and write the customer one."""
    import boto3

    return boto3.Session(profile_name=profile).client("s3")


def open_customer_store():
    from book2tree_app.settings import load_settings
    from book2tree_app.store import open_store

    return open_store(load_settings())


def _settings():
    from book2tree_app.settings import load_settings

    return load_settings()


def _now() -> datetime:
    return datetime.now(UTC)


def _same_person():
    """Who is one human behind which console accounts: the console's own rule, as the publish job hands it."""
    from api.store import same_person

    return same_person


def _keys(client, bucket: str, prefix: Path) -> list[str]:
    out = []
    for page in client.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=f"{key_for(prefix)}/"):
        out += [obj["Key"] for obj in page.get("Contents", [])]
    return out


def _copy(client, keys: list[str], label: str) -> None:
    failed = []
    for key in keys:
        try:
            client.copy_object(Bucket=config.S3_BUCKET, Key=key, CopySource={"Bucket": INTERNAL_BUCKET, "Key": key})
        except Exception as exc:  # noqa: BLE001 - every failed key is counted and named, and stops the make
            failed.append(f"{key} ({type(exc).__name__}: {exc})")
    print(f"{label}: copied {len(keys) - len(failed)}, failed {len(failed)}")
    if failed:
        raise _Stop(f"{len(failed)} keys of {label} could not be copied, the first: {failed[0]}")


def _delete_copy(dir_name: str) -> None:
    for prefix in draft.book_prefixes(dir_name):
        for err in storage.delete_prefix(prefix):
            print(f"could not delete {key_for(prefix)}: {err}")
    for path in draft.book_files(dir_name):
        if storage.exists(path):
            storage.delete(path)


def _source_files(client, dir_name: str) -> list[str]:
    """The keys of `draft.book_files` the internal bucket holds."""
    wanted = {key_for(p) for p in draft.book_files(dir_name)}
    return sorted(k for p in draft.book_files(dir_name) for k in _keys(client, INTERNAL_BUCKET, p.parent)
                  if k in wanted)


def _print_questions(dir_name: str, items, reasons: dict[str, str]) -> None:
    from book2tree_app.core.labels import page_labels

    for kind, n in to_check.counts(items).items():
        print(f"{kind}: {n}")
    built = tree_build.stored(config.EXTRACTED_DIR / dir_name)
    people = built.individuals if built is not None else {}
    names = {pid: p.name for pid, p in people.items()}
    given = {pid: p.given for pid, p in people.items()}
    sexes = {pid: p.sex for pid, p in people.items()}
    labels = page_labels({s for i in items for s in i.pages})
    for item in items:
        who = ", ".join(names.get(pid, pid) for pid in to_check.named(item))
        line = [item.kind, to_check.question_text(item), to_check.why_text(item, names, given, sexes, labels), who]
        if item.key in reasons:
            line.append(reasons[item.key])
        print(" | ".join(line))


def make(args, store) -> int:
    from book2tree_app.links import link_url, new_link
    from book2tree_app.model import CustomerBook

    dir_name = args.source
    if store.book_by_dir(dir_name) is not None:
        print(f"A workbench book already uses {dir_name}; remove it first.")
        return 1
    if config.STORAGE_BACKEND != "s3":
        print("make copies between buckets: STORAGE_BACKEND must be s3.")
        return 1
    client = s3_client(args.profile)
    listed = {}
    for prefix in draft.book_prefixes(dir_name):
        listed[prefix] = _keys(client, INTERNAL_BUCKET, prefix)
        print(f"{key_for(prefix)}: {len(listed[prefix])}")
    files = _source_files(client, dir_name)
    for path in draft.book_files(dir_name):
        print(f"{key_for(path)}: {int(key_for(path) in files)}")
    if not args.apply:
        print("Dry run: nothing copied. Add --apply to make the book.")
        return 0

    extracted, ocr, images = draft.book_prefixes(dir_name)
    try:
        _copy(client, listed[extracted], key_for(extracted))
        _copy(client, files, "the place answers")
        refusals = draft.review_refusals(dir_name, same_person=_same_person())
        if refusals:
            print(NOT_APPROVED)
            for why in refusals:
                print(f"  {why}")
            raise _Stop("the review gate refused it")
        draft.check_source(dir_name)
        _copy(client, listed[ocr], key_for(ocr))
        _copy(client, listed[images], key_for(images))
        reasons: dict[str, str] = {}
        items = draft.make_draft(dir_name, reasons=reasons)
        _print_questions(dir_name, items, reasons)
        owner_key, owner_hash = new_link()
        team_key, team_hash = new_link()
        store.add_book(CustomerBook(uid=uuid4().hex, dir_name=dir_name, title=args.title,
                                    pages=len(listed[images]), link_hash=owner_hash, team_link_hash=team_hash,
                                    created_at=_now()))
    except Exception as exc:  # noqa: BLE001 - any failure deletes the copy and is named; nothing half-made stays
        _delete_copy(dir_name)
        print(f"Not made: {exc}. The copy was deleted and no book was added.")
        return 1
    settings = _settings()
    print(f"Owner's link: {link_url(settings, owner_key)}")
    print(f"Team link: {link_url(settings, team_key)}")
    return 0


def link(args, store) -> int:
    from book2tree_app.links import link_url, new_link
    from book2tree_app.model import OWNER, TEAM

    book = store.book_by_uid(args.uid)
    if book is None:
        print(f"No workbench book has uid {args.uid}.")
        return 1
    author = TEAM if args.team else OWNER
    if not args.apply:
        print(f"Dry run: would replace the {author}'s link of {book.title} and end their sessions.")
        return 0
    key, key_hash = new_link()
    store.replace_link(book.uid, key_hash, author=author)
    print(f"{'Team link' if args.team else "Owner's link"}: {link_url(_settings(), key)}")
    return 0


def messages(args, store) -> int:
    books = {b.uid: b for b in store.books()}
    for m in store.messages(args.uid, open_only=not args.all):
        b = books.get(m.book_uid)
        print(f"{m.id}  {b.title if b else '?'} ({m.book_uid})  {m.created_at.isoformat()}")
        print(f"  person: {m.person or 'none'}  page: {m.page or 'none'}")
        print(f"  {m.text}")
        if m.answered_at:
            print(f"  answered {m.answered_at.isoformat()}: {m.note}")
    return 0


def answered(args, store) -> int:
    if not args.apply:
        print(f"Dry run: would mark message {args.id} answered with: {args.note}")
        return 0
    if store.answer_message(args.id, args.note, _now()) is None:
        print(f"No message has id {args.id}.")
        return 1
    print(f"Message {args.id} answered.")
    return 0


def remove(args, store) -> int:
    book = store.book_by_uid(args.uid)
    if book is None:
        print(f"No workbench book has uid {args.uid}.")
        return 1
    prefixes = draft.book_prefixes(book.dir_name)
    if not args.apply:
        for prefix in prefixes:
            print(f"would delete {key_for(prefix)}: {len(storage.list_keys(prefix))}")
        return 0
    for prefix in prefixes:
        n = len(storage.list_keys(prefix))
        errors = storage.delete_prefix(prefix)
        print(f"{key_for(prefix)}: deleted {n - len(errors)}, failed {len(errors)}")
    for path in draft.book_files(book.dir_name):
        if storage.exists(path):
            storage.delete(path)
            print(f"{key_for(path)}: deleted")
    left = [key_for(p) for p in prefixes if storage.list_keys(p)]
    left += [key_for(p) for p in draft.book_files(book.dir_name) if storage.exists(p)]
    if left:
        print(f"Keys are still under {', '.join(left)}; the book was not removed.")
        return 1
    store.remove_book(book.uid)
    print(f"Removed {book.title} ({book.uid}).")
    return 0


def list_books(_args, store) -> int:
    for b in store.books():
        lines = history.active(store.changes(b.uid))
        owner = sum(c.author == "owner" for c in lines)
        print(f"{b.uid}  {b.title}  {b.dir_name}  {b.created_at.date().isoformat()}  "
              f"changes: {owner} owner, {len(lines) - owner} team  "
              f"open messages: {len(store.messages(b.uid, open_only=True))}")
    return 0


def main(argv: list[str] | None = None) -> int:
    from book2tree_app.settings import assert_customer_environment

    parser = argparse.ArgumentParser(prog="app/py -m book2tree_app.workbench_book", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("make")
    p.add_argument("--source", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--profile", required=True)
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("link")
    p.add_argument("--uid", required=True)
    p.add_argument("--team", action="store_true")
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("messages")
    p.add_argument("--uid", default=None)
    p.add_argument("--all", action="store_true")
    p = sub.add_parser("answered")
    p.add_argument("id")
    p.add_argument("--note", required=True)
    p.add_argument("--apply", action="store_true")
    p = sub.add_parser("remove")
    p.add_argument("--uid", required=True)
    p.add_argument("--apply", action="store_true")
    sub.add_parser("list")
    args = parser.parse_args(argv)

    assert_customer_environment(bucket=config.S3_BUCKET, backend=config.STORAGE_BACKEND,
                                console_db_url=config.database_url(), dotenv_path=config.DOTENV_PATH)
    store = open_customer_store()
    return {"make": make, "link": link, "messages": messages, "answered": answered, "remove": remove,
            "list": list_books}[args.command](args, store)


if __name__ == "__main__":
    sys.exit(main())
