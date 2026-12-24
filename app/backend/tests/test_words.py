"""The owner's words — Task 2b (D29)."""

from __future__ import annotations

import json
from pathlib import Path

from book2tree_app.core import words
from book2tree_app.core.words import NEVER_SHOWN, life_line, owner_date, problems, pronouns


def test_problems_finds_whole_words_only():
    assert problems("Merge them") == ["merge"] and problems("It emerged") == []
    assert problems("He was printed twice.") == ["printed twice"]
    assert problems("Things to check") == ["things to check"]
    assert problems("The issues") == ["issues"]


def test_the_list_is_not_empty():
    assert len(NEVER_SHOWN) >= 30


def test_the_list_holds_the_plans_words():
    listed = json.loads((Path(words.__file__).parent / "never_shown.json").read_text(encoding="utf-8"))
    assert tuple(listed) == NEVER_SHOWN and len(listed) == 59
    assert {"buckets", "regroup", "regrouped", "merge review", "gedcom"} <= set(listed)
    assert all(w == w.lower() for w in listed)


def test_pronouns_follow_the_recorded_sex():
    assert pronouns("M") == {"he": "he", "his": "his", "him": "him", "he_is": "he is"}
    assert pronouns("F") == {"he": "she", "his": "her", "him": "her", "he_is": "she is"}
    assert pronouns("U") == {"he": "they", "his": "their", "him": "them", "he_is": "they are"}
    assert pronouns("") == pronouns("U")


def test_owner_dates_and_life_lines():
    assert owner_date("ABT 1920") == "about 1920"
    assert owner_date("BEF 1900") == "before 1900"
    assert owner_date("AFT 3 MAR 1901") == "after 3 March 1901"
    assert owner_date("EST 1850") == owner_date("CAL 1850") == "about 1850"
    assert owner_date("BET 1850 AND 1860") == "between 1850 and 1860"
    assert owner_date("2 AUG 1890") == "2 August 1890"
    assert owner_date("AUG 1890") == "August 1890"
    assert owner_date("the spring of 1890") == "the spring of 1890"
    assert life_line("1817", "1868") == "1817 to 1868"
    assert life_line("", "ABT 1920") == "died about 1920"
    assert life_line("2 AUG 1890", "") == "born 2 August 1890"
    assert life_line("", "") == ""


def test_month_names_come_from_the_pipelines_table():
    from book_to_tree.months import MONTH_ABBRS

    from book2tree_app.core.words import MONTH_NAMES, owner_date

    assert list(MONTH_NAMES) == [a.upper() for a in MONTH_ABBRS] and MONTH_NAMES["AUG"] == "August"
    assert owner_date("2 AUG 1890") == "2 August 1890" and owner_date("ABT DEC 1920") == "about December 1920"
