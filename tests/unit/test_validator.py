import os
import pytest
from pathlib import Path
from folderizer.validator import validate_folder


def test_nonexistent_path_exits_1(tmp_path):
    with pytest.raises(SystemExit) as exc:
        validate_folder(tmp_path / "does_not_exist")
    assert exc.value.code == 1


def test_file_path_exits_1(tmp_path):
    f = tmp_path / "file.txt"
    f.write_text("")
    with pytest.raises(SystemExit) as exc:
        validate_folder(f)
    assert exc.value.code == 1


def test_valid_directory_returns_resolved_path(tmp_path):
    result = validate_folder(tmp_path)
    assert result == tmp_path.resolve()


def test_accepts_string_path(tmp_path):
    result = validate_folder(str(tmp_path))
    assert result == tmp_path.resolve()


@pytest.mark.skipif(os.getuid() == 0, reason="Cannot test permissions as root")
def test_non_readable_dir_exits_2(tmp_path):
    restricted = tmp_path / "restricted"
    restricted.mkdir()
    restricted.chmod(0o000)
    try:
        with pytest.raises(SystemExit) as exc:
            validate_folder(restricted)
        assert exc.value.code == 2
    finally:
        restricted.chmod(0o755)


@pytest.mark.skipif(os.getuid() == 0, reason="Cannot test permissions as root")
def test_non_writable_dir_exits_2(tmp_path):
    readonly = tmp_path / "readonly"
    readonly.mkdir()
    readonly.chmod(0o444)
    try:
        with pytest.raises(SystemExit) as exc:
            validate_folder(readonly)
        assert exc.value.code == 2
    finally:
        readonly.chmod(0o755)
