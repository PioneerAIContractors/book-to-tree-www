"""The owner's questions, grouped by family, in the owner's words — Task 2b (D17)."""

from __future__ import annotations

from book_to_tree import config
from book_to_tree.export.gedcom import Event, Family

from book2tree_app.checks.book_numbers import Pair
from book2tree_app.checks.only_mentioned import Mention
from book2tree_app.core import to_check
from book2tree_app.core.shape import circle, kin, piece_of
from book2tree_app.core.to_check import (
    ANSWERS,
    BANNER,
    FAMILY_MAX,
    OWNER_KINDS,
    QUESTION,
    SAME_KINDS,
    SKIP,
    WHY,
    Item,
    answers_of,
    banner_reason,
    build_items,
    counts,
    effect_text,
    for_family,
    named,
    number_word,
    ordered,
    question_text,
    same_name_nearby,
    why_text,
)
from book2tree_app.core.words import problems

from .tree_fixture import LABELS, names_of, person, tree

INDIVIDUALS, FAMILIES = tree()
NAMES, GIVEN, SEXES = names_of(INDIVIDUALS)
KIN = kin(INDIVIDUALS, FAMILIES)

OSCAR_PAIR = Pair("printed_twice", "OSCAR-L", "OF", ("0101", "0104"),
                  "In the list of children of Henry Amos Fenwick, page 0101; ...")
UNDER_PAIR = Pair("numbered_under", "SILAS-L", "OF", ("0101", "0104"), "...", under="HAF")
PRESIDENTS_MENTION = Mention("0212", ("ABBOTT-P", "BARLOW-P", "CRANE-P"), "MABEL", "presidents")


def items(pairs=(OSCAR_PAIR,), mentions=(PRESIDENTS_MENTION,)):
    return build_items(pairs=list(pairs), mentions=list(mentions), individuals=INDIVIDUALS, families=FAMILIES)


OSCAR, PRESIDENTS = items()
[CRANE_ALONE] = items(pairs=(), mentions=(Mention("0212", ("CRANE-P",), "MABEL", "presidents"),))
[PAT_ALONE] = items(pairs=(), mentions=(Mention("0212", ("PAT",), "MABEL", ""),))
[UNDER] = items(pairs=(UNDER_PAIR,), mentions=())


def test_items_by_kind():
    assert OSCAR == Item(key="printed_twice:OF|OSCAR-L", kind="printed_twice", people=("OSCAR-L", "OF"),
                         pages=("0101", "0104"), suggestion={"join": ["OSCAR-L", "OF"]}, size=4 + 3)
    assert UNDER.suggestion == {"join": ["SILAS-L", "OF"], "under": "HAF"}
    assert PRESIDENTS == Item(key="only_mentioned:ABBOTT-P|BARLOW-P|CRANE-P", kind="only_mentioned",
                              people=("ABBOTT-P", "BARLOW-P", "CRANE-P"), pages=("0212",),
                              suggestion={"leave": ["ABBOTT-P", "BARLOW-P", "CRANE-P"],
                                          "anchor": "MABEL", "office": "presidents"}, size=3)


def test_a_pair_in_one_group_counts_the_group_once():
    [item] = items(pairs=(Pair("printed_twice", "OSCAR-L", "SILAS-L", ("0101", "0101"), "..."),),
                   mentions=())
    assert item.size == 4


def make(kind, people, size, key=None):
    return Item(key=key or f"{kind}:{'|'.join(sorted(people))}", kind=kind, people=tuple(people),
                pages=("0101",) * len(people), suggestion={}, size=size)


def test_order_follows_the_kinds_then_size():
    small = make("printed_twice", ("A", "B"), 2)
    big = make("printed_twice", ("C", "D"), 5)
    mention = make("only_mentioned", ("E",), 9)
    same = make("same_name_nearby", ("F", "G"), 50)
    over = make("over_the_page", ("H", "I"), 1)
    assert ordered([same, mention, small, over, big]) == [big, small, over, mention, same]
    tie_b, tie_a = make("printed_twice", ("B",), 3, "k:b"), make("printed_twice", ("A",), 3, "k:a")
    assert ordered([tie_b, tie_a]) == [tie_a, tie_b]
    assert OWNER_KINDS == ("printed_twice", "numbered_under", "over_the_page", "only_mentioned",
                           "same_name_nearby")


def test_counts_name_every_kind_with_zeros():
    got = counts([OSCAR, PRESIDENTS, CRANE_ALONE])
    assert got == {"printed_twice": 1, "numbered_under": 0, "over_the_page": 0, "only_mentioned": 2,
                   "same_name_nearby": 0}


