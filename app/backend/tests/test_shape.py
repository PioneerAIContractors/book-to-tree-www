"""The families of a reviewed tree — Task 2b."""

from __future__ import annotations

from book_to_tree.export.gedcom import Family

from book2tree_app.core.shape import Kin, circle, components, kin, piece_of

from .tree_fixture import person, tree


def test_every_person_is_in_one_component_biggest_first():
    individuals, families = tree()
    groups = components(individuals, families)
    assert sorted(len(g) for g in groups) == [1, 1, 1, 1, 3, 3, 4]
    assert [len(g) for g in groups] == [4, 3, 3, 1, 1, 1, 1]
    assert groups[0] == frozenset({"HAF", "ADA", "OSCAR-L", "SILAS-L"})
    assert groups[1] == frozenset({"LENA", "IDA", "OF"})  # smallest id first among equal sizes
    assert set().union(*groups) == set(individuals)


def test_components_join_through_a_marriage():
    individuals, families = tree()
    individuals["SILAS-L"].fams.add(("IDA", "SILAS-L"))
    families[("IDA", "SILAS-L")] = Family(husband_id="SILAS-L", wife_id="IDA")
    groups = components(individuals, families)
    assert groups[0] == frozenset({"HAF", "ADA", "OSCAR-L", "SILAS-L", "OF", "IDA", "LENA"})


def test_piece_of_names_each_persons_group():
    individuals, families = tree()
    piece = piece_of(individuals, families)
    assert piece["HAF"] == piece["SILAS-L"] == 0
    assert piece["OF"] == piece["LENA"] == 1
    assert piece["OF"] != piece["OSCAR-L"]
    assert len(set(piece.values())) == 7


def test_kin_reads_parents_spouses_children_and_siblings():
    individuals, families = tree()
    k = kin(individuals, families)
    assert k["OSCAR-L"] == Kin(parents=("HAF", "ADA"), spouses=(), children=(), siblings=("SILAS-L",))
    assert k["HAF"] == Kin(parents=(), spouses=("ADA",), children=("OSCAR-L", "SILAS-L"), siblings=())
    assert k["PAT"] == Kin((), (), (), ())


def test_circle_holds_parents_spouses_children_and_siblings():
    individuals, families = tree()
    k = kin(individuals, families)
    assert circle(k, "OSCAR-L") == {"OSCAR-L", "HAF", "ADA", "SILAS-L"}
    assert circle(k, "OF") == {"OF", "IDA", "LENA"}
    assert circle(k, "NOBODY") == {"NOBODY"}


def test_a_lone_person_is_their_own_component():
    individuals = {"A": person("A", "A", "A", "", "U", "0001")}
    assert components(individuals, {}) == [frozenset({"A"})]
