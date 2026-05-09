# Implementation Plan: Folder Organizer CLI

**Branch**: `001-folder-organizer` | **Date**: 2026-05-08 | **Spec**: [spec.md](spec.md)  
**Input**: Feature specification from `/specs/001-folder-organizer/spec.md`

## Summary

Build a cross-platform Python 3.12+ CLI tool (`folderizer`) that organizes the top-level files of a user-specified folder into category-named subfolders (Images, Documents, Videos, Audio, Archives, Code, Others) using extension-based classification, with a dry-run preview mode and automatic conflict-safe renaming. No external dependencies — pure Python stdlib.

## Technical Context

**Language/Version**: Python 3.12+  
**Primary Dependencies**: stdlib only — `pathlib`, `shutil`, `argparse`, `sys`, `os`  
**Storage**: N/A (file moves only; no database or persistent state)  
**Testing**: pytest 7+, pytest-cov (dev deps only)  
**Target Platform**: macOS / Linux / Windows (cross-platform via pathlib)  
**Project Type**: CLI tool  
**Performance Goals**: <10 seconds for 100 mixed files (SC-001; trivially met by stdlib shutil.move)  
**Constraints**: Never delete files; never overwrite; process only top-level files; skip symlinks; report-and-continue on locked files  
**Scale/Scope**: Single-user local machine; typical folder of 10–500 files

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

> **Status**: The project constitution has not yet been customized (still contains template placeholders). No enforceable principles exist to evaluate. Gates are implicitly satisfied.

**Post-Phase 1 re-check**: Design decisions are consistent with common-sense software quality principles:
- Single-responsibility modules (categorizer, organizer, cli, validator)
- Pure-stdlib, no hidden dependencies
- All user-visible paths validated before use
- Test coverage planned for all core logic

No violations to justify.

## Project Structure

### Documentation (this feature)

```text
specs/001-folder-organizer/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   └── cli-contract.md
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
folderizer/
├── __init__.py          # Package version
├── __main__.py          # Entry point: `python -m folderizer`
├── categorizer.py       # Extension → Category mapping; categorize() function
├── organizer.py         # Move files, create subfolders, conflict resolution
├── cli.py               # argparse setup, interactive confirm, summary output
└── validator.py         # TargetFolder path validation and permission checks

tests/
├── unit/
│   ├── test_categorizer.py   # Test extension mapping, edge cases
│   ├── test_organizer.py     # Test move logic, conflict resolution
│   └── test_validator.py     # Test path validation, error messages
└── integration/
    └── test_full_flow.py     # End-to-end against real tmp_path directories

pyproject.toml           # Project metadata, entry_points, dev deps
```

**Structure Decision**: Single flat package (Option 1). CLI tool with no frontend/backend split. All logic in `folderizer/` with clear module separation. Entry point registered as `folderizer` console script via `pyproject.toml`.

## Complexity Tracking

> No Constitution violations to justify.

---

## Implementation Approach

### Module Responsibilities

#### `validator.py`
- `validate_folder(path: str | Path) -> TargetFolder` — raises `ValueError` with human-readable message on any validation failure
- Checks: exists, is_dir, os.access(R_OK), os.access(W_OK)

#### `categorizer.py`
- `CATEGORY_MAP: dict[str, str]` — extension → category name (50+ entries)
- `categorize(file: Path) -> str` — returns category name for any file
- Fallback: `"Others"` for unrecognized/empty extension

#### `organizer.py`
- `build_plan(folder: TargetFolder) -> OrganizePlan` — scans folder, categorizes all top-level files, computes destinations, detects and resolves conflicts
- `execute_plan(plan: OrganizePlan) -> OrganizeReport` — creates subfolders, moves files, catches errors per file
- `resolve_conflict(destination: Path) -> tuple[Path, int]` — counter-suffix algorithm

#### `cli.py`
- `main()` — entry point; parses args; calls validator → organizer → prints results
- Renders plan preview (aligned columns), progress tick per file, summary
- Interactive `[y/N]` prompt (bypassed by `--yes`)

#### `__main__.py`
```python
from folderizer.cli import main
main()
```

### Key Algorithms

**Conflict resolution** (from data-model.md):
```python
def resolve_conflict(destination: Path) -> Path:
    stem, suffix, parent = destination.stem, destination.suffix, destination.parent
    counter = 1
    candidate = destination
    while candidate.exists():
        candidate = parent / f"{stem} ({counter}){suffix}"
        counter += 1
    return candidate
```

**File discovery** (top-level only, skip dirs/symlinks):
```python
items = [
    p for p in folder_path.iterdir()
    if p.is_file() and not p.is_symlink()
]
```

**Subfolder creation** (idempotent):
```python
subfolder = folder_path / category_name
subfolder.mkdir(exist_ok=True)
```

### Error Handling Strategy

| Scenario | Handling |
|----------|----------|
| Path does not exist | `validator.py` raises `ValueError`; cli exits with code 1 to stderr |
| Path not readable/writable | `validator.py` raises `ValueError`; cli exits with code 2 to stderr |
| File move fails (OSError/PermissionError) | Caught in `execute_plan()`; added to `failed_files`; processing continues |
| Subfolder creation fails | Propagated as fatal error (would indicate OS/permission issue affecting all moves) |
| Partial failure | Exit code 3 after reporting all individual failures |

### Testing Plan

**Unit tests** (no filesystem — use `Path` mocks where needed):
- `test_categorizer.py`: Every category's sample extension → correct category; empty extension → Others; uppercase extensions → correctly lowercased
- `test_organizer.py`: `resolve_conflict()` with 0, 1, N existing files; `build_plan()` empty folder; `build_plan()` with symlinks and dirs (excluded)
- `test_validator.py`: Non-existent path, file path (not dir), non-readable dir, non-writable dir

**Integration tests** (using `pytest tmp_path`):
- Organize mixed 7-category folder → all files in correct subfolders
- Dry-run mode → zero filesystem changes
- Conflict handling → `report (1).pdf` naming
- Partial failure → failed file reported, others still moved
- Empty folder → clean exit code 0
- Existing subfolders not disturbed
