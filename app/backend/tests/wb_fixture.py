"""A small workbench book on disk for the read and write routes (Task 6): the reviewed tree stored, the draft
made, the owner's questions written, and the pages' readable text.

Pages (scans): 047 the Fenwicks' entry, Oscar in its list of children; 050 Oscar Fenwick's own entry, with
his wife Ida, daughter Lena, a child the book does not name, and two pallbearers only mentioned; 060 and
061 two Carl Browns; 141, 244 and 312 Jasper Hollis, made from three entries, his parents and Jasper Reed
Hollis on 244; 010 and 020 Adam Smith, made from two.
"""

from __future__ import annotations

from book_to_tree import config, storage
from book_to_tree.export import gedcom, tree_source
from book_to_tree.review import overlay, tree_build

from book2tree_app.core import current, to_check
from book2tree_app.core.to_check import Item
from tests.books import BOOK_HEADER, make_merged_book, rec

G1, G2, GL, ML = "047-1-GEN", "047-2-GEN", "047-3-GEN", "047-4-GEN"
GS, FL, ES, UN, HY, GA = "050-1-GEN", "050-2-GEN", "050-3-GEN", "050-4-GEN", "050-5-GEN", "050-6-GEN"
C1, C2 = "060-1-GEN", "061-1-GEN"
WA, EK, J244, HO = "244-1-GEN", "244-2-GEN", "244-3-GEN", "244-4-GEN"
J141, J312 = "141-1-GEN", "312-1-GEN"
A1, A2 = "010-1-GEN", "020-1-GEN"

RECORDS = [
    rec(G1, "Henry Amos Fenwick", sex="M", spouse_1_id=G2, gen_number="2"),
    rec(G2, "Ada Moss", sex="F", spouse_1_id=G1),
    rec(GL, "Oscar", sex="M", father_id=G1, mother_id=G2),
    rec(ML, "Silas", sex="M", father_id=G1, mother_id=G2),
    rec(GS, "Oscar Fenwick", sex="M", death_date="ABT 1920", death_place="Ohio", spouse_1_id=FL,
        gen_number="3"),
    rec(FL, "Ida Marsh", sex="F", spouse_1_id=GS),
    rec(ES, "Lena", sex="F", father_id=GS, mother_id=FL),
    rec(UN, "Fenwick", sex="M", father_id=GS, mother_id=FL),
    rec(HY, "Barlow", sex="M"),
    rec(GA, "Crane", sex="M"),
    rec(C1, "Carl Brown", sex="M", birth_date="1822"),
    rec(C2, "Carl Brown", sex="M", birth_place="Ohio"),
    rec(J141, "Jasper Hollis", sex="M", gen_number="4"),
    rec(WA, "Jasper Otis Hollis", sex="M", spouse_1_id=EK, gen_number="4"),
    rec(EK, "Nora Belle Quist", sex="F", spouse_1_id=WA),
    rec(J244, "Jasper", sex="M", father_id=WA, mother_id=EK),
    rec(HO, "Jasper Reed Hollis", sex="M", birth_date="1901", father_id=WA, mother_id=EK, gen_number="5"),
    rec(J312, "Jasper Hollis", sex="M", death_date="1950"),
    rec(A1, "Adam Smith", sex="M", birth_date="1790"),
    rec(A2, "Adam Smith", sex="M", death_date="1850"),
]
AUDIT = [(J141, [J141, J244, J312]), (A1, [A1, A2])]
HEADER = [*BOOK_HEADER, "gen_number"]

TEXTS = {
    "047": "2. Henry Amos Fenwick married Ada Moss. Their children: Oscar, Silas.\n",
    "050": ("3. Oscar Fenwick died about 1920 in Ohio. He married Ida Marsh. Child: Lena.\n\n"
            "Pallbearers at his funeral were Barlow and Crane.\n"),
    "244": ("4. Jasper Otis Hollis married Nora Belle Quist. Children: Jasper, Jasper Reed.\n\n"
            "5. Jasper Reed Hollis was born in 1901.\n"),
}

ITEMS = [
    Item(f"printed_twice:{GL}|{GS}", "printed_twice", (GL, GS), ("047", "050"), {"join": [GL, GS]}, 9),
    Item(f"only_mentioned:{HY}|{GA}", "only_mentioned", (HY, GA), ("050",),
         {"leave": [HY, GA], "anchor": GS, "office": "pallbearers"}, 2),
    Item(f"same_name_nearby:{C1}|{C2}", "same_name_nearby", (C1, C2), ("060", "061"), {"join": [C1, C2]}, 2),
    Item(f"same_name_nearby:{FL}|{C1}", "same_name_nearby", (FL, C1), ("050", "060"), {"join": [FL, C1]}, 2),
    Item(f"same_name_nearby:{ES}|{C2}", "same_name_nearby", (ES, C2), ("050", "061"), {"join": [ES, C2]}, 2),
]


def merged_rows() -> list[dict]:
    by = {r["id"]: dict(r) for r in RECORDS}
    by[J141].update(source_images="141|244|312", death_date="1950", father_id=WA, mother_id=EK)
    by[A1].update(source_images="010|020", death_date="1850")
    return [r for rid, r in by.items() if rid not in (J244, J312, A2)]


def make_workbench_book(dir_name: str) -> None:
    ext = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT, name=dir_name,
                           header=HEADER)
    with gedcom.without_a_model():
        built = tree_build.build(ext)
    tree_build.store(ext, built)
    rows = tree_source.tree_rows(overlay.people_csv(ext))
    current.save_draft(dir_name, rows)
    current.write_rows(dir_name, rows)
    current.write_counts(dir_name, built)
    to_check.write(dir_name, ITEMS)
    for scan, text in TEXTS.items():
        storage.write_text(config.ocr_readable_dir(dir_name) / f"{scan}{config.OCR_READABLE_SUFFIX}", text)
