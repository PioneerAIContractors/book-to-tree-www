"""Changes, undo and Tell us — Task 6c (D21, D33): a line written with the session's author and its plain
label, a build asked for, an undo that asks before taking later lines with it, and a message to our team."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from book2tree_app.core import history
from tests.books import H, make_book, open_with
from tests.wb_fixture import C1, C2, GL, GS, HO, HY, ITEMS, J141, J244, make_workbench_book

UID = "b" * 32
WRITE_ROUTES = [("/changes", {"kind": "not_same", "params": {"a": C1, "b": C2}}), ("/changes/1/undo", {}),
                ("/messages", {"text": "x"}), ("/messages/x/answered", {"note": "x"})]


class FakeBuilds:
    def __init__(self):
        self.requested: list[str] = []
        self.unchanged_calls: list[str] = []

    def request(self, uid):
        self.requested.append(uid)

    def unchanged(self, uid):
        self.unchanged_calls.append(uid)

    def state(self, book):
        return {"building": False, "builtThrough": book.built_edits, "latest": book.edits, "error": ""}


@pytest.fixture
def builds(client):
    fake = FakeBuilds()
    client.app.state.builds = fake
    return fake


def _open(client, app_store, author):
    make_workbench_book("wb")
    open_with(client, app_store, author=author, uid=UID, dir_name="wb")
    return client


@pytest.fixture
def owner(client, app_store, builds):
    return _open(client, app_store, "owner")


@pytest.fixture
def team(client, app_store, builds):
    return _open(client, app_store, "team")


@pytest.fixture
def ann_book(app_store):
    make_workbench_book("ann")
    book = make_book(uid="a" * 32, dir_name="ann", link_hash="ann-owner", team_link_hash="ann-team")
    app_store.add_book(book)
    return book


def post(client, suffix, body):
    return client.post(f"/api/books/{UID}{suffix}", json=body, headers=H)


@pytest.mark.parametrize("suffix,body", WRITE_ROUTES)
def test_someone_elses_book_takes_no_change(owner, ann_book, app_store, suffix, body):
    other = owner.post(f"/api/books/{ann_book.uid}{suffix}", json=body, headers=H)
    unknown = owner.post(f"/api/books/{'0' * 32}{suffix}", json=body, headers=H)
    assert other.status_code == unknown.status_code == 404 and other.json() == unknown.json()
    assert app_store.changes(ann_book.uid) == [] and app_store.messages(ann_book.uid) == []


def test_a_write_needs_the_header(owner):
    r = owner.post(f"/api/books/{UID}/changes", json=WRITE_ROUTES[0][1])
    assert r.status_code == 403


def test_an_owner_session_cannot_send_a_team_kind(owner, app_store):
    r = post(owner, "/changes", {"kind": "set_parents", "params": {"children": [GL], "father": GS, "mother": ""}})
    assert r.status_code == 400 and r.json() == {"detail": "That cannot be changed here."}
    assert app_store.changes(UID) == []


def test_a_team_session_writes_team_lines(team, app_store, builds):
    r = post(team, "/changes", {"kind": "set_parents", "params": {"children": [GL], "father": GS, "mother": ""}})
    assert r.status_code == 201
    [line] = app_store.changes(UID)
    assert line.author == "team" and line.label.startswith("Our team fixed")
    assert builds.requested == [UID]


def test_a_change_is_written_labelled_and_built(owner, app_store, builds):
    r = post(owner, "/changes", {"kind": "edit_person", "params": {"person": GS, "fields": {"birth_date": "1850"}}})
    assert r.status_code == 201
    body = r.json()
    assert body["change"]["label"] == "You fixed Oscar Fenwick's birth date (page 50)."
    assert body["change"]["author"] == "owner" and body["change"]["page"] == "050"
    assert body["build"]["latest"] == 1
    assert builds.requested == [UID]


def test_not_same_and_answer_request_no_build(owner, app_store, builds):
    r = post(owner, "/changes", {"kind": "not_same", "params": {"a": GL, "b": GS, "answer": "not_same"},
                                 "item": ITEMS[0].key})
    assert r.status_code == 201
    assert r.json()["change"]["label"] == "You said Oscar and Oscar Fenwick are two people."
    r = post(owner, "/changes", {"kind": "answer", "params": {"answer": "keep"}, "item": ITEMS[1].key})
    assert r.status_code == 201
    assert r.json()["change"]["label"] == ("You answered \u201cFamily, keep them\u201d to "
                                           "\u201cFamily, or only mentioned?\u201d.")
    assert builds.requested == []
    assert builds.unchanged_calls == [UID, UID]
    assert history.answered(app_store.changes(UID)) == {ITEMS[0].key: "not_same", ITEMS[1].key: "keep"}


def test_an_unknown_question_is_refused(owner, app_store):
    r = post(owner, "/changes", {"kind": "answer", "params": {"answer": "keep"}, "item": "nope"})
    assert r.status_code == 400 and app_store.changes(UID) == []


def test_an_owner_moves_a_place(owner, app_store, builds):
    r = post(owner, "/changes", {"kind": "move_entry", "params": {"person": J141, "entries": [J244], "to": HO}})
    assert r.status_code == 201
    [line] = app_store.changes(UID)
    assert (line.author, line.label, line.page) == ("owner", "You moved Jasper on page 244 to Jasper Reed Hollis.",
                                                    "244")
    assert builds.requested == [UID]


def test_a_refusal_is_400_in_the_owner_words(owner):
    r = post(owner, "/changes", {"kind": "join", "params": {"people": [GS]}})
    assert r.status_code == 400 and r.json() == {"detail": history.TWO_DIFFERENT}
    r = post(owner, "/changes", {"kind": "leave_out", "params": {"people": ["nobody"]}})
    assert r.json() == {"detail": history.NOT_IN_TREE}


def test_a_left_out_person_cannot_be_changed(owner):
    assert post(owner, "/changes", {"kind": "leave_out", "params": {"people": [HY]}}).status_code == 201
    r = post(owner, "/changes", {"kind": "edit_person", "params": {"person": HY, "fields": {"name": "Hays"}}})
    assert r.status_code == 400 and r.json() == {"detail": history.LEFT_OUT}


def test_undo_with_dependents_asks_first_then_undoes_both(team, app_store, builds):
    r = post(team, "/changes", {"kind": "add_person", "params": {"page": "050", "fields": {"name": "Mary Fenwick"},
                                                                  "father": GS}})
    assert r.status_code == 201
    assert app_store.changes(UID)[0].made == ("added-1-0",)
    assert post(team, "/changes", {"kind": "not_same", "params": {"a": "added-1-0", "b": C1}}).status_code == 201
    r = post(team, "/changes/1/undo", {"withDependents": False})
    assert r.status_code == 409 and [d["seq"] for d in r.json()["dependents"]] == [2]
    assert r.json()["detail"] == "Undoing this also undoes 1 later change that depends on it."
    assert app_store.changes(UID)[0].undone_at is None
    r = post(team, "/changes/1/undo", {"withDependents": True})
    assert r.status_code == 200 and r.json()["undone"] == [1, 2]
    assert builds.requested[-1] == UID


def test_an_undone_or_unknown_line_is_refused(owner):
    assert post(owner, "/changes/9/undo", {}).json() == {"detail": "No such change."}
    post(owner, "/changes", {"kind": "not_same", "params": {"a": C1, "b": C2}})
    assert post(owner, "/changes/1/undo", {}).status_code == 200
    r = post(owner, "/changes/1/undo", {})
    assert r.status_code == 409 and r.json() == {"detail": "This change was already undone."}


def test_a_failed_line_cannot_be_undone(owner, app_store):
    post(owner, "/changes", {"kind": "leave_out", "params": {"people": [HY]}})
    app_store.fail_changes(UID, [1], "the build broke")
    r = post(owner, "/changes/1/undo", {"withDependents": True})
    assert r.status_code == 409 and r.json() == {"detail": "This change could not be made."}
    [line] = app_store.changes(UID)
    assert line.failed and line.undone_at is None


def test_a_line_that_changes_nothing_keeps_a_current_book_current(client, app_store, settings):
    """The real queue, with a recording build: a built book, then not_same, is current with no build (F1)."""
    from book2tree_app.builds import BuildQueue

    ran = []

    def run(uid):
        """What the real child does on success: the book is built through its newest line."""
        ran.append(uid)
        book = app_store.book_by_uid(uid)
        app_store.set_built(uid, max(c.seq for c in app_store.changes(uid)), book.edits, "")
        return True, ""

    queue = BuildQueue(app_store, settings, run=run)
    client.app.state.builds = queue
    queue.start()
    _open(client, app_store, "owner")
    post(client, "/changes", {"kind": "leave_out", "params": {"people": [HY]}})
    queue.drain(5)
    assert ran == [UID]
    r = post(client, "/changes", {"kind": "not_same", "params": {"a": C1, "b": C2}})
    assert r.status_code == 201
    build = r.json()["build"]
    assert build["builtThrough"] == build["latest"] == 2 and not build["building"]
    queue.drain(5)
    assert ran == [UID]


def test_the_owner_can_undo_a_team_line(owner, app_store, builds):
    app_store.add_change(UID, author="team", kind="leave_out", params={"people": [HY]}, label="Our team fixed …",
                         page="050", item="", now=datetime.now(UTC))
    r = post(owner, "/changes/1/undo", {"withDependents": False})
    assert r.status_code == 200 and r.json()["undone"] == [1]
    assert builds.requested == [UID]


def test_a_message_keeps_the_person_and_page(owner, app_store):
    r = post(owner, "/messages", {"text": "  Oscar is my great-grandfather.  ", "person": GS, "page": "050"})
    assert r.status_code == 201
    [m] = app_store.messages(UID)
    assert m.id == r.json()["id"] and m.text == "Oscar is my great-grandfather."
    assert m.person == f"Oscar Fenwick ({GS})" and m.page == "50"


def test_a_message_about_an_unknown_person_or_page_is_refused(owner):
    assert post(owner, "/messages", {"text": "hi", "person": "nobody"}).json() == {"detail": history.NOT_IN_TREE}
    assert post(owner, "/messages", {"text": "hi", "page": "999"}).json() == {"detail": "No such page."}


def test_the_21st_message_in_a_day_is_refused(owner, app_store):
    for _ in range(20):
        app_store.add_message(UID, person="", page="", text="x", now=datetime.now(UTC) - timedelta(hours=1))
    r = post(owner, "/messages", {"text": "one more"})
    assert r.status_code == 429 and r.json() == {"detail": "You have sent 20 messages today. Write again tomorrow."}


def test_an_empty_or_long_message_is_refused(owner):
    r = post(owner, "/messages", {"text": "   "})
    assert r.status_code == 400 and r.json() == {"detail": "Write a few words first."}
    r = post(owner, "/messages", {"text": "x" * 2001})
    assert r.status_code == 400 and r.json() == {"detail": "That is too long. Keep it under 2,000 characters."}


# ── our team's answers ──────────────────────────────────────────────────────────────────────
def get(client, suffix):
    return client.get(f"/api/books/{UID}{suffix}", headers=H)


def _sent(app_store, text, *, person="", page="", minutes_ago=0):
    return app_store.add_message(UID, person=person, page=page, text=text,
                                 now=datetime.now(UTC) - timedelta(minutes=minutes_ago))


def test_the_messages_list_newest_first_with_the_person_and_page_to_open(owner, app_store):
    post(owner, "/messages", {"text": "Oscar is my great-grandfather.", "person": GS, "page": "050"})
    _sent(app_store, "An older one.", minutes_ago=30)
    first, second = get(owner, "/messages").json()["messages"]
    assert first["text"] == "Oscar is my great-grandfather."
    assert first["person"] == {"id": GS, "name": "Oscar Fenwick"} and first["page"] == {"scan": "050", "label": "50"}
    assert first["answeredAt"] is None and first["note"] == ""
    assert second["text"] == "An older one." and second["person"] is None and second["page"] is None


def test_someone_gone_from_the_tree_keeps_the_name_the_message_was_sent_with(owner, app_store):
    _sent(app_store, "x", person="Ann Pell (nobody)", page="999")
    [m] = get(owner, "/messages").json()["messages"]
    assert m["person"] == {"id": "", "name": "Ann Pell"} and m["page"] == {"scan": "", "label": "999"}


def test_our_team_answers_a_message_and_the_owner_reads_the_answer(team, app_store):
    m = _sent(app_store, "His death year is 1921.", person=f"Oscar Fenwick ({GS})", page="50")
    r = post(team, f"/messages/{m.id}/answered", {"note": "  Changed it to 1921.  "})
    assert r.status_code == 200
    body = r.json()["message"]
    assert body["note"] == "Changed it to 1921." and body["answeredAt"]
    [stored] = app_store.messages(UID)
    assert stored.note == "Changed it to 1921." and stored.answered_at is not None


def test_the_owner_sees_our_teams_answer(owner, app_store):
    m = _sent(app_store, "His death year is 1921.")
    app_store.answer_message(m.id, "Changed it to 1921.", datetime.now(UTC))
    [row] = get(owner, "/messages").json()["messages"]
    assert row["note"] == "Changed it to 1921." and row["answeredAt"]


def test_only_our_team_answers_and_only_with_a_few_words(owner, app_store):
    m = _sent(app_store, "x")
    r = post(owner, f"/messages/{m.id}/answered", {"note": "done"})
    assert r.status_code == 403 and r.json() == {"detail": "Only our team can answer a message."}
    assert app_store.messages(UID)[0].answered_at is None


def test_an_answer_needs_words_and_a_message_of_this_book(team, app_store, ann_book):
    m = _sent(app_store, "x")
    r = post(team, f"/messages/{m.id}/answered", {"note": "   "})
    assert r.status_code == 400 and r.json() == {"detail": "Write what our team did first."}
    r = post(team, f"/messages/{m.id}/answered", {"note": "x" * 2001})
    assert r.status_code == 400
    theirs = app_store.add_message(ann_book.uid, person="", page="", text="y", now=datetime.now(UTC))
    r = post(team, f"/messages/{theirs.id}/answered", {"note": "done"})
    assert r.status_code == 404 and r.json() == {"detail": "No such message."}
    assert app_store.messages(ann_book.uid)[0].answered_at is None


def test_the_workbench_counts_open_messages_for_our_team_only(client, app_store, builds):
    _open(client, app_store, "team")
    _sent(app_store, "open")
    done = _sent(app_store, "answered")
    app_store.answer_message(done.id, "ok", datetime.now(UTC))
    assert get(client, "/workbench").json()["messages"] == 1


def test_the_owners_workbench_has_no_count(owner, app_store):
    _sent(app_store, "open")
    assert "messages" not in get(owner, "/workbench").json()
