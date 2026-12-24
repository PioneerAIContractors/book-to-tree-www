"""The workbench's read routes — Task 6b (D17, D23, D29, D34): people, search, questions, pages and the
history, each behind the session's own book."""

from __future__ import annotations

from datetime import datetime

import pytest

from book2tree_app.core import words
from tests.books import NOW_ISO, make_book, open_with
from tests.wb_fixture import C1, C2, ES, FL, GL, GS, HO, HY, ITEMS, J141, UN, make_workbench_book

NOW = datetime.fromisoformat(NOW_ISO)
WORKBENCH_ROUTES = ["/workbench", "/search?q=x", f"/people/{GS}", f"/people/{GS}/entries",
                    f"/compare?a={GL}&b={GS}", "/pages", "/pages/050", "/changes", "/together", "/places?q=x"]
UID = "b" * 32


@pytest.fixture
def ann_book(app_store):
    make_workbench_book("ann")
    book = make_book(uid="a" * 32, dir_name="ann", link_hash="ann-owner", team_link_hash="ann-team")
    app_store.add_book(book)
    return book


@pytest.fixture
def wb(client, app_store):
    make_workbench_book("wb")
    open_with(client, app_store, uid=UID, dir_name="wb")
    return client


def get(client, suffix):
    r = client.get(f"/api/books/{UID}{suffix}")
    assert r.status_code == 200, r.text
    return r.json()


def person(client, pid):
    return get(client, f"/people/{pid}")


@pytest.mark.parametrize("suffix", WORKBENCH_ROUTES)
def test_someone_elses_workbench_reads_as_missing(wb, ann_book, suffix):
    other = wb.get(f"/api/books/{ann_book.uid}{suffix}")
    unknown = wb.get(f"/api/books/{'0' * 32}{suffix}")
    assert other.status_code == unknown.status_code == 404 and other.json() == unknown.json()


@pytest.mark.parametrize("suffix", WORKBENCH_ROUTES)
def test_every_answer_carries_the_build(wb, suffix):
    assert set(get(wb, suffix)["build"]) == {"building", "builtThrough", "latest", "error"}


def test_a_person_shows_at_most_three_questions_about_their_family(wb):
    q = person(wb, GS)["questions"]
    assert q["about"] == "Oscar Fenwick"
    assert [i["key"] for i in q["items"]] == [ITEMS[0].key, ITEMS[1].key, ITEMS[3].key]


def test_a_question_answered_is_not_shown(wb, app_store):
    app_store.add_change(UID, author="owner", kind="not_same", params={"a": GL, "b": GS}, label="", page="",
                         item=ITEMS[0].key, now=NOW)
    assert ITEMS[0].key not in [i["key"] for i in person(wb, GS)["questions"]["items"]]


def test_a_question_whose_person_is_left_out_is_not_shown(wb, app_store):
    app_store.add_change(UID, author="owner", kind="leave_out", params={"people": [HY]}, label="", page="",
                         item="", now=NOW)
    assert ITEMS[1].key not in [i["key"] for i in person(wb, GS)["questions"]["items"]]
    assert person(wb, HY)["leftOut"] == 1


def test_a_pair_card_quotes_each_line_with_who_they_are(wb):
    item = person(wb, GS)["questions"]["items"][0]
    assert item["question"] == "Is this the same person?"
    assert [q["label"] for q in item["quotes"]] == ["47", "50"]
    assert item["quotes"][0]["caption"]["line"] == "son of Henry Amos Fenwick and Ada Moss"
    assert item["quotes"][1]["caption"]["line"] == "husband of Ida Marsh, father of Lena and 1 more"
    # As the spec's question cards: a child the list names by first name, an own entry by the name printed whole.
    assert [q["marks"] for q in item["quotes"]] == [["Oscar"], ["Oscar Fenwick"]]
    assert [a["label"] for a in item["answers"]] == ["Yes, same person", "No, two people", "Not sure, skip"]
    assert item["state"] == "open" and [p["first"] for p in item["people"]] == ["Oscar", "Oscar"]


