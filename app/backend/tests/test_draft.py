"""Making a workbench book's draft — Task 5 (D6, D17, D18): our team's review asked through the upload gate's
own rules, the source checked, and the owner's questions and the draft written."""

from __future__ import annotations

import pytest
from book_to_tree import config, storage
from book_to_tree.dedup.pipeline import MERGE_AUDIT_FILENAME
from book_to_tree.export import gedcom
from book_to_tree.review import overlay, tree_build, upload_gate

from book2tree_app.core import current, to_check
from book2tree_app.core.draft import (
    NotReady,
    book_prefixes,
    check_source,
    make_draft,
    page_texts,
    review_refusals,
)
from tests.books import make_merged_book

from .test_compile import AUDIT, C1, C2, RECORDS, merged_rows

DIR = "bk"


def approve(ext, *, merge_lead=True, tree_lead=True, version=True):
    """Both reviews approved as rule 3 asks: a reviewer and a lead (two people) on the merge review, and a
    lead who is not the merge reviewer on the tree review, with the stored tree's version."""
    ov = overlay.load(overlay.overlay_path(ext))
    rv = overlay.empty_review() | {"reviewerId": "rev-amaka", "reviewerName": "Amaka",
                                    "reviewerAt": "2026-11-18T10:00:00+00:00",
                                    "reviewerVerdict": "reviewer_approved"}
    if merge_lead:
        rv |= {"verdict": "approved", "leadId": "lead-brian", "leadName": "Brian",
               "leadAt": "2026-11-19T10:00:00+00:00"}
    ov["review"] = rv
    if tree_lead:
        ov["treeReview"] = overlay.empty_tree_review() | {
            "verdict": "approved", "leadId": "lead-clorinda", "leadName": "Clorinda",
            "leadAt": "2026-11-20T10:00:00+00:00",
            "approvedVersion": upload_gate.tree_version(ext, tree_build.stored(ext)) if version else None}
    overlay.save(overlay.overlay_path(ext), ov)


@pytest.fixture
def tmp_merged_book():
    ext = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), audit=AUDIT, name=DIR)
    with gedcom.without_a_model():
        tree_build.store(ext, tree_build.build(ext))
    return ext


@pytest.fixture
def tmp_book():
    ext = make_merged_book(config.EXTRACTED_DIR, RECORDS, merged=merged_rows(), name=DIR)
    (ext / MERGE_AUDIT_FILENAME).unlink()
    return ext


def same(a, b):
    return a == b


def test_book_prefixes_are_extracted_first():
    assert book_prefixes(DIR) == [config.EXTRACTED_DIR / DIR, config.OCR_OUTPUT_DIR / DIR, config.IMAGES_DIR / DIR]


def test_review_refusals_name_every_missing_approval(tmp_merged_book):
    approve(tmp_merged_book, merge_lead=False, tree_lead=False)
    reasons = review_refusals(DIR, same_person=same)
    assert any("no lead approved its merge review" in r for r in reasons)
    assert any("no lead approved its tree review" in r for r in reasons)


def test_a_tree_changed_since_approval_is_refused(tmp_merged_book):
    approve(tmp_merged_book)
    ov = overlay.load(overlay.overlay_path(tmp_merged_book))
    ov["treeReview"]["approvedVersion"] = {"commit": "c" * 40, "digest": "0" * 64}
    overlay.save(overlay.overlay_path(tmp_merged_book), ov)
    assert any("not the approved version" in r for r in review_refusals(DIR, same_person=same))


def test_an_approved_book_passes(tmp_merged_book):
    approve(tmp_merged_book)
    assert review_refusals(DIR, same_person=same) == []


def test_one_person_as_reviewer_and_lead_is_refused(tmp_merged_book):
    approve(tmp_merged_book)
    reasons = review_refusals(DIR, same_person=lambda a, b: True)
    assert any("two different people" in r for r in reasons)