def test_a_family_sees_at_most_three_strongest_first():
    assert FAMILY_MAX == 3
    five = [make("printed_twice", ("OSCAR-L", f"X{i}"), i) for i in range(5)]
    family = circle(KIN, "HAF")
    assert for_family(ordered(five), family) == ordered(five)[:3]
    assert for_family(ordered(five), family, limit=1) == ordered(five)[:1]
    assert for_family(ordered(five), circle(KIN, "ROBERT")) == []


def test_a_mention_shows_on_its_anchors_family():
    assert named(PRESIDENTS) == ("ABBOTT-P", "BARLOW-P", "CRANE-P", "MABEL")
    assert for_family([OSCAR, PRESIDENTS], circle(KIN, "MABEL")) == [PRESIDENTS]
    assert for_family([OSCAR, PRESIDENTS], circle(KIN, "SARAH")) == [PRESIDENTS]


def test_keys_are_stable():
    first, second = items(), items()
    assert [i.key for i in first] == [i.key for i in second] == [
        "printed_twice:OF|OSCAR-L", "only_mentioned:ABBOTT-P|BARLOW-P|CRANE-P"]


def test_same_name_nearby_skips_disagreeing_years_and_one_group():
    people = [
        person("J1", "John Smith", "John", "Smith", "M", "0010", birth="ABT 1850"),
        person("J2", "John Smith", "John", "Smith", "M", "0012", birth="1850"),
        person("J3", "John Smith", "John", "Smith", "M", "0013", birth="1860"),
        *(person(f"F{i}", f"Filler {i}", "Filler", f"No{i}", "U", f"001{i}") for i in (4, 5, 6)),
        person("J4", "John Smith", "John", "Smith", "M", "0099"),
        person("A1", "Ann Brown", "Ann", "Brown", "F", "0010"),
        person("A2", "Ann Brown", "Ann", "Brown", "F", "0011"),
        person("N1", "Smith", "", "Smith", "U", "0010"),
        person("N2", "Smith", "", "Smith", "U", "0010"),
    ]
    individuals = {p.id: p for p in people}
    families = {("A1",): Family(wife_id="A1", children=["A2"])}  # a mother and her daughter, one group
    piece = piece_of(individuals, families)
    got = same_name_nearby(individuals, piece, taken=set())
    assert [(p.kind, p.a, p.b, p.pages) for p in got] == [("same_name_nearby", "J1", "J2", ("0010", "0012"))]
    assert same_name_nearby(individuals, piece, taken={frozenset({"J1", "J2"})}) == []


def test_the_words_read_as_the_spec():
    assert why_text(OSCAR, NAMES, GIVEN, SEXES, LABELS) == ("Oscar is in his parents' list of children on page 101. "
                                                           "An Oscar Fenwick has his own entry on page 104.")
    assert effect_text(OSCAR, NAMES, GIVEN, SEXES, KIN) == (
        "If you say yes, Oscar, his wife Ida and their daughter Lena become part of Henry Amos and "
        "Ada's family. You can undo it.")
    assert banner_reason(OSCAR, NAMES, GIVEN, LABELS) == "Oscar may be listed twice in the book."
    assert why_text(PRESIDENTS, NAMES, GIVEN, SEXES, LABELS) == (
        "Page 212 mentions three presidents in Mabel's entry. We don't think they are part of your family.")
    assert [label for _, label in answers_of(PRESIDENTS, SEXES)] == [
        "Only mentioned, leave them out", "Family, keep them"]
    assert answers_of(CRANE_ALONE, SEXES)[0] == ("leave", "Only mentioned, leave him out")
    assert why_text(CRANE_ALONE, NAMES, GIVEN, SEXES, LABELS) == (
        "Page 212 mentions Crane in Mabel's entry. We don't think he is part of your family.")
    assert banner_reason(PRESIDENTS, NAMES, GIVEN, LABELS) == "Page 212 may only mention three presidents."
    assert banner_reason(CRANE_ALONE, NAMES, GIVEN, LABELS) == "Page 212 may only mention Crane."
    assert why_text(UNDER, NAMES, GIVEN, SEXES, LABELS) == (
        "Oscar Fenwick's number on page 104 puts him under Henry Amos Fenwick, whose list of children "
        "names Silas.")
    assert question_text(OSCAR) == "Is this the same person?"
    assert question_text(PRESIDENTS) == "Family, or only mentioned?"
    assert answers_of(OSCAR, SEXES) == [("same", "Yes, same person"), ("not_same", "No, two people")]
    assert effect_text(PRESIDENTS, NAMES, GIVEN, SEXES, KIN) == ""


