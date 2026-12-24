"""The book's own numbers (pipeline change 1), offered as suggestions — Task 2a."""

from __future__ import annotations

from book2tree_app.checks.book_numbers import (
    WINDOW_SCANS,
    Pair,
    as_printed,
    book_order,
    entry_gen,
    names_match,
    numbered_under,
    over_the_page,
    printed_twice,
)

from .rows import row


def fenwick_rows():
    """The shape of the spec's pages 31 to 34, with made-up people (scans 0101, 0102, 0104)."""
    return [
        # 0101: 5. Ruth Calloway (list C: Peter, Nell); 6. Henry Amos Fenwick (already her son),
        #       list C: Silas, Edward, "Neil", William, Oscar
        row("RUTH", "0101", "Ruth Calloway", gen="5", sex="F"),
        row("PETER-L", "0101", "Peter", mother="RUTH"),
        row("NELL-L", "0101", "Nell", mother="RUTH"),
        row("HAF", "0101", "Henry Amos Fenwick", gen="6", mother="RUTH", spouse="ADA", sex="M"),
        row("ADA", "0101", "Ada Moss", spouse="HAF", sex="F"),
        row("SILAS-L", "0101", "Silas", father="HAF", mother="ADA"),
        row("EDWARD-L", "0101", "Edward", father="HAF", mother="ADA"),
        row("NEIL-L", "0101", "Neil", father="HAF", mother="ADA"),
        row("WILLIAM-L", "0101", "William", father="HAF", mother="ADA"),
        row("OSCAR-L", "0101", "Oscar", father="HAF", mother="ADA"),
        # 0102: 7. Henry Silas Fenwick; 7. Edward Fenwick; 7. Cornelius "Neil" Fenwick
        row("HSF", "0102", "Henry Silas Fenwick", gen="7"),
        row("ES", "0102", "Edward Fenwick", gen="7"),
        row("CNF", "0102", "Cornelius \u201cNeil\u201d Fenwick", gen="7"),
        # 0104: 7. Oscar Fenwick (no parents), m Ida Marsh; 8. Lena Fenwick; 5. Hattie Calloway
        row("OF", "0104", "Oscar Fenwick", gen="7", spouse="IDA", sex="M"),
        row("IDA", "0104", "Ida Marsh", spouse="OF", sex="F"),
        row("LENA", "0104", "Lena Fenwick", gen="8", father="OF", mother="IDA", sex="F"),
        row("HATTIE", "0104", "Hattie Calloway", gen="5", sex="F"),
    ]


def named(rows, pairs):
    by_id = {r["id"]: r["name"] for r in rows}
    return [(by_id[p.a], by_id[p.b]) for p in pairs]


def test_printed_twice_pairs_in_list_order():
    rows = fenwick_rows()
    pairs = printed_twice(rows)
    assert named(rows, pairs) == [("Silas", "Henry Silas Fenwick"), ("Edward", "Edward Fenwick"),
                                  ("Neil", "Cornelius \u201cNeil\u201d Fenwick"), ("Oscar", "Oscar Fenwick")]
    assert {p.kind for p in pairs} == {"printed_twice"}
    assert pairs[3].pages == ("0101", "0104")
    assert pairs[3].why == ("In the list of children of Henry Amos Fenwick, page 0101; "
                            "the entry numbered 7 on page 0104 follows in the same order.")


def test_a_list_child_pairs_once_even_with_two_same_name_entries():
    rows = [
        row("Z", "0010", "Adam Smith", gen="6"),
        row("JOHN-L", "0010", "John", father="Z"),
        row("JOHN-1", "0011", "John Smith", gen="7"),
        row("JOHN-2", "0011", "John Smith", gen="7"),
    ]
    assert [(p.a, p.b) for p in printed_twice(rows)] == [("JOHN-L", "JOHN-1")]
    rows.insert(2, row("JOHN-L2", "0010", "John", father="Z"))
    assert [(p.a, p.b) for p in printed_twice(rows)] == [("JOHN-L", "JOHN-1"), ("JOHN-L2", "JOHN-2")]
    rows.pop()
    assert [(p.a, p.b) for p in printed_twice(rows)] == [("JOHN-L", "JOHN-1")]


