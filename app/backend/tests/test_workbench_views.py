"""The workbench's views of a book — Task 6b: who a person is in one line, the quotes from the page, and the
entries read the merge's way."""

from __future__ import annotations

import pytest
from book_to_tree import config, storage

from book2tree_app import workbench_views as wv
from tests.wb_fixture import C1, C2, ES, FL, G1, GL, GS, HO, HY, J141, J244, UN, make_workbench_book

DIR = "wb"


@pytest.fixture
def view():
    make_workbench_book(DIR)
    return wv.build_view(DIR)


def test_relation_line_names_the_parents(view):
    assert wv.relation_line(view, GL) == "son of Henry Amos Fenwick and Ada Moss"


def test_relation_line_falls_back_to_the_spouse_then_the_children(view):
    assert wv.relation_line(view, GS) == "husband of Ida Marsh"
    assert wv.relation_line(view, C1) == ""


def test_who_line_joins_spouse_and_children(view):
    assert wv.who_line(view, GS) == "husband of Ida Marsh, father of Lena and 1 more"
    assert wv.who_line(view, GL) == "son of Henry Amos Fenwick and Ada Moss"
    assert wv.who_line(view, HY) == ""  # nothing known: the quote it captions already names its page


def test_person_row_reads_as_the_spec(view):
    row = wv.person_row(view, GS)
    assert row == {"id": GS, "name": "Oscar Fenwick", "line": "died about 1920 · husband of Ida Marsh",
                   "page": "50", "group": "oscar fenwick"}
    # Nothing known but the page: no line, for the row shows its page beside the name already.
    assert wv.person_row(view, C2)["line"] == "" and wv.person_row(view, C2)["page"] == "61"


def test_a_quote_is_the_paragraph_holding_the_mark(view):
    q = wv.quote(view, "050", ["Barlow", "Crane"])
    assert q == {"scan": "050", "label": "50", "text": "Pallbearers at his funeral were Barlow and Crane.",
                 "marks": ["Barlow", "Crane"], "focus": None, "caption": None}


def _marked(q):
    return q["text"][q["focus"][0]:q["focus"][1]], q["text"][:q["focus"][0]]


def test_two_entries_with_one_name_on_a_page_each_quote_their_own_line():
    page = ["Amos Reed, b. 1800, of Clinton. Ida Reed, b. 1825. Amos Reed, b. 1845, Clinton."]
    first, second = {"id": "a", "name": "Amos Reed"}, {"id": "b", "name": "Amos Reed"}
    on_page = [first, {"id": "i", "name": "Ida Reed"}, second]
    assert wv.own_place(page, on_page, first) == ("Amos Reed", (0, 0, 9))
    assert wv.own_place(page, on_page, second) == ("Amos Reed", (0, 51, 60))
    # A third entry of the name, with the page printing it twice, takes the last place it is printed.
    assert wv.own_place(page, [*on_page, {"id": "c", "name": "Amos Reed"}], {"id": "c", "name": "Amos Reed"})[1] \
        == (0, 51, 60)


WARREN_PAGE = ["Pennsylvania, and died 1820 at Lebanon, Warren Co., Ohio. He married Grace Dowd. "
               "In 1824 Warren removed with his family to CLINTON COUNTY, and Clinton Pell went with them."]


def test_a_name_that_is_also_a_county_quotes_the_man_not_the_county():
    warren = {"id": "w", "name": "Warren"}
    mark, at = wv.own_place(WARREN_PAGE, [{"id": "g", "name": "Grace Dowd"}, warren], warren)
    assert mark == "Warren" and WARREN_PAGE[0][at[1]:at[1] + 15] == "Warren removed "
    # "Clinton County", printed in capitals, is a county too; "Clinton Pell" is the man.
    clinton = {"id": "c", "name": "Clinton"}
    assert WARREN_PAGE[0][wv.own_place(WARREN_PAGE, [clinton], clinton)[1][1]:][:12] == "Clinton Pell"
    long = ["He died at Lebanon, Warren Co., Ohio. " + "He farmed. " * 40 + "In 1824 Warren removed west."]
    q = wv.quote_of_text("011", "11", long, ["Warren"], None)
    assert "Warren removed" in q["text"] and "Warren Co." not in q["text"]
    # Only a county of the name on the page: it is still quoted, as before.
    page = ["He died at Lebanon, Warren Co., Ohio."]
    assert wv.own_place(page, [warren], warren)[1] == (0, 20, 26)


