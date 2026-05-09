# Research: Folder Organizer CLI

**Feature**: 001-folder-organizer  
**Phase**: 0 – Technical Research  
**Date**: 2026-05-08

---

## Decision 1: Implementation Language

**Decision**: Python 3.12+

**Rationale**: Python's standard library covers every requirement without adding external dependencies:
- `pathlib.Path` — modern, cross-platform path handling (existence checks, extension extraction, iteration)
- `shutil.move()` — safe atomic file moves within the same filesystem
- `argparse` — built-in CLI argument parsing with automatic help text
- `os.access()` — permission checking before attempting file operations

Zero-dependency distribution means users can run the script directly with any modern Python installation.

**Alternatives considered**:
- Node.js/TypeScript: Requires npm toolchain; `fs` module is lower-level than `pathlib`; no clear advantage for a local file tool
- Go: Good cross-platform binary output but unnecessary for a local utility; longer iteration cycle
- Bash/zsh: Not reliably portable across macOS/Linux/Windows; weak error handling and string processing
- Rust: Excellent performance but adds significant build complexity for a task where sub-second performance is trivially met by Python

---

## Decision 2: File Extension–to–Category Mapping Strategy

**Decision**: Hardcoded Python `dict` of extension → category, bundled with the package

**Rationale**: Deterministic, fast, and human-readable. No runtime dependencies. Easy to extend by editing one constant. Covers 50+ extensions across 7 categories.

| Category   | Extensions (sample)                                 |
|------------|-----------------------------------------------------|
| Images     | jpg, jpeg, png, gif, bmp, tiff, webp, svg, ico, heic |
| Documents  | pdf, doc, docx, xls, xlsx, ppt, pptx, txt, md, csv  |
| Videos     | mp4, mov, avi, mkv, wmv, flv, webm, m4v              |
| Audio      | mp3, wav, flac, aac, ogg, m4a, wma, opus             |
| Archives   | zip, tar, gz, bz2, xz, 7z, rar, dmg, iso             |
| Code       | py, js, ts, java, c, cpp, h, cs, go, rb, rs, sh, json, yaml, toml, xml, sql, html, css |
| Others     | (catch-all for unrecognized or missing extensions)   |

**Alternatives considered**:
- `python-magic` / `libmagic`: Detects type by file content signature, not extension. More accurate but requires a C library system dependency (`brew install libmagic`). Overkill for a user-facing organizer — users understand extension-based sorting.
- `mimetypes` stdlib module: Incomplete database; maps fewer extensions than a handcrafted dict; adds no reliability benefit.
- MIME sniffing (reading file headers): Slow on large folders, adds complexity, and users expect extension-based results.

---

## Decision 3: Filename Conflict Resolution

**Decision**: Counter-suffix pattern — `report (1).pdf`, `report (2).pdf`, …

**Rationale**: Matches macOS Finder's copy convention and is specified explicitly in the feature spec (FR-007, Scenario 3.1). Pattern preserves the original stem and extension, making filenames readable. Implementation: check destination existence; if present, increment counter starting at 1 until a free name is found.

**Alternatives considered**:
- UUID suffix: Unreadable, users can't identify files by name
- Timestamp suffix: Clutters filenames; ties file identity to time of move rather than content
- Error-on-conflict: Blocked by FR-007 which mandates automatic resolution without user intervention

---

## Decision 4: Testing Strategy

**Decision**: pytest 7+ with `tmp_path` fixture for isolated real-filesystem tests

**Rationale**: `tmp_path` (built into pytest) provides a unique temporary directory per test, cleaned up automatically. Tests run against real file operations with no mocking. This catches actual OS permission, path separator, and encoding edge cases that mock-based tests miss.

Test structure:
- `tests/unit/` — test categorization logic, conflict resolver, path validator in isolation
- `tests/integration/` — test full organize flow end-to-end against real temp directories

`pytest-cov` for coverage reporting (dev dependency only).

**Alternatives considered**:
- `unittest` + `tempfile`: More verbose; `tmp_path` fixture is cleaner
- Mocking `shutil.move`: Prevents catching real filesystem edge cases; violates the project's "tests must catch real failures" intent
- No tests: Non-starter given SC-002/SC-003 reliability requirements

---

## Decision 5: CLI Interface Design

**Decision**: `argparse` with positional `path` argument and optional `--dry-run` / `--yes` flags

**Rationale**: Standard Unix CLI conventions. `--dry-run` is universally understood by technical users for preview-without-acting. `--yes` / `-y` allows non-interactive automation. Default behavior (no flags) triggers an interactive confirmation prompt after showing the preview.

```
Usage: folderizer <path> [--dry-run] [--yes] [--help]

Options:
  path          Target folder to organize
  --dry-run     Show what would happen without moving any files
  --yes, -y     Skip confirmation prompt and organize immediately
  --help        Show this message and exit
```

**Alternatives considered**:
- `click` library: Clean API but adds an external dependency; argparse is sufficient
- `typer` library: Adds both `click` and `typing-extensions` dependencies; overkill
- Interactive-only (no flags): Prevents scripted or CI use; poor UX for power users

---

## Decision 6: Project Source Layout

**Decision**: Flat `src/` layout with a single `folderizer/` package

```
folderizer/          ← main package
├── __init__.py
├── __main__.py      ← `python -m folderizer <path>` entry point
├── categorizer.py   ← extension → category mapping + categorize() function
├── organizer.py     ← move files, create subfolders, conflict resolution
├── cli.py           ← argparse setup, interactive confirm, summary output
└── validator.py     ← path validation, permission checks

tests/
├── unit/
│   ├── test_categorizer.py
│   ├── test_organizer.py
│   └── test_validator.py
└── integration/
    └── test_full_flow.py

pyproject.toml       ← project metadata, entry point, dev deps
```

**Rationale**: Single package keeps imports simple. `__main__.py` enables `python -m folderizer` invocation. Separation of concerns keeps each module under 150 lines and independently testable.

**Alternatives considered**:
- Single-file script: Untestable at the unit level; violates SC-004 reliability targets
- `src/` nested layout (PEP 517 src layout): Better for published packages; unnecessary complexity for a local CLI tool

---

## Resolved Clarifications

| Unknown | Resolution |
|---------|------------|
| Language/runtime | Python 3.12+ |
| External dependencies | None (stdlib only) |
| Category mapping source | Hardcoded dict in `categorizer.py` |
| Conflict resolution algorithm | Counter-suffix (1, 2, …) |
| Testing framework | pytest + tmp_path |
| CLI framework | argparse |
| Entry point | `python -m folderizer <path>` or `folderizer <path>` via pyproject.toml scripts |
| Symlink handling | Skip silently (per spec Assumptions) |
| Locked/open file handling | Catch OSError/PermissionError, report, continue (FR-010) |
