"""What a scanned page is called to an owner and to our team: its page number, as the console numbers a scan
(`book_to_tree.page_number`, the rule `api.data` shows "Page N" by), keyed by the SCAN a question or a citation
names. The bare number, because every sentence that names a page says "page {label}"."""

from __future__ import annotations

from collections.abc import Iterable

from book_to_tree.page_number import page_number


def page_label(scan: str) -> str:
    """``"47"`` for ``"0047"``; the scan itself when it holds no number."""
    n = page_number(scan)
    return str(n) if n else scan


def page_labels(scans: Iterable[str]) -> dict[str, str]:
    """``{scan: label}`` for every scan given."""
    return {scan: page_label(scan) for scan in scans if scan}
