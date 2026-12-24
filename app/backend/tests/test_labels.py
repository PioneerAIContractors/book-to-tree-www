"""Page labels by scan (Task 5): a question names scans, and every sentence says "page {label}"."""

from book2tree_app.core.labels import page_label, page_labels


def test_a_scan_is_called_by_its_page_number():
    assert page_labels(["0047", "060", ""]) == {"0047": "47", "060": "60"}


def test_a_scan_with_no_number_is_called_by_itself():
    assert page_label("cover") == "cover"


def test_a_question_naming_two_pages_reads_bare_numbers():
    from book2tree_app.core.to_check import Item, why_text

    item = Item(key="same_name_nearby:A|B", kind="same_name_nearby", people=("A", "B"), pages=("0060", "0061"),
                suggestion={"join": ["A", "B"]}, size=2)
    text = why_text(item, {"A": "Ann Pell", "B": "Ann Pell"}, {"A": "Ann", "B": "Ann"}, {"A": "F", "B": "F"},
                    page_labels(item.pages))
    assert "on pages 60 and 61" in text and "Page" not in text
