"""The store contract both CustomerStore implementations meet (Task 1c).

`test_store.py` runs it on the memory store; `test_store_pg_live.py` runs the same functions on
PgCustomerStore when CUSTOMER_TEST_DATABASE_URL is set.
"""

from __future__ import annotations

import threading
from datetime import timedelta

from tests.books import UID, make_book


def contract_book_round_trip(store, now):
    store.add_book(make_book())
    assert store.book_by_uid(UID).title == "The Fenwick Family History"
    assert store.book_by_dir("Fenwick_History").uid == UID
    assert store.book_by_link("owner-hash") == (store.book_by_uid(UID), "owner")
    assert store.book_by_link("team-hash")[1] == "team"
    assert store.book_by_link("nothing") is None


def contract_books_newest_first(store, now):
    store.add_book(make_book())
    store.add_book(make_book(uid="b" * 32, dir_name="Other", link_hash="o2", team_link_hash="t2",
                             created_at=now + timedelta(days=1)))
    assert [b.uid for b in store.books()] == ["b" * 32, UID]


def contract_removing_a_book_ends_its_sessions_changes_and_messages(store, now):
    store.add_book(make_book())
    store.put_session("tok", UID, "owner", now + timedelta(days=1))
    store.add_change(UID, author="owner", kind="not_same", params={"a": "P1", "b": "P2"}, label="x", page="",
                     item="", now=now)
    store.add_message(UID, person="", page="", text="hello", now=now)
    store.remove_book(UID)
    assert store.book_by_uid(UID) is None and store.session_of("tok", now) is None
    assert store.changes(UID) == [] and store.messages(UID) == []


def contract_change_seqs_never_repeat(store, now):
    store.add_book(make_book())

    def add():
        for _ in range(20):
            store.add_change(UID, author="owner", kind="not_same", params={"a": "P1", "b": "P2"}, label="x",
                             page="", item="", now=now)

    threads = [threading.Thread(target=add) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert [c.seq for c in store.changes(UID)] == list(range(1, 41))
    assert store.book_by_uid(UID).edits == 40


def contract_a_change_keeps_its_author_and_params(store, now):
    store.add_book(make_book())
    c = store.add_change(UID, author="team", kind="set_parents", params={"children": ["E"], "father": "G"},
                         label="Our team fixed E's parents.", page="0034", item="", now=now)
    got = store.changes(UID)[0]
    assert (c.seq, got.author, got.params, got.page, got.made, got.undone_at) == (
        1, "team", {"children": ["E"], "father": "G"}, "0034", (), None)


def contract_an_undo_alone_moves_edits(store, now):
    store.add_book(make_book())
    store.add_change(UID, author="owner", kind="not_same", params={"a": "P1", "b": "P2"}, label="x", page="",
                     item="", now=now)
    store.set_built(UID, 1, 1, "")
    assert store.books_behind() == []
    assert store.undo_changes(UID, [1], now) == [1]
    assert store.books_behind() == [UID]
    assert store.undo_changes(UID, [1], now) == []          # already undone: nothing
    assert store.changes(UID)[0].undone_at == now


def contract_fail_and_made(store, now):
    store.add_book(make_book())
    store.add_change(UID, author="owner", kind="split", params={"person": "W", "apart": ["W2"]}, label="x",
                     page="", item="", now=now)
    store.set_made(UID, 1, ("W2",))
    store.fail_changes(UID, [1], "This change could not be made.")
    c = store.changes(UID)[0]
    assert (c.made, c.failed) == (("W2",), "This change could not be made.")
    assert store.book_by_uid(UID).edits == 2


def contract_set_built_records_the_error(store, now):
    store.add_book(make_book())
    store.set_built(UID, 3, 4, "boom")
    b = store.book_by_uid(UID)
    assert (b.built_seq, b.built_edits, b.build_error) == (3, 4, "boom")


def contract_replace_link_ends_only_that_authors_sessions(store, now):
    store.add_book(make_book())
    store.put_session("own", UID, "owner", now + timedelta(days=1))
    store.put_session("tm", UID, "team", now + timedelta(days=1))
    store.replace_link(UID, "new-owner-hash", author="owner")
    assert store.session_of("own", now) is None and store.session_of("tm", now)[1] == "team"
    assert store.book_by_link("new-owner-hash")[1] == "owner" and store.book_by_link("owner-hash") is None


def contract_a_session_expires_and_can_be_deleted(store, now):
    store.add_book(make_book())
    store.put_session("tok", UID, "owner", now + timedelta(days=30))
    assert store.session_of("tok", now + timedelta(days=29))[0].uid == UID
    assert store.session_of("tok", now + timedelta(days=31)) is None
    store.put_session("tok2", UID, "owner", now + timedelta(days=30))
    store.delete_session("tok2")
    assert store.session_of("tok2", now) is None


def contract_attempts_count_since(store, now):
    for i in range(3):
        store.add_attempt("open", "1.2.3.4", now - timedelta(minutes=i * 40))
    assert store.count_attempts("open", "1.2.3.4", now - timedelta(hours=1)) == 2
    assert store.count_attempts("open", "5.6.7.8", now - timedelta(hours=1)) == 0


def contract_messages_newest_first_and_answered(store, now):
    store.add_book(make_book())
    first = store.add_message(UID, person="P1", page="0034", text="one", now=now)
    second = store.add_message(UID, person="", page="", text="two", now=now + timedelta(minutes=1))
    assert [m.id for m in store.messages(UID)] == [second.id, first.id]
    assert [m.id for m in store.messages()] == [second.id, first.id]
    got = store.answer_message(first.id, "fixed the date", now + timedelta(hours=1))
    assert (got.answered_at, got.note) == (now + timedelta(hours=1), "fixed the date")
    assert [m.id for m in store.messages(UID, open_only=True)] == [second.id]
    assert store.count_messages(UID, now) == 2
    assert store.answer_message("nope", "x", now) is None


CONTRACT = [v for k, v in sorted(globals().items()) if k.startswith("contract_")]