def test_window_stops_after_three_scans_and_at_a_shallower_entry():
    assert WINDOW_SCANS == 3
    far = [
        row("Z", "0010", "Adam Smith", gen="6"),
        row("ANN-L", "0010", "Ann", father="Z"),
        row("F1", "0011", "Filler One", sex="M"),
        row("F2", "0012", "Filler Two", sex="M"),
        row("F3", "0013", "Filler Three", sex="M"),
        row("ANN-E", "0014", "Ann Smith", gen="7"),
    ]
    assert printed_twice(far) == []
    near = far[:4] + far[5:]  # 0014 is now the third scan with rows after Z's
    assert [(p.a, p.b) for p in printed_twice(near)] == [("ANN-L", "ANN-E")]
    shallower = [
        row("Z", "0010", "Adam Smith", gen="6"),
        row("BOB-L", "0010", "Bob", father="Z"),
        row("CARL", "0011", "Carl Smith", gen="6"),
        row("BOB-E", "0011", "Bob Smith", gen="7"),
    ]
    assert printed_twice(shallower) == []


def bob_before_ann():
    return [
        row("Z", "0010", "Adam Smith", gen="6"),
        row("ANN-L", "0010", "Ann", father="Z"),
        row("BOB-L", "0010", "Bob", father="Z"),
        row("BOB-E", "0011", "Bob Smith", gen="7"),
        row("ANN-E", "0011", "Ann Smith", gen="7"),
    ]


def test_numbered_under_when_the_list_order_does_not_hold():
    rows = bob_before_ann()
    first = printed_twice(rows)
    assert [(p.a, p.b) for p in first] == [("ANN-L", "ANN-E")]
    taken = {i for p in first for i in (p.a, p.b)}
    assert numbered_under(rows, taken=taken) == [Pair(
        "numbered_under", "BOB-L", "BOB-E", ("0010", "0011"),
        "Bob Smith is numbered 7, under Adam Smith, whose children include Bob.", under="Z")]


def test_numbered_under_skips_the_taken():
    rows = bob_before_ann()
    assert numbered_under(rows, taken={"ANN-L", "ANN-E", "BOB-E"}) == []
    assert numbered_under(rows, taken={"ANN-L", "ANN-E", "BOB-L"}) == []


def test_numbered_under_needs_the_parent_one_generation_up():
    rows = [
        row("Z", "0010", "Adam Smith", gen="5"),
        row("BOB-L", "0010", "Bob", father="Z"),
        row("BOB-E", "0011", "Bob Smith", gen="7"),
    ]
    assert numbered_under(rows, taken=set()) == []


def rows_211_212():
    return [
        row("SARAH-P", "0211", "Sarah Thornbury", gen="3", sex="F"),
        row("JACOB-211", "0211", "Jacob Thornbury", gen="4", mother="SARAH-P", sex="M"),
        row("MARTHA-P", "0212", "Martha Pell", spouse="JACOB-212", sex="F"),
        row("JACOB-212", "0212", "Jacob Thornbury", spouse="MARTHA-P", married="1828", sex="M"),
        row("SARAH-5", "0212", "Sarah Thornbury", gen="5", father="JACOB-212", sex="F"),
        row("JACOB-LATER", "0212", "Jacob Thornbury"),
    ]


def texts_211_212(end: str = "4. Jacob Thornbury, b Greene Co., Aug. 30, 1805, m"):
    return {
        "0211": "3. Sarah Thornbury, b 1780.\n\n" + end + "\n\n",
        "0212": "THORNBURY KIN 212\nMartha Pell in 1828. John was a farmer in Ohio for forty years\n"
                "5. Sarah Thornbury, b 1830.\nJacob Thornbury went west.",
    }


