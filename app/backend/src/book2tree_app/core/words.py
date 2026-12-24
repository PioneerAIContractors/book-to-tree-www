"""The owner's words (D29): what the workbench never says to an owner, and how it says dates and
pronouns. ``never_shown.json`` beside this file is the list; tests run every sentence the owner
reads through :func:`problems`."""

from __future__ import annotations

import json
import re
from pathlib import Path

from book_to_tree.months import MONTH_ABBRS, MONTH_FORMS

NEVER_SHOWN: tuple[str, ...] = tuple(
    json.loads((Path(__file__).parent / "never_shown.json").read_text(encoding="utf-8")))

_PATTERNS = [(w, re.compile(r"(?<!\w)" + re.escape(w) + r"(?!\w)")) for w in NEVER_SHOWN]

_PRONOUNS = {
    "M": {"he": "he", "his": "his", "him": "him", "he_is": "he is"},
    "F": {"he": "she", "his": "her", "him": "her", "he_is": "she is"},
}
_THEY = {"he": "they", "his": "their", "him": "them", "he_is": "they are"}

# A GEDCOM month (JAN) and its name (January), read from the one table of month spellings.
MONTH_NAMES = {abbr.upper(): forms[0].capitalize() for abbr, forms in zip(MONTH_ABBRS, MONTH_FORMS, strict=True)}
_PLAIN = re.compile(r"^(?:(\d{1,2}) )?(?:(" + "|".join(MONTH_NAMES) + r") )?(\d{3,4})$")
_QUALIFIERS = {"ABT": "about", "EST": "about", "CAL": "about", "BEF": "before", "AFT": "after"}
_YEAR = re.compile(r"(?<!\d)(\d{4})(?!\d)")


def problems(text: str) -> list[str]:
    """Each listed word or phrase ``text`` holds as whole words, case folded, in the list's order."""
    folded = text.casefold()
    return [w for w, pattern in _PATTERNS if pattern.search(folded)]


def pronouns(sex: str) -> dict[str, str]:
    """``he``, ``his``, ``him`` and ``he_is`` for a recorded sex; "they" when it is not known."""
    return dict(_PRONOUNS.get((sex or "").strip().upper(), _THEY))


def _plain(text: str) -> str | None:
    m = _PLAIN.match(text)
    if m is None:
        return None
    day, month, year = m.groups()
    if day and not month:
        return None
    return " ".join(p for p in (day, MONTH_NAMES.get(month or ""), year) if p)


def owner_date(text: str) -> str:
    """A GEDCOM date spelled out ("ABT 1920" → "about 1920"); any other text as it is."""
    stripped = text.strip()
    plain = _plain(stripped)
    if plain is not None:
        return plain
    head, _, rest = stripped.partition(" ")
    if head in _QUALIFIERS and (date := _plain(rest)) is not None:
        return f"{_QUALIFIERS[head]} {date}"
    m = re.match(r"^BET (.+) AND (.+)$", stripped)
    if m and (a := _plain(m.group(1))) is not None and (b := _plain(m.group(2))) is not None:
        return f"between {a} and {b}"
    return text


def life_line(birth: str, death: str) -> str:
    """"1817 to 1868" when both years are known, else "born …" or "died …", else ``""``."""
    born, died = _YEAR.search(birth or ""), _YEAR.search(death or "")
    if born and died:
        return f"{born.group(1)} to {died.group(1)}"
    if (birth or "").strip():
        return f"born {owner_date(birth.strip())}"
    if (death or "").strip():
        return f"died {owner_date(death.strip())}"
    return ""
