# Quickstart: Folder Organizer CLI

**Feature**: 001-folder-organizer  
**Date**: 2026-05-08

---

## Prerequisites

- Python 3.12 or later
- No external dependencies required

Check your Python version:
```bash
python3 --version
```

---

## Installation

### Option A: Run directly (no install)

Clone or download the project, then run from the project root:

```bash
python -m folderizer ~/Downloads
```

### Option B: Install with pip (editable)

```bash
# From the project root
pip install -e .
folderizer ~/Downloads
```

### Option C: Install from wheel (distribution)

```bash
pip install folderizer-1.0.0-py3-none-any.whl
folderizer ~/Downloads
```

---

## Basic Usage

### 1. Preview what will happen (recommended first step)

See every file's proposed destination without moving anything:

```bash
folderizer ~/Downloads --dry-run
```

Output:
```
Scanning: /Users/you/Downloads
Found 24 files to organize:

  budget-2026.xlsx      →  Documents/budget-2026.xlsx
  family-photo.jpg      →  Images/family-photo.jpg
  project.zip           →  Archives/project.zip
  script.py             →  Code/script.py
  mystery.abc           →  Others/mystery.abc
  ...

Dry run complete. No files were moved.
```

### 2. Organize with confirmation

Run without `--dry-run` to get an interactive confirmation prompt:

```bash
folderizer ~/Downloads
```

Review the plan, then type `y` to proceed or `n` to cancel.

### 3. Organize without prompting

Skip the confirmation for scripting or batch use:

```bash
folderizer ~/Downloads --yes
```

---

## Common Examples

```bash
# Organize your Desktop
folderizer ~/Desktop

# Organize a specific project download folder (skip confirm)
folderizer /Volumes/ExternalDrive/Downloads --yes

# Preview before organizing a read-only backup (dry-run always safe)
folderizer ~/Dropbox --dry-run
```

---

## Understanding the Output

### File categories

| Subfolder | File types |
|-----------|------------|
| `Images/` | jpg, jpeg, png, gif, bmp, svg, heic, … |
| `Documents/` | pdf, docx, xlsx, pptx, txt, md, csv, … |
| `Videos/` | mp4, mov, avi, mkv, … |
| `Audio/` | mp3, wav, flac, aac, … |
| `Archives/` | zip, tar.gz, 7z, rar, … |
| `Code/` | py, js, ts, java, go, html, css, json, … |
| `Others/` | Anything not recognized |

### Conflict resolution

If a destination file already exists, the incoming file is automatically renamed:

```
report.pdf  →  Documents/report (1).pdf  [renamed: conflict]
```

The original file is never overwritten.

### Failed files

Files that cannot be moved (e.g., locked by another process) are reported individually:

```
Failed files:
  - locked-file.pdf: PermissionError: [Errno 1] Operation not permitted
```

All other files are still processed — one failure does not abort the run.

---

## Exit Codes

| Code | Meaning |
|------|---------|
| `0` | Success (all files moved, or dry-run, or empty folder) |
| `1` | Bad path (does not exist or is not a directory) |
| `2` | Permission denied (cannot read or write the folder) |
| `3` | Partial failure (some files could not be moved) |

---

## Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run with coverage
pytest --cov=folderizer --cov-report=term-missing
```