def test_a_child_listed_by_first_name_quotes_the_list_not_a_longer_name(view):
    # Page 244 prints "Jasper" in his father's whole name first, then in the list of children.
    page = ["4. Jasper Otis Hollis married Nora Belle Quist. Children: Jasper, Jasper Reed."]
    on_page = [{"id": "f", "name": "Jasper Otis Hollis"}, {"id": "c", "name": "Jasper"},
               {"id": "r", "name": "Jasper Reed Hollis"}]
    assert wv.own_place(page, on_page, on_page[1]) == ("Jasper", (0, 58, 64))
    marked, before = _marked(wv.place_json(view, J244)["quote"])
    assert marked == "Jasper" and before.endswith("Children: ")


def test_a_person_quote_marks_their_own_place_once(view):
    marked, before = _marked(wv.person_json(view, GS, [])["quote"])
    assert (marked, before) == ("Oscar Fenwick", "3. ")


def test_a_long_paragraph_is_cut_around_the_mark(view):
    text = "word " * 200 + "Lena was here. " + "more " * 200
    q = wv.quote_of_text("050", "50", [text], ["Lena"], None)
    assert len(q["text"]) <= 302 and q["text"].startswith("…") and q["text"].endswith("…")
    assert "Lena" in q["text"]


def test_a_scan_named_for_its_image_quotes_its_page(view):
    # Real books' rows say "050.jpg"; the page's text is "050.txt".
    assert wv.quote(view, "050.jpg", ["Barlow"])["text"] == "Pallbearers at his funeral were Barlow and Crane."


def test_a_page_in_two_parts_is_one_page(view):
    storage.write_text(config.ocr_readable_dir(DIR) / f"050_2{config.OCR_READABLE_SUFFIX}", "Lena married Tom Reed.\n")
    again = wv.build_view(DIR)
    assert again.scans.count("050") == 1 and "050_2" not in again.scans
    assert wv.quote(again, "050", ["Tom"])["text"] == "Lena married Tom Reed."


def test_a_mention_is_marked_as_printed_when_the_page_has_it_whole():
    page = ["Pallbearers were Capt. Amos Reed and General Silas Dunn of the county."]
    assert wv.mention_marks(page, ["General Silas Dunn", "Amos Reed"]) == ["General Silas Dunn", "Amos Reed"]
    # "President Crane" is printed "Presidents Crane, Abbott and Barlow": its last word is what the page has.
    page = ["During the terms of Presidents Crane, Abbott and Barlow the farm grew."]
    assert wv.mention_marks(page, ["President Crane", "Barlow", ""]) == ["Crane", "Barlow"]
    assert wv.mention_marks(None, ["President Crane"]) == ["Crane"]


def test_a_fixed_name_still_quotes_the_name_the_page_prints(view):
    # The owner fixed "Oscar" to "Oskar": the page still prints "Oscar Fenwick", so the quote marks that.
    view.given[GS], view.names[GS] = "Oskar", "Oskar Fenwick"
    q = wv.person_json(view, GS, [])["quote"]
    assert q["marks"] == ["Oscar Fenwick"] and q["text"].startswith("3. Oscar Fenwick died about 1920")
    # A page with no entry of theirs marks the name as it is now.
    assert wv.person_quote(view, GS, "060")["marks"] == ["Oskar"]


def test_a_place_marks_its_name_as_printed(view):
    # "General Silas Dunn" is printed whole, so a card marks it whole, not the title it starts with.
    assert wv.record_mark(["Pallbearers were General Silas Dunn and Crane."],
                          {"name": "General Silas Dunn"}) == "General Silas Dunn"
    # A child the page lists by first name only ("Children: Ada, Tom") is marked by that name.
    assert wv.record_mark(["Children: Ada, Tom."], {"name": "Tom Reed"}) == "Tom"
    assert wv.place_json(view, GS)["quote"]["marks"] == ["Oscar Fenwick"]


def test_married_gives_the_page_that_pairs_them_when_the_book_gives_no_marriage(view):
    # Neither page prints a marriage date or place, but each entry names the spouse: that page is the source.
    married = {pid: next(f for f in wv.facts(view, pid) if f["kind"] == "married") for pid in (GS, FL, G1)}
    assert married[GS]["page"] == married[FL]["page"] == {"scan": "050", "label": "50"}
    assert married[G1]["page"] == {"scan": "047", "label": "47"}
    assert married[GS]["date"] == married[GS]["place"] == ""


