import sys
import pytest
from pathlib import Path
from folderizer.cli import main


# ---------------------------------------------------------------------------
# US1: Organize Files by Category
# ---------------------------------------------------------------------------

def test_basic_organize_seven_categories(tmp_path, monkeypatch):
    """All 7 category types are moved to the correct subfolders."""
    files = {
        "photo.jpg": "Images",
        "report.pdf": "Documents",
        "movie.mp4": "Videos",
        "song.mp3": "Audio",
        "backup.zip": "Archives",
        "script.py": "Code",
        "unknown.xyz": "Others",
    }
    for name in files:
        (tmp_path / name).write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    for name, category in files.items():
        assert (tmp_path / category / name).exists(), f"{name} not in {category}/"
        assert not (tmp_path / name).exists(), f"{name} still at root"


def test_completion_summary_output(tmp_path, monkeypatch, capsys):
    """Summary shows moved count and per-category breakdown."""
    (tmp_path / "photo.jpg").write_text("")
    (tmp_path / "report.pdf").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    out = capsys.readouterr().out
    assert "2 moved" in out
    assert "0 failed" in out
    assert "Documents" in out
    assert "Images" in out


def test_skips_existing_subfolders_contents(tmp_path, monkeypatch):
    """Files already inside subfolders are never moved."""
    sub = tmp_path / "MySubfolder"
    sub.mkdir()
    nested = sub / "nested.pdf"
    nested.write_text("nested")
    (tmp_path / "top.jpg").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    assert nested.exists(), "Nested file in subfolder was incorrectly moved"
    assert (tmp_path / "Images" / "top.jpg").exists()


def test_skips_symlinks(tmp_path, monkeypatch):
    """Symbolic links at top level are not moved."""
    real = tmp_path / "real.jpg"
    real.write_text("")
    link = tmp_path / "link.jpg"
    link.symlink_to(real)

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    assert link.is_symlink(), "Symlink was moved from original location"
    assert (tmp_path / "Images" / "real.jpg").exists()


# ---------------------------------------------------------------------------
# US2: Preview Before Organizing
# ---------------------------------------------------------------------------

def test_dry_run_moves_no_files(tmp_path, monkeypatch):
    """--dry-run shows plan but moves nothing."""
    names = ["photo.jpg", "report.pdf", "song.mp3", "movie.mp4", "backup.zip"]
    for name in names:
        (tmp_path / name).write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--dry-run"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    for name in names:
        assert (tmp_path / name).exists(), f"{name} was moved during dry-run"


def test_dry_run_output(tmp_path, monkeypatch, capsys):
    """--dry-run output contains the expected message."""
    (tmp_path / "photo.jpg").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--dry-run"])
    with pytest.raises(SystemExit):
        main()

    out = capsys.readouterr().out
    assert "Dry run complete. No files were moved." in out


def test_cancel_at_prompt_moves_no_files(tmp_path, monkeypatch):
    """Entering 'n' at the prompt leaves all files in place."""
    (tmp_path / "photo.jpg").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path)])
    monkeypatch.setattr("builtins.input", lambda _: "n")

    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0
    assert (tmp_path / "photo.jpg").exists()


def test_yes_flag_skips_prompt_and_organizes(tmp_path, monkeypatch):
    """--yes skips the confirmation and moves files."""
    (tmp_path / "photo.jpg").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0
    assert (tmp_path / "Images" / "photo.jpg").exists()


def test_short_yes_flag(tmp_path, monkeypatch):
    """-y short form works the same as --yes."""
    (tmp_path / "song.mp3").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "-y"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0
    assert (tmp_path / "Audio" / "song.mp3").exists()


# ---------------------------------------------------------------------------
# US3: Handle Filename Conflicts Safely
# ---------------------------------------------------------------------------

def test_conflict_renames_incoming_file(tmp_path, monkeypatch):
    """Incoming file is renamed when destination already exists."""
    docs = tmp_path / "Documents"
    docs.mkdir()
    (docs / "report.pdf").write_text("original")
    (tmp_path / "report.pdf").write_text("incoming")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    assert (docs / "report.pdf").read_text() == "original"
    assert (docs / "report (1).pdf").exists()
    assert (docs / "report (1).pdf").read_text() == "incoming"


def test_conflict_annotation_in_preview(tmp_path, monkeypatch, capsys):
    """CLI output contains [renamed: conflict] for conflicting files."""
    docs = tmp_path / "Documents"
    docs.mkdir()
    (docs / "report.pdf").write_text("original")
    (tmp_path / "report.pdf").write_text("incoming")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit):
        main()

    out = capsys.readouterr().out
    assert "[renamed: conflict]" in out


def test_multiple_conflicts_increment_counter(tmp_path, monkeypatch):
    """Sequential conflicts get incrementing counter suffixes."""
    docs = tmp_path / "Documents"
    docs.mkdir()
    (docs / "report.pdf").write_text("v1")
    (docs / "report (1).pdf").write_text("v2")
    (tmp_path / "report.pdf").write_text("v3")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0

    assert (docs / "report.pdf").read_text() == "v1"
    assert (docs / "report (1).pdf").read_text() == "v2"
    assert (docs / "report (2).pdf").read_text() == "v3"


# ---------------------------------------------------------------------------
# Edge Cases
# ---------------------------------------------------------------------------

def test_empty_folder_exits_0(tmp_path, monkeypatch, capsys):
    """Empty folder prints informative message and exits 0."""
    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0
    assert "No files found" in capsys.readouterr().out


def test_bad_path_exits_1(tmp_path, monkeypatch):
    """Non-existent path exits with code 1."""
    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path / "nope")])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1


def test_plan_preview_matches_actual_execution(tmp_path, monkeypatch, capsys):
    """Preview and execution are consistent (SC-005)."""
    (tmp_path / "song.mp3").write_text("")
    (tmp_path / "photo.png").write_text("")

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--dry-run"])
    with pytest.raises(SystemExit):
        main()
    dry_run_out = capsys.readouterr().out

    monkeypatch.setattr(sys, "argv", ["folderizer", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit):
        main()

    assert "Audio/song.mp3" in dry_run_out
    assert "Images/photo.png" in dry_run_out
    assert (tmp_path / "Audio" / "song.mp3").exists()
    assert (tmp_path / "Images" / "photo.png").exists()
