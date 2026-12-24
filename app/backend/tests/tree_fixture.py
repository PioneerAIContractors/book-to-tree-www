"""A small reviewed tree in gedcom's own records, for the shape and to-check tests."""

from __future__ import annotations

from book_to_tree.export.gedcom import Event, Family, Individual


def person(pid, name, given, surname, sex, image, *, birth="", death=""):
    events = ([Event("BIRT", date=birth)] if birth else []) + ([Event("DEAT", date=death)] if death else [])
    return Individual(id=pid, name=name, given=given, surname=surname, sex=sex, image=image,
                      source_images=[image], events=events)


def tree():
    people = [
        person("HAF", "Henry Amos Fenwick", "Henry Amos", "Fenwick", "M", "0101"),
        person("ADA", "Ada Moss", "Ada", "Moss", "F", "0101"),
        person("OSCAR-L", "Oscar", "Oscar", "Fenwick", "M", "0101"),
        person("SILAS-L", "Silas", "Silas", "Fenwick", "M", "0101"),
        person("OF", "Oscar Fenwick", "Oscar", "Fenwick", "M", "0104"),
        person("IDA", "Ida Marsh", "Ida", "Marsh", "F", "0104"),
        person("LENA", "Lena Fenwick", "Lena", "Fenwick", "F", "0104"),
        person("ROBERT", "Robert Pell", "Robert", "Pell", "M", "0212"),
        person("SARAH", "Sarah Thornbury", "Sarah", "Thornbury", "F", "0212"),
        person("MABEL", "Mabel Louise Pell", "Mabel Louise", "Pell", "F", "0212"),
        person("ABBOTT-P", "Abbott", "Abbott", "", "M", "0212"),
        person("BARLOW-P", "Barlow", "Barlow", "", "M", "0212"),
        person("CRANE-P", "Crane", "Crane", "", "M", "0212"),
        person("PAT", "Pat", "Pat", "", "U", "0212"),
    ]
    individuals = {p.id: p for p in people}
    families = {}
    for husband, wife, children in (("HAF", "ADA", ["OSCAR-L", "SILAS-L"]),
                                    ("OF", "IDA", ["LENA"]),
                                    ("ROBERT", "SARAH", ["MABEL"])):
        key = tuple(sorted((husband, wife)))
        families[key] = Family(husband_id=husband, wife_id=wife, children=list(children))
        for pid in (husband, wife):
            individuals[pid].fams.add(key)
        for child in children:
            individuals[child].famc.add(key)
    return individuals, families


def names_of(individuals):
    return ({pid: p.name for pid, p in individuals.items()},
            {pid: p.given for pid, p in individuals.items()},
            {pid: p.sex for pid, p in individuals.items()})


LABELS = {"0101": "101", "0104": "104", "0212": "212"}
