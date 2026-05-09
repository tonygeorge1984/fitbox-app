import pytest
from pathlib import Path
from folderizer.organizer import resolve_conflict, build_plan, PlanEntry


# ---------------------------------------------------------------------------
# resolve_conflict
# ---------------------------------------------------------------------------

def test_no_conflict_returns_same_path(tmp_path):
    dest = tmp_path / "report.pdf"
    assert resolve_conflict(dest) == dest


def test_one_conflict_adds_suffix_1(tmp_path):
    dest = tmp_path / "report.pdf"
    dest.write_text("")
    assert resolve_conflict(dest) == tmp_path / "report (1).pdf"


def test_two_conflicts_adds_suffix_2(tmp_path):
    dest = tmp_path / "report.pdf"
    dest.write_text("")
    (tmp_path / "report (1).pdf").write_text("")
    assert resolve_conflict(dest) == tmp_path / "report (2).pdf"


def test_n_conflicts_increments_to_n(tmp_path):
    dest = tmp_path / "file.txt"
    dest.write_text("")
    for i in range(1, 5):
        (tmp_path / f"file ({i}).txt").write_text("")
    assert resolve_conflict(dest) == tmp_path / "file (5).txt"


def test_no_extension_conflict(tmp_path):
    dest = tmp_path / "README"
    dest.write_text("")
    assert resolve_conflict(dest) == tmp_path / "README (1)"


# ---------------------------------------------------------------------------
# build_plan
# ---------------------------------------------------------------------------

def test_build_plan_empty_folder(tmp_path):
    assert build_plan(tmp_path) == []


def test_build_plan_skips_directories(tmp_path):
    (tmp_path / "subdir").mkdir()
    (tmp_path / "file.jpg").write_text("")
    plan = build_plan(tmp_path)
    assert len(plan) == 1
    assert plan[0].source.name == "file.jpg"


def test_build_plan_skips_symlinks(tmp_path):
    real = tmp_path / "real.jpg"
    real.write_text("")
    link = tmp_path / "link.jpg"
    link.symlink_to(real)
    plan = build_plan(tmp_path)
    sources = [e.source.name for e in plan]
    assert "real.jpg" in sources
    assert "link.jpg" not in sources


def test_build_plan_detects_conflict(tmp_path):
    docs = tmp_path / "Documents"
    docs.mkdir()
    (docs / "report.pdf").write_text("existing")
    (tmp_path / "report.pdf").write_text("incoming")

    plan = build_plan(tmp_path)
    assert len(plan) == 1
    assert plan[0].has_conflict is True
    assert plan[0].destination == docs / "report (1).pdf"
    assert plan[0].original_destination == docs / "report.pdf"


def test_build_plan_no_conflict_flag_when_clear(tmp_path):
    (tmp_path / "photo.jpg").write_text("")
    plan = build_plan(tmp_path)
    assert plan[0].has_conflict is False
    assert plan[0].original_destination is None