def test_the_mention_card_shows_on_the_anchors_page(wb):
    item = person(wb, GS)["questions"]["items"][1]
    assert item["question"] == "Family, or only mentioned?"
    assert item["why"] == ("Page 50 mentions two pallbearers in Oscar's entry. "
                           "We don't think they are part of your family.")
    [quote] = item["quotes"]
    assert quote["marks"] == ["Barlow", "Crane"] and quote["caption"] is None


def test_born_is_always_a_fact(wb):
    facts = person(wb, GS)["facts"]
    assert facts[0] == {"kind": "born", "date": "", "place": "", "spouse": "", "page": None, "quote": None}
    died = next(f for f in facts if f["kind"] == "died")
    quote = died.pop("quote")
    assert died == {"kind": "died", "date": "about 1920", "place": "Ohio", "spouse": "",
                    "page": {"scan": "050", "label": "50"}}
    assert quote["marks"] == ["about 1920", "Ohio"] and quote["scan"] == "050"
    assert next(f for f in facts if f["kind"] == "married")["spouse"] == "Ida Marsh"


def test_a_person_names_their_family(wb):
    p = person(wb, GS)
    assert (p["name"], p["first"], p["sex"], p["life"]) == ("Oscar Fenwick", "Oscar", "M", "died about 1920")
    assert [s["name"] for s in p["spouses"]] == ["Ida Marsh"]
    assert {c["id"]: c["printed"] for c in p["children"]} == {ES: True, UN: False}
    assert p["entries"] == 1 and p["leftOut"] is None
    assert p["quote"]["marks"] == ["Oscar Fenwick"] and p["quote"]["caption"] is None
    assert person(wb, J141)["entries"] == 3


def test_an_unknown_person_is_404(wb):
    r = wb.get(f"/api/books/{UID}/people/nobody")
    assert r.status_code == 404 and r.json() == {"detail": "That person is not in your tree any more."}


def test_search_finds_names_places_years_and_page_labels(wb):
    def ids(q):
        return {p["id"] for p in get(wb, f"/search?q={q}")["people"]}

    assert {GL, GS} <= ids("oscar")
    assert ids("Ohio") == {GS, C2}
    assert ids("1920") == {GS}
    assert {J141, HO} <= ids("244") and GS not in ids("244")


def test_search_puts_people_with_one_name_together(wb):
    rows = get(wb, "/search?q=brown")["people"]
    assert [r["id"] for r in rows] == [C1, C2]


def test_search_pages(wb):
    body = get(wb, "/search?q=&offset=1&limit=2")
    assert len(body["people"]) == 2 and body["total"] == 17


def test_search_rows_read_as_the_spec(wb):
    [row] = [r for r in get(wb, "/search?q=oscar fenwick")["people"] if r["id"] == GS]
    assert row["line"] == "died about 1920 · husband of Ida Marsh"


def test_the_pages_in_scan_order(wb):
    pages = get(wb, "/pages")["pages"]
    assert [p["scan"] for p in pages][:4] == ["010", "020", "047", "050"]
    assert pages[3] == {"scan": "050", "label": "50"}


def test_a_page_holds_its_lines_and_people(wb):
    page = get(wb, "/pages/050")
    assert page["lines"][0].startswith("3. Oscar Fenwick")
    assert [r["id"] for r in page["rows"]][:3] == [GS, FL, ES]
    assert page["prev"] == {"scan": "047", "label": "47"} and page["next"] == {"scan": "060", "label": "60"}


def test_a_page_we_could_not_read_has_no_lines(wb):
    assert get(wb, "/pages/060")["lines"] is None


def test_an_unknown_page_is_404(wb):
    r = wb.get(f"/api/books/{UID}/pages/999")
    assert r.status_code == 404 and r.json() == {"detail": "No such page."}