def test_a_fact_quotes_its_line_with_the_date_and_place_as_printed(view):
    died = next(f for f in wv.facts(view, GS) if f["kind"] == "died")
    q = died["quote"]
    # The tree's "ABT 1920" is printed "about 1920".
    assert q["text"] == "3. Oscar Fenwick died about 1920 in Ohio. He married Ida Marsh. Child: Lena."
    assert (q["marks"], q["label"], q["focus"]) == (["about 1920", "Ohio"], "50", None)
    born = next(f for f in wv.facts(view, GS) if f["kind"] == "born")
    assert born["quote"] is None  # nothing given, nothing to quote


def test_a_fact_is_found_after_its_person_on_the_page():
    page = ["Amos Reed, b. 1800, Clinton. Ida Reed, b. 1825. Tom Reed, b. 1800, Maine."]
    tom = (0, 48, 56)
    assert wv.fact_printed(page, tom, ["1800"], ["Maine"]) == ((0, 61, 65), ["1800", "Maine"])
    assert wv.fact_printed(page, None, ["1800"], []) == ((0, 14, 18), ["1800"])
    # Printed as its year only, and a place by its first part.
    assert wv.fact_printed(page, tom, ["24 JUN 1800", "24 June 1800", "1800"], ["Maine, USA", "Maine"]) \
        == ((0, 61, 65), ["1800", "Maine"])
    assert wv.fact_printed(page, tom, ["1901"], []) == (None, [])


def test_a_long_paragraph_is_cut_to_one_line_around_the_fact():
    para = "word " * 60 + "was killed about 1920 when a tractor overturned " + "more " * 60
    hit = wv.fact_printed([para], None, ["about 1920"], [])[0]
    text = wv.line_around([para], hit)
    assert "was killed about 1920 when a tractor overturned" in text
    assert text.startswith("…") and text.endswith("…") and len(text) < 2 * wv.FACT_SIDE + 20


def test_a_page_we_could_not_read_quotes_nothing(view):
    assert wv.quote(view, "060", ["Carl"])["text"] == ""


def test_entries_are_earliest_page_first(view):
    assert view.entries[J141] == [J141, J244, "312-1-GEN"]
    assert view.entries[HO] == [HO]


def test_entries_read_the_merge_way():
    """Two rows that print one id on different pages are two entries (CLAUDE.md: a printed id is not a key)."""
    rows = [{"id": "1", "name": "Ivon", "image": "057"}, {"id": "1", "name": "Wulfric", "image": "340"}]
    records = wv.records_of(rows)
    assert len({r["id"] for r in records}) == 2
    entries = wv.entries_by_person(records, {})
    assert sorted(len(v) for v in entries.values()) == [1, 1]


def test_an_unnamed_child_is_not_printed(view):
    assert wv.relative(view, UN, GS)["printed"] is False
    assert wv.relative(view, ES, GS)["printed"] is True


def test_search_takes_words_in_any_order_names_with_a_year_and_names_spelled_differently(view):
    def ids(q):
        return [r["id"] for r in wv.search(view, q)]

    assert GS in ids("fenwick oscar") and GS in ids("Oscar Fenwick")
    assert ids("Hollis 1901") == [HO]                       # a name and the year he was born
    assert set(ids("Jaspar")) == set(ids("Jasper")) != set()  # one letter off
    assert set(ids("Holis")) == set(ids("Hollis"))
    assert ids("Jasper Zebulon") == []


def test_search_puts_the_name_with_fewer_words_first_when_both_match(view):
    names = [r["name"] for r in wv.search(view, "jasper hollis")]
    assert names.index("Jasper Hollis") < names.index("Jasper Otis Hollis")


def test_search_puts_names_spelled_as_typed_before_names_spelled_differently(view):
    names = [r["name"] for r in wv.search(view, "Marsh")]
    assert names and all("Marsh" in n for n in names)
    assert wv.search(view, "Masrh")[0]["name"] == names[0]  # swapped letters still find her


def test_places_search_takes_words_in_any_order(view):
    found = wv.search_places(view, "hollis jasper")
    names = {view.record_by_id[r]["name"] for r in found}
    assert names == {"Jasper Hollis", "Jasper Otis Hollis", "Jasper Reed Hollis"}


def test_search_orders_people_with_one_name_together(view):
    ids = [r["id"] for r in wv.search(view, "")]
    assert abs(ids.index(C1) - ids.index(C2)) == 1