def test_over_the_page_pairs_the_cut_entry_with_its_continuation():
    got = over_the_page(rows_211_212(), texts_211_212(), taken=set())
    assert [(p.kind, p.a, p.b, p.pages) for p in got] == [
        ("over_the_page", "JACOB-211", "JACOB-212", ("0211", "0212"))]
    assert got[0].why == "The entry for Jacob Thornbury runs over from page 0211 to page 0212."


def test_a_page_ending_in_a_full_stop_is_not_a_turn():
    texts = texts_211_212(end="4. Jacob Thornbury, b Greene Co., Aug. 30, 1805, m Martha Pell.")
    assert over_the_page(rows_211_212(), texts, taken=set()) == []


def test_a_page_starting_with_an_entry_number_is_not_a_turn():
    texts = texts_211_212()
    texts["0212"] = "THORNBURY KIN 212\n5. Sarah Thornbury, b 1830."
    assert over_the_page(rows_211_212(), texts, taken=set()) == []


def test_over_the_page_skips_the_taken():
    assert over_the_page(rows_211_212(), texts_211_212(), taken={"JACOB-212"}) == []


def test_superscript_generation_numbers_are_not_entries():
    assert entry_gen({"gen_number": "\u2076"}) is None
    assert entry_gen({"gen_number": " 7 "}) == 7
    assert entry_gen({"gen_number": ""}) is None
    rows = fenwick_rows()
    rows[3]["gen_number"] = "\u2076"
    printed_twice(rows)  # no exception
    numbered_under(rows, taken=set())


def test_names_match_reads_first_middle_and_nickname():
    assert names_match("Silas", "Henry Silas Fenwick", "fenwick")
    assert names_match("Neil", "Cornelius \u201cNeil\u201d Fenwick", "Fenwick")
    assert names_match("José", "Jose Fenwick", "fenwick")
    assert not names_match("Silas", "Henry Silas Calloway", "fenwick")
    assert names_match("Silas Calloway", "Henry Silas Calloway", "fenwick")
    assert not names_match("William", "Oscar Fenwick", "fenwick")


def test_book_order_is_image_then_position():
    rows = [row("B", "0002", "B"), row("A", "0001", "A"), row("C", "0002", "C")]
    assert [r["id"] for r in book_order(rows)] == ["A", "B", "C"]


# ── after the merge ─────────────────────────────────────────────────────────────────────────────
# The merge joins a child's line in a list of children to the child's own numbered entry, and the
# joined person keeps the list line's id and page. `as_printed` puts the entry back where it is
# printed, so the readings above see the book's order, not the merge's.

def joined_book():
    """Henry Amos and Nell are listed under Ruth (0101) and joined to their entries (0102, 0104);
    Henry Amos's list names Silas, whose entry (0103) was not joined."""
    extracted = [
        row("RUTH", "0101", "Ruth Calloway", gen="5", sex="F"),
        row("HAF-L", "0101", "Henry Amos", mother="RUTH"),
        row("NELL-L", "0101", "Nell", mother="RUTH"),
        row("HAF-E", "0102", "Henry Amos Fenwick", gen="6", spouse="ADA", sex="M"),
        row("ADA", "0102", "Ada Moss", spouse="HAF-E", sex="F"),
        row("SILAS-L", "0102", "Silas", father="HAF-E", mother="ADA"),
        row("SILAS-E", "0103", "Silas Fenwick", gen="7"),
        row("NELL-E", "0104", "Nell Fenwick", gen="6"),
    ]
    remap = {"HAF-E": "HAF-L", "NELL-E": "NELL-L"}
    merged = [
        row("RUTH", "0101", "Ruth Calloway", gen="5", sex="F"),
        row("HAF-L", "0101", "Henry Amos Fenwick", gen="6", mother="RUTH", spouse="ADA", sex="M"),
        row("NELL-L", "0101", "Nell Fenwick", gen="6", mother="RUTH"),
        row("ADA", "0102", "Ada Moss", spouse="HAF-L", sex="F"),
        row("SILAS-L", "0102", "Silas", father="HAF-L", mother="ADA"),
        row("SILAS-E", "0103", "Silas Fenwick", gen="7"),
    ]
    return merged, extracted, remap