def test_effect_when_neither_or_both_have_parents():
    [both] = items(pairs=(Pair("printed_twice", "OSCAR-L", "MABEL", ("0101", "0212"), "..."),), mentions=())
    assert effect_text(both, NAMES, GIVEN, SEXES, KIN) == (
        "If you say yes, they become one person, with everything both pages say. You can undo it.")
    [alone] = items(pairs=(Pair("printed_twice", "SILAS-L", "PAT", ("0101", "0212"), "..."),), mentions=())
    assert effect_text(alone, NAMES, GIVEN, SEXES, KIN) == (
        "If you say yes, Pat becomes part of Henry Amos and Ada's family. You can undo it.")


def test_effect_names_at_most_three_children():
    individuals, families = tree()
    for i in range(5):
        pid = f"KID{i}"
        individuals[pid] = person(pid, f"Kid{i} Fenwick", f"Kid{i}", "Fenwick", "U", "0104")
        families[("IDA", "OF")].children.append(pid)
    names, given, sexes = names_of(individuals)
    [item] = build_items(pairs=[OSCAR_PAIR], mentions=[], individuals=individuals, families=families)
    assert effect_text(item, names, given, sexes, kin(individuals, families)) == (
        "If you say yes, Oscar, his wife Ida and their children Lena, Kid0, Kid1 and 3 more become part "
        "of Henry Amos and Ada's family. You can undo it.")


def test_someone_whose_sex_is_not_known_is_they():
    assert answers_of(PAT_ALONE, SEXES) == [("leave", "Only mentioned, leave them out"),
                                            ("keep", "Family, keep them")]
    assert why_text(PAT_ALONE, NAMES, GIVEN, SEXES, LABELS) == (
        "Page 212 mentions Pat in Mabel's entry. We don't think they are part of your family.")
    assert banner_reason(PAT_ALONE, NAMES, GIVEN, LABELS) == "Page 212 may only mention Pat."
    [mixed] = items(pairs=(), mentions=(Mention("0212", ("ABBOTT-P", "PAT"), "MABEL", ""),))
    assert why_text(mixed, NAMES, GIVEN, SEXES, LABELS).startswith("Page 212 mentions two people in ")


def test_a_page_with_no_label_reads_its_scan():
    assert why_text(OSCAR, NAMES, GIVEN, SEXES, {}).endswith("own entry on page 0104.")


def test_every_template_is_in_the_owner_words():
    texts = [*QUESTION.values(), *WHY.values(), *BANNER.values(), SKIP[1],
             *(label for answers in ANSWERS.values() for _, label in answers)]
    for item in (OSCAR, PRESIDENTS, CRANE_ALONE, PAT_ALONE, UNDER):
        texts += [question_text(item), why_text(item, NAMES, GIVEN, SEXES, LABELS),
                  effect_text(item, NAMES, GIVEN, SEXES, KIN), banner_reason(item, NAMES, GIVEN, LABELS),
                  *(label for _, label in answers_of(item, SEXES))]
    assert [t for t in texts if problems(t)] == []
    assert set(SAME_KINDS) | {"only_mentioned"} == set(OWNER_KINDS)


def test_number_words():
    assert [number_word(n) for n in (1, 3, 10, 11, 1200)] == ["one", "three", "ten", "11", "1,200"]
    assert number_word(2, capital=True) == "Two"


def test_written_and_read_back(tmp_path):
    path = to_check.write("book-a", [OSCAR, PRESIDENTS])
    assert path == config.EXTRACTED_DIR / "book-a" / to_check.FILENAME
    assert to_check.read("book-a") == [OSCAR, PRESIDENTS]
    assert to_check.read("book-b") is None


def test_an_old_version_reads_as_none():
    import json

    path = to_check.write("book-a", [OSCAR])
    data = json.loads(path.read_text(encoding="utf-8"))
    data["version"] = to_check.VERSION - 1
    path.write_text(json.dumps(data), encoding="utf-8")
    assert to_check.read("book-a") is None


def test_same_name_nearby_reads_death_years_too():
    people = [person("J1", "John Smith", "John", "Smith", "M", "0010", death="1900"),
              person("J2", "John Smith", "John", "Smith", "M", "0011", death="BET 1901 AND 1902")]
    individuals = {p.id: p for p in people}
    assert same_name_nearby(individuals, piece_of(individuals, {}), taken=set()) == []
    people[1].events = [Event("DEAT", date="1900")]
    assert len(same_name_nearby(individuals, piece_of(individuals, {}), taken=set())) == 1


def test_a_name_that_starts_with_a_vowel_takes_an():
    from book2tree_app.core.to_check import article

    assert (article("Oscar Fenwick"), article("Henry Fenwick"), article("")) == ("An", "A", "A")
