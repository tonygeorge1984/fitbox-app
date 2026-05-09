# Tasks: Folder Organizer CLI

**Input**: Design documents from `/specs/001-folder-organizer/`
**Prerequisites**: plan.md ✓, spec.md ✓, research.md ✓, data-model.md ✓, contracts/cli-contract.md ✓

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Maps to user story from spec.md (US1, US2, US3)
- Paths follow single-project layout from plan.md

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Create the package skeleton and configuration so all story phases have a place to land.

- [x] T001 Create directory structure: `folderizer/`, `tests/unit/`, `tests/integration/` at repository root
- [x] T002 Create `pyproject.toml` with package name `folderizer`, version `0.1.0`, `requires-python = ">=3.10"`, console script `folderizer = folderizer.cli:main`, and dev dep `pytest>=7`
- [x] T003 [P] Create `folderizer/__init__.py` with `__version__ = "0.1.0"` and package docstring
- [x] T004 [P] Create `folderizer/__main__.py` that calls `from folderizer.cli import main; main()` to enable `python -m folderizer`

**Checkpoint**: `pip install -e ".[dev]"` succeeds; `folderizer --help` exits without error

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure required by ALL user stories — cannot start story work until this phase is complete.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [x] T005 Implement `validate_folder(path: str | Path) -> Path` in `folderizer/validator.py`: check path exists (exit 1), is a directory (exit 1), is readable via `os.access(R_OK)` (exit 2), is writable via `os.access(W_OK)` (exit 2); raise `SystemExit` with human-readable message to stderr on failure
- [x] T006 [P] Implement `CATEGORY_MAP: dict[str, str]` and `categorize(file: Path) -> str` in `folderizer/categorizer.py`: map 50+ lowercase extensions to the 7 categories defined in data-model.md (Images, Documents, Videos, Audio, Archives, Code, Others); return `"Others"` for unknown or empty extension

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 — Organize Files by Category (Priority: P1) 🎯 MVP

**Goal**: User provides a folder path, confirms, and all top-level files are moved into category-named subfolders.

**Independent Test**: Point the app at a temp folder with 7 mixed-type files (one per category), run with `--yes`, verify each file is in the correct subfolder and the source locations are empty.

### Tests for User Story 1

> **Write these tests FIRST — they must FAIL before implementation begins**

- [x] T007 [P] [US1] Write unit tests in `tests/unit/test_validator.py`: non-existent path → SystemExit with code 1; file path (not dir) → SystemExit code 1; non-readable dir → SystemExit code 2; non-writable dir → SystemExit code 2
- [x] T008 [P] [US1] Write unit tests in `tests/unit/test_categorizer.py`: one extension per category maps correctly; unknown extension → `"Others"`; no extension → `"Others"`; uppercase extension (`.JPG`) → `"Images"` (case-insensitive)

### Implementation for User Story 1

- [x] T009 [US1] Implement `build_plan(folder: Path) -> list[tuple[Path, Path]]` in `folderizer/organizer.py`: use `folder.iterdir()` to discover top-level entries; skip non-files and symlinks; call `categorize()` on each; compute destination as `folder / category_name / file.name`; return list of `(source, destination)` pairs
- [x] T010 [US1] Implement `execute_plan(plan: list[tuple[Path, Path]]) -> tuple[int, int, list[tuple[Path, str]]]` in `folderizer/organizer.py`: create each destination's parent dir with `mkdir(exist_ok=True)`; move via `shutil.move(str(src), str(dst))`; catch `OSError`/`PermissionError` per file (collect failures, continue); return `(moved_count, failed_count, failed_list)`
- [x] T011 [US1] Implement `main()` entry point and argument parser in `folderizer/cli.py`: positional `path` arg; `--dry-run` flag; `--yes`/`-y` flag; `--version` flag (print version, exit 0)
- [x] T012 [US1] Implement full organize flow in `folderizer/cli.py main()`: call `validate_folder`; call `build_plan`; print aligned plan preview (filename → destination); prompt `[y/N]` if not `--yes` and not `--dry-run`; on confirm call `execute_plan`; print completion summary with per-category counts (FR-009) and list of failed files with error text (FR-010); set exit code 3 if any failures
- [x] T013 [US1] Write integration test in `tests/integration/test_full_flow.py` using `pytest tmp_path`: create 7 files (one per category) in a temp folder; run `main()` with `--yes`; assert each file exists at expected subfolder path and source location is empty; assert exit code 0