def test_as_printed_puts_a_joined_entry_where_its_entry_is_printed():
    merged, extracted, remap = joined_book()
    printed = as_printed(merged, extracted, remap)
    assert [(r["id"], r["image"]) for r in printed] == [
        ("RUTH", "0101"), ("HAF-L", "0102"), ("ADA", "0102"), ("SILAS-L", "0102"), ("SILAS-E", "0103"),
        ("NELL-L", "0104")]
    assert printed[1]["name"] == "Henry Amos Fenwick" and printed[1]["mother_id"] == "RUTH"
    assert merged[1]["image"] == "0101"     # the rows handed in are not changed


def test_as_printed_keeps_rows_extraction_never_read_after_the_rest_of_their_page():
    merged, extracted, remap = joined_book()
    added = merged + [row("NEW", "0102", "Asa Fenwick")]
    assert [r["id"] for r in as_printed(added, extracted, remap) if r["image"] == "0102"] == [
        "HAF-L", "ADA", "SILAS-L", "NEW"]
    assert as_printed(merged, [], {}) == merged       # a book with no extraction rows is left as it is


def test_printed_twice_reads_past_a_brother_joined_to_his_entry():
    merged, extracted, remap = joined_book()
    assert printed_twice(merged) == []      # Nell, joined, stood right after Henry Amos in the merge's order
    [pair] = printed_twice(as_printed(merged, extracted, remap))
    assert (pair.a, pair.b, pair.pages) == ("SILAS-L", "SILAS-E", ("0102", "0103"))
    assert pair.why.startswith("In the list of children of Henry Amos Fenwick, page 0102;")


def test_numbered_under_finds_the_parent_where_its_entry_is_printed():
    merged, extracted, remap = joined_book()
    assert numbered_under(merged, taken=set()) == []
    [pair] = numbered_under(as_printed(merged, extracted, remap), taken=set())
    assert (pair.a, pair.b, pair.under) == ("SILAS-L", "SILAS-E", "HAF-L")


def test_over_the_page_finds_a_cut_entry_joined_to_its_list_line():
    extracted = [
        row("ABEL", "0201", "Abel Reed", gen="2", sex="M"),
        row("DAN-L", "0201", "Daniel", father="ABEL"),
        row("OTIS", "0205", "Otis Reed", gen="3", sex="M"),
        row("DAN-E", "0205", "Daniel Reed", gen="3", sex="M"),
        row("AGAIN", "0206", "Daniel"),
    ]
    merged = [
        row("ABEL", "0201", "Abel Reed", gen="2", sex="M"),
        row("DAN-L", "0201", "Daniel Reed", gen="3", father="ABEL", sex="M"),
        row("OTIS", "0205", "Otis Reed", gen="3", sex="M"),
        row("AGAIN", "0206", "Daniel"),
    ]
    texts = {"0201": "2. Abel Reed.\nChildren: Daniel.", "0205": "3. Otis Reed, b 1801.\n\n3. Daniel Reed, b 1803, m",
             "0206": "REED 206\nMary Pell in 1830. In 1840 Daniel removed to Iowa."}
    assert over_the_page(merged, texts, taken=set()) == []
    [pair] = over_the_page(as_printed(merged, extracted, {"DAN-E": "DAN-L"}), texts, taken=set())
    assert (pair.kind, pair.a, pair.b, pair.pages) == ("over_the_page", "DAN-L", "AGAIN", ("0205", "0206"))