def test_together_lists_most_places_first_with_no_total(wb):
    body = get(wb, "/together")
    assert [p["id"] for p in body["people"]] == [J141, "010-1-GEN"]
    assert body["next"] is None and "total" not in body
    assert len(body["people"][0]["places"]) == 3


def test_together_pages_by_cursor(wb):
    first = get(wb, "/together?limit=1")
    assert [p["id"] for p in first["people"]] == [J141] and first["next"]
    second = get(wb, f"/together?limit=1&after={first['next']}")
    assert [p["id"] for p in second["people"]] == ["010-1-GEN"] and second["next"] is None


def test_together_leaves_out_people_from_one_place(wb):
    assert GS not in [p["id"] for p in get(wb, "/together")["people"]]


def test_a_place_carries_its_caption_and_own_entry(wb):
    body = get(wb, f"/people/{J141}/entries")
    assert body["person"] == {"id": J141, "name": "Jasper Hollis", "first": "Jasper", "sex": "M"}
    p = body["places"][1]
    assert p["label"] == "244" and p["caption"] == "a child of Jasper Otis Hollis and Nora Belle Quist"
    assert p["ownEntry"] == {"id": HO, "name": "Jasper Reed Hollis", "sex": "M"}
    assert (p["person"], p["personName"], p["personPlaces"]) == (J141, "Jasper Hollis", 3)
    assert body["places"][0]["caption"] == "named on this page" and body["places"][0]["ownEntry"] is None


def test_places_search_finds_an_entry_anywhere_in_the_book(wb):
    body = get(wb, "/places?q=jasper")
    assert body["total"] == 5
    assert [p["label"] for p in body["places"]][:2] == ["244", "141"]
    assert {p["entry"] for p in get(wb, "/places?q=50")["places"]} >= {GS, FL}


def test_compare_is_a_same_person_card(wb):
    item = get(wb, f"/compare?a={C1}&b={C2}")
    assert (item["kind"], item["key"], item["question"]) == ("same_person_as", "", "Is this the same person?")
    assert [q["label"] for q in item["quotes"]] == ["60", "61"]
    assert [a["key"] for a in item["answers"]] == ["same", "not_same", "skip"]


def test_workbench_offers_the_newest_undo(wb, app_store):
    assert get(wb, "/workbench")["undo"] is None
    app_store.add_change(UID, author="owner", kind="not_same", params={"a": C1, "b": C2}, label="You said …",
                         page="060", item="", now=NOW)
    undo = get(wb, "/workbench")["undo"]
    assert undo["seq"] == 1 and undo["canUndo"] is True and undo["label"] == "You said …"


def test_changes_newest_first(wb, app_store):
    for seq in (1, 2):
        app_store.add_change(UID, author="owner", kind="not_same", params={"a": C1, "b": C2}, label=f"l{seq}",
                             page="", item="", now=NOW)
    app_store.undo_changes(UID, [1], NOW)
    changes = get(wb, "/changes")["changes"]
    assert [c["seq"] for c in changes] == [2, 1]
    assert changes[1]["canUndo"] is False and changes[1]["undoneAt"]
    assert set(changes[0]) == {"seq", "author", "kind", "label", "page", "at", "undoneAt", "failed", "canUndo"}


def test_every_shown_string_is_in_the_owner_words(wb):
    shown: list[str] = []
    for pid in (GS, GL, FL, ES, HY, J141, HO, C1):
        p = person(wb, pid)
        shown += [p["life"], p["questions"]["about"]]
        shown += [f"{f['kind']} {f['date']} {f['place']}" for f in p["facts"]]
        for item in p["questions"]["items"]:
            shown += [item["question"], item["why"], item["effect"], item["banner"]]
            shown += [a["label"] for a in item["answers"]]
            shown += [q["caption"]["line"] for q in item["quotes"] if q["caption"]]
    shown += [r["line"] for r in get(wb, "/search?q=")["people"]]
    shown += [p["caption"] for p in get(wb, f"/people/{J141}/entries")["places"]]
    assert [(s, words.problems(s)) for s in shown if words.problems(s)] == []
