"""Rows in the tree's shape, built by hand for the checks tests."""

from __future__ import annotations

COLUMNS = ("id", "image", "name", "sex", "gen_number", "father_id", "mother_id", "spouse_1_id",
           "spouse_2_id", "spouse_3_id", "spouse_4_id", "birth_date", "death_date", "marriage_1_date")


def row(rid: str, image: str, name: str, *, gen: str = "", father: str = "", mother: str = "",
        spouse: str = "", sex: str = "", birth: str = "", death: str = "", married: str = "") -> dict:
    r = dict.fromkeys(COLUMNS, "")
    r.update(id=rid, image=image, name=name, sex=sex, gen_number=gen, father_id=father,
             mother_id=mother, spouse_1_id=spouse, birth_date=birth, death_date=death,
             marriage_1_date=married)
    return r