**Checkpoint**: US1 fully functional — `folderizer ~/test-folder --yes` moves all files correctly

---

## Phase 4: User Story 2 — Preview Before Organizing (Priority: P2)

**Goal**: User sees a full plan of proposed moves without any files being moved, then chooses to proceed or cancel.

**Independent Test**: Run `folderizer <path> --dry-run` on a populated folder; assert zero files were moved afterward; assert every file was listed in output. Then run without `--dry-run`, enter `n` at the prompt; assert zero files were moved.

### Tests for User Story 2

> **Write these tests FIRST — they must FAIL before implementation begins**

- [x] T014 [P] [US2] Write integration tests in `tests/integration/test_full_flow.py`: `--dry-run` on a 5-file folder → all files remain at original paths; cancel (`n` to prompt, simulated via `monkeypatch`) → all files remain; `--yes` skips prompt and moves files

### Implementation for User Story 2

- [x] T015 [US2] Implement `--dry-run` branch in `folderizer/cli.py main()`: after displaying plan, skip `execute_plan()` call entirely, print `"Dry run complete. No files were moved."`, exit 0
- [x] T016 [US2] Implement cancel flow in `folderizer/cli.py main()`: when user enters anything other than `y`/`Y` at the `[y/N]` prompt, print `"Cancelled. No files were moved."` and exit 0
- [x] T017 [US2] Verify `--yes` / `-y` path in `folderizer/cli.py main()` skips the confirmation prompt entirely and proceeds directly to `execute_plan()`

**Checkpoint**: US1 + US2 both work — `--dry-run` previews, cancel aborts, `--yes` skips confirm

---

## Phase 5: User Story 3 — Handle Filename Conflicts Safely (Priority: P3)

**Goal**: When a file with the same name already exists at the destination, the incoming file is automatically renamed with a counter suffix and the user is notified.

**Independent Test**: Create `Documents/report.pdf` in the target folder's subfolder already; then organize a folder where `report.pdf` is a top-level file. Verify the moved file lands at `Documents/report (1).pdf`, the original `Documents/report.pdf` is untouched, and the CLI output shows `[renamed: conflict]`.

### Tests for User Story 3

> **Write these tests FIRST — they must FAIL before implementation begins**

- [x] T018 [P] [US3] Write unit tests in `tests/unit/test_organizer.py` for `resolve_conflict(destination: Path) -> Path` using `tmp_path`: no existing file → returns same path unchanged; one existing file → returns `stem (1).suffix`; two existing files → returns `stem (2).suffix`; n existing files → correctly increments to n
- [x] T019 [P] [US3] Write integration test in `tests/integration/test_full_flow.py`: pre-create `Documents/report.pdf` in target; organize a folder containing top-level `report.pdf`; assert `Documents/report.pdf` is unchanged; assert `Documents/report (1).pdf` exists; assert CLI output contains `[renamed: conflict]`

### Implementation for User Story 3

- [x] T020 [US3] Implement `resolve_conflict(destination: Path) -> Path` in `folderizer/organizer.py`: counter-suffix loop per data-model.md algorithm — while `destination.exists()`, try `f"{stem} ({counter}){suffix}"` with incrementing counter; return first non-existing path
- [x] T021 [US3] Integrate conflict detection into `build_plan()` in `folderizer/organizer.py`: after computing each `destination`, call `resolve_conflict(destination)`; if returned path differs from original, record conflict (original name, resolved name) alongside the plan entry; return augmented plan list with conflict metadata
- [x] T022 [US3] Add conflict annotation to CLI output in `folderizer/cli.py`: in plan preview, append `[renamed: conflict]` to any file with a conflict record (FR-007 user notification); show resolved name as the destination in the preview

