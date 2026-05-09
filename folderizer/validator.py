import os
import sys
from pathlib import Path


def validate_folder(path: str | Path) -> Path:
    folder = Path(path).expanduser().resolve()

    if not folder.exists():
        print(f"Error: Folder not found: {folder}", file=sys.stderr)
        raise SystemExit(1)

    if not folder.is_dir():
        print(f"Error: Path is not a folder: {folder}", file=sys.stderr)
        raise SystemExit(1)

    if not os.access(folder, os.R_OK):
        print(f"Error: Cannot read folder: {folder}", file=sys.stderr)
        raise SystemExit(2)

    if not os.access(folder, os.W_OK):
        print(f"Error: Cannot write to folder: {folder}", file=sys.stderr)
        raise SystemExit(2)

    return folder
