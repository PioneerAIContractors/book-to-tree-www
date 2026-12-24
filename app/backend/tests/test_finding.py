"""Finding people the way an owner types them (`book2tree_app.finding`)."""

from __future__ import annotations

import pytest

from book2tree_app.finding import Index, allowance, ranked, spelled_alike, words


def test_words_drop_brackets_stops_and_accents():
    assert words("Margaret M. (Pell) Fenwick, née Crâne") == ["margaret", "m", "pell", "fenwick", "nee", "crane"]


@pytest.mark.parametrize(("a", "b", "most", "alike"), [
    ("fenwick", "fenwyck", 1, True),      # a letter changed
    ("margret", "margaret", 1, True),     # a letter dropped
    ("hollis", "holliss", 1, True),       # a letter added
    ("barlow", "balrow", 1, True),        # two letters swapped count once
    ("fennwycke", "fenwicke", 2, True),   # two changes for a long word
    ("fennwycke", "fenwicke", 1, False),
    ("crane", "abbott", 2, False),
    ("pell", "pell", 0, True),
])
def test_spelled_alike(a, b, most, alike):
    assert spelled_alike(a, b, most) is alike


def test_a_short_word_or_a_number_must_be_spelled_as_written():
    assert allowance("mary") == 0 and allowance("1901") == 0 and allowance("12345") == 0
    assert allowance("silas") == 1 and allowance("fenwick") == 1 and allowance("hollises") == 2


@pytest.fixture
def index():
    ix = Index()
    ix.add("oscar", names=["Oscar Amos Fenwick"], places=["Dayton, Ohio"], numbers=["1801", "47"])
    ix.add("osc2", names=["Oscar Fenwyck"], numbers=["1840", "50"])
    ix.add("silas", names=["Silas Dunn"], places=["Ohio"], numbers=["1801"])
    ix.add("ida", names=["Ida (Marsh) Fenwick"], numbers=["50"])
    return ix


def test_every_word_must_match_in_any_order_and_middle_names_are_skipped(index):
    assert set(index.find("Oscar Fenwick")) == {"oscar", "osc2"}
    assert set(index.find("fenwick oscar")) == {"oscar", "osc2"}
    assert set(index.find("Oscar Dunn")) == set()


def test_the_start_of_a_word_a_year_a_page_and_a_place_match(index):
    assert set(index.find("fenw")) == {"oscar", "osc2", "ida"}
    assert set(index.find("Fenwick 1801")) == {"oscar"}
    assert set(index.find("50")) == {"osc2", "ida"}
    assert set(index.find("ohio")) == {"oscar", "silas"}
    assert set(index.find("marsh")) == {"ida"}        # a maiden name in brackets


def test_a_name_spelled_differently_matches_after_the_names_spelled_alike(index):
    found = index.find("Fenwick")
    assert ranked(found, [], str) == ["ida", "oscar", "osc2"]
    assert found["osc2"] < found["oscar"]


def test_better_matches_come_first_then_the_given_order(index):
    found = index.find("oscar fen")
    assert ranked(found, [], lambda k: k) == ["osc2", "oscar"]   # both start "fen": the order decides
    assert ranked(index.find("silas"), [], str) == ["silas"]


def test_an_empty_search_is_everyone_and_a_word_matching_nothing_is_no_one(index):
    assert index.find("  , ") is None
    assert ranked(None, ["silas", "ida"], str) == ["ida", "silas"]
    assert index.find("Oscar Zebulon") == {}