**Checkpoint**: All 3 user stories independently functional — conflicts resolved, user notified, no overwriting

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Completion validation, contract conformance, and UX polish across all stories.

- [x] T023 [P] Verify all CLI exit codes match `contracts/cli-contract.md` in `folderizer/cli.py`: 0 = success or dry-run or empty folder; 1 = bad path; 2 = permission error; 3 = partial failure (at least one file failed)
- [x] T024 [P] Add empty-folder handling in `folderizer/cli.py main()`: if `build_plan()` returns an empty list, print `"No files found to organize."` and exit 0 (no prompt shown)
- [x] T025 Run `pytest --cov=folderizer --cov-report=term-missing` and fix any failing tests; confirm all acceptance scenarios from spec.md pass

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Requires Phase 1 complete — **blocks all user story phases**
- **US1 (Phase 3)**: Requires Phase 2 — this is the MVP; all subsequent stories build on it
- **US2 (Phase 4)**: Requires Phase 2 only (independently testable); integrates with US1 CLI
- **US3 (Phase 5)**: Requires Phase 2 only (independently testable); extends Phase 3 organizer
- **Polish (Phase 6)**: Requires all desired story phases complete

### User Story Dependencies

- **US1 (P1)**: Depends on Foundational only — no story dependencies
- **US2 (P2)**: Depends on Foundational only — can start in parallel with US1 after Phase 2
- **US3 (P3)**: Depends on Foundational only — can start in parallel with US1/US2 after Phase 2

### Within Each User Story

- Tests MUST be written first and confirmed failing before implementation
- `build_plan()` (T009) before `execute_plan()` (T010)
- Organizer logic (T009, T010) before CLI integration (T011, T012)
- Core flow complete before polish tasks

---

## Parallel Opportunities

### Phase 3 (US1) — Parallel start

```
# After T005 + T006 complete, launch all in parallel:
T007: tests/unit/test_validator.py
T008: tests/unit/test_categorizer.py
```

### Phase 5 (US3) — Parallel tests

```
# Launch both test files in parallel:
T018: tests/unit/test_organizer.py (resolve_conflict unit tests)
T019: tests/integration/test_full_flow.py (conflict integration test)
```

### Phase 6 — Parallel polish

```
# These touch different files:
T023: folderizer/cli.py exit codes
T024: folderizer/cli.py empty folder
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (**critical** — blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Run integration test, manually test on a real Downloads folder with `--yes`
5. Demo / confirm value before building preview or conflict features

### Incremental Delivery

1. Setup + Foundational → skeleton ready
2. + US1 → **MVP**: Organizes files, handles errors, prints summary
3. + US2 → Preview mode, cancel flow, non-interactive `--yes`
4. + US3 → Conflict-safe renaming with user notification
5. + Polish → Contract conformance, empty folder, full test pass

### Parallel Team Strategy

With two developers after Phase 2 completes:

- **Developer A**: US1 (T007–T013) — organizer core + CLI
- **Developer B**: US2 (T014–T017) + US3 (T018–T022) — preview & conflict features

Both merge cleanly since US2/US3 extend existing functions rather than replacing them.

---

## Notes

- `[P]` tasks operate on different files and have no incomplete dependencies — safe to parallelize
- Each user story phase ends with a checkpoint that is independently testable
- Commit after each task or checkpoint
- Never skip the test-first step in each story phase — the integration tests are the acceptance criteria
- SC-002 and SC-003 (zero silent skips, zero data loss) are verified by the integration tests