def test_an_unreadable_review_file_is_a_refusal_not_a_pass(tmp_merged_book):
    approve(tmp_merged_book)
    storage.write_text(overlay.overlay_path(tmp_merged_book), "{ not json")
    [reason] = review_refusals(DIR, same_person=same)
    assert "review file" in reason and "JSONDecodeError" in reason


def test_a_held_book_is_refused(tmp_merged_book, monkeypatch):
    from book_to_tree.batch import machine_hold

    approve(tmp_merged_book)
    monkeypatch.setattr(machine_hold, "read", lambda d: machine_hold.Hold(reason="the mender did not finish",
                                                                          since="2026-11-20T10:00:00+00:00"))
    assert any("held out of review" in r for r in review_refusals(DIR, same_person=same))


def test_check_source_names_what_is_missing(tmp_book):
    with pytest.raises(NotReady) as e:
        check_source(DIR)
    assert MERGE_AUDIT_FILENAME in str(e.value) and "no stored tree" in str(e.value)


def test_check_source_passes_a_complete_book(tmp_merged_book):
    check_source(DIR)


def test_make_draft_writes_the_questions_the_draft_and_the_counts(tmp_merged_book):
    approve(tmp_merged_book)
    items = make_draft(DIR)
    assert ("same_name_nearby", (C1, C2)) in [(i.kind, i.people) for i in items]
    assert to_check.read(DIR) == items
    assert current.is_workbench_book(DIR)
    assert {r["id"] for r in current.read_rows(DIR)} == {r["id"] for r in current.draft_rows(DIR)}
    assert current.counts(DIR) == {"people": len(tree_build.stored(tmp_merged_book).individuals)}


def test_make_draft_reads_each_page_text(tmp_merged_book, monkeypatch):
    """The page texts reach the checks as the page's printed lines."""
    from book2tree_app.checks import only_mentioned

    approve(tmp_merged_book)
    page = config.ocr_readable_dir(DIR) / f"060{config.OCR_READABLE_SUFFIX}"
    storage.write_text(page, "Carl Brown was born in 1822.\nHe moved west.\n")
    seen = {}
    real = only_mentioned.mentions

    def spy(rows, texts, *, kept):
        seen.update(texts)
        return real(rows, texts, kept=kept)

    monkeypatch.setattr(only_mentioned, "mentions", spy)
    make_draft(DIR)
    assert seen["060"] == "Carl Brown was born in 1822.\nHe moved west."


def test_make_draft_keeps_out_whom_the_role_filter_kept(tmp_merged_book, monkeypatch):
    """A person the role filter read a role word on and KEPT is handed to the mentions check as kept."""
    from book_to_tree.extract_catch_all import role_person_filter

    from book2tree_app.checks import only_mentioned

    approve(tmp_merged_book)
    storage.write_rows(tmp_merged_book / role_person_filter.AUDIT_FILENAME, role_person_filter.AUDIT_COLUMNS,
                       [dict.fromkeys(role_person_filter.AUDIT_COLUMNS, "") | {"action": "kept", "id": C1},
                        dict.fromkeys(role_person_filter.AUDIT_COLUMNS, "") | {"action": "tagged", "id": C2}])
    seen = {}
    real = only_mentioned.mentions

    def spy(rows, texts, *, kept):
        seen["kept"] = set(kept)
        return real(rows, texts, kept=kept)

    monkeypatch.setattr(only_mentioned, "mentions", spy)
    make_draft(DIR)
    assert seen["kept"] == {C1}


def test_page_texts_finds_a_scan_named_for_its_image():
    # The questions read the pages (over the page, only mentioned): a row's "0047.jpg" must reach "0047.txt".
    storage.write_text(config.ocr_readable_dir("pt") / f"0047{config.OCR_READABLE_SUFFIX}", "5. Ruth Calloway.\n")
    assert page_texts("pt", [{"image": "0047.jpg"}, {"image": "0048.jpg"}]) == {"0047.jpg": "5. Ruth Calloway."}
