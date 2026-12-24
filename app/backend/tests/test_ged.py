"""The family tree file's writer, from the pipeline's own functions (Task 4a, F4).

The publish job's `write_ged` is loaded from the pinned pipeline, so the two writers are held equal by a test,
not by a copy of its code.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from book_to_tree import config
from book_to_tree.export.gedcom import Event, Family, Individual, validate_gedcom

from book2tree_app.core.ged import ged_text, note_lines


@pytest.fixture
def small_build():
    """Three made-up people: a couple and their son."""
    amos = Individual(id="P1", name="Amos Pell", given="Amos", surname="Pell", sex="M", image="0001",
                      source_images=["0001"], events=[Event("BIRT", date="1820")])
    ruth = Individual(id="P2", name="Ruth Hale", given="Ruth", surname="Hale", sex="F", image="0001",
                      source_images=["0001"])
    ned = Individual(id="P3", name="Ned Pell", given="Ned", surname="Pell", sex="M", image="0002",
                     source_images=["0002"])
    key = ("P1", "P2")
    amos.fams.add(key)
    ruth.fams.add(key)
    ned.famc.add(key)
    return SimpleNamespace(individuals={"P1": amos, "P2": ruth, "P3": ned},
                           families={key: Family(husband_id="P1", wife_id="P2", children=["P3"])})


def pinned_run_publish():
    """The publish job's script, from the pinned pipeline. A module loaded by path must be in sys.modules
    before it runs, or its dataclasses fail."""
    spec = importlib.util.spec_from_file_location("run_publish_pinned", config.SCRIPTS_DIR / "run_publish.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_with_no_note_it_writes_what_the_publish_job_writes(small_build):
    _, text = pinned_run_publish().write_ged("bk", Path("x"), small_build, title="T", authors=["A. Writer"])
    assert ged_text("bk", small_build.individuals, small_build.families, title="T", authors=["A. Writer"]) == text


def test_the_note_sits_in_the_header(small_build):
    lines = ged_text("bk", small_build.individuals, small_build.families, title="T", authors=[],
                     head_note="Made by book2tree.").splitlines()
    i = lines.index("1 NOTE Made by book2tree.")
    assert lines[i - 1].startswith("1 DATE") and lines[i + 1] == "0 @S1@ SOUR"
    assert lines.index("0 HEAD") < i


def test_the_note_is_the_only_difference(small_build):
    args = ("bk", small_build.individuals, small_build.families)
    plain = ged_text(*args, title="T", authors=[])
    noted = ged_text(*args, title="T", authors=[], head_note="word " * 90)
    assert noted.count("\r\n") == noted.count("\n")  # the file's own line endings are kept
    plain_lines, noted_lines = plain.splitlines(), noted.splitlines()
    i = noted_lines.index(next(ln for ln in noted_lines if ln.startswith("1 NOTE word")))
    n = len(note_lines("word " * 90))
    assert n >= 3 and noted_lines[:i] + noted_lines[i + n:] == plain_lines
    assert validate_gedcom(noted) == validate_gedcom(plain)


def test_a_long_note_splits_inside_a_word():
    text = ("genealogy " * 60).strip()
    lines = note_lines(text)
    assert len(lines) >= 3 and lines[0].startswith("1 NOTE ") and all(ln.startswith("2 CONC ") for ln in lines[1:])
    assert all(len(ln) <= 207 for ln in lines)
    pieces = [ln.split(" ", 2)[2] for ln in lines]
    assert all(not p.startswith(" ") and not p.endswith(" ") for p in pieces)
    assert "".join(pieces) == text


def test_a_short_note_is_one_line():
    assert note_lines("  Made by book2tree.  ") == ["1 NOTE Made by book2tree."]
