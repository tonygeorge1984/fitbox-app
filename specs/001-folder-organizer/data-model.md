# Data Model: Folder Organizer CLI

**Feature**: 001-folder-organizer  
**Phase**: 1 – Design  
**Date**: 2026-05-08

---

## Entities

### 1. `TargetFolder`

The root directory provided by the user that will be organized.

| Field | Type | Description |
|-------|------|-------------|
| `path` | `Path` | Absolute path to the folder |
| `exists` | `bool` | Whether the path exists on disk |
| `is_dir` | `bool` | Whether the path is a directory (not a file) |
| `is_readable` | `bool` | Whether the process can list directory contents |
| `is_writable` | `bool` | Whether the process can create/move files inside |

**Validation Rules**:
- `path` must exist → error: "Folder not found: {path}"
- `path` must be a directory → error: "Path is not a folder: {path}"
- `path` must be readable → error: "Cannot read folder: {path}"
- `path` must be writable → error: "Cannot write to folder: {path}"

---

### 2. `FileItem`

An individual file discovered at the top level of `TargetFolder`. Directories and symbolic links are excluded from processing.

| Field | Type | Description |
|-------|------|-------------|
| `path` | `Path` | Absolute path to the file |
| `name` | `str` | Original filename (e.g., `report.pdf`) |
| `stem` | `str` | Name without extension (e.g., `report`) |
| `extension` | `str` | Lowercase extension without dot (e.g., `pdf`); empty string if none |
| `category` | `str` | Assigned category name (e.g., `Documents`) |
| `destination` | `Path` | Proposed destination path within a `Subfolder` |

**State Transitions**:
```
DISCOVERED → CATEGORIZED → DESTINATION_COMPUTED → [CONFLICT_RESOLVED] → MOVED | FAILED
```

**Validation Rules**:
- Only top-level entries: `item.parent == target_folder.path`
- Must be a regular file: `item.is_file()` is true
- Not a symbolic link: `item.is_symlink()` is false → silently skip

---

### 3. `Category`

A named classification that maps a set of file extensions to a destination subfolder.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Display name (e.g., `Images`) |
| `extensions` | `frozenset[str]` | Lowercase extensions belonging to this category (e.g., `{"jpg", "png", "gif"}`) |
| `subfolder_name` | `str` | Name of the subfolder to create (same as `name`) |

**Predefined Categories** (ordered by lookup priority):

| Name | Sample Extensions |
|------|-------------------|
| `Images` | jpg, jpeg, png, gif, bmp, tiff, webp, svg, ico, heic, raw |
| `Documents` | pdf, doc, docx, xls, xlsx, ppt, pptx, txt, md, rtf, csv, odt, ods |
| `Videos` | mp4, mov, avi, mkv, wmv, flv, webm, m4v, mpg, mpeg |
| `Audio` | mp3, wav, flac, aac, ogg, m4a, wma, opus, aiff |
| `Archives` | zip, tar, gz, bz2, xz, 7z, rar, dmg, iso, tgz |
| `Code` | py, js, ts, java, c, cpp, h, cs, go, rb, rs, sh, json, yaml, yml, toml, xml, sql, html, css, php, swift, kt, dart |
| `Others` | (catch-all — any unrecognized or empty extension) |

**Lookup Algorithm**:
1. Lowercase the file extension
2. Linear scan of categories (Images → Documents → … → Code)
3. If found in any `extensions` set → assign that `Category`
4. If not found → assign `Others`

---

### 4. `Subfolder`

A directory that will be created (if it does not exist) inside `TargetFolder` to hold a category's files.

| Field | Type | Description |
|-------|------|-------------|
| `path` | `Path` | Absolute path: `target_folder.path / category.subfolder_name` |
| `name` | `str` | Directory name (matches `Category.subfolder_name`) |
| `exists_before` | `bool` | Whether this subfolder already existed before organizing |

**Creation Rule**: Created with `path.mkdir(exist_ok=True)` — no error if already exists.

---

### 5. `OrganizePlan`

An in-memory plan computed during the dry-run or preview phase. Contains all proposed moves before any filesystem change.

| Field | Type | Description |
|-------|------|-------------|
| `source_folder` | `TargetFolder` | The folder being organized |
| `items` | `list[FileItem]` | All files discovered and categorized |
| `subfolders` | `dict[str, Subfolder]` | Categories → subfolders to create |
| `conflicts` | `list[ConflictRecord]` | Files that required renaming due to conflicts |
| `total_files` | `int` | Count of all `FileItem` entries |
| `category_counts` | `dict[str, int]` | Count of files per category |

---

### 6. `ConflictRecord`

Created when a file's proposed destination already exists, capturing the original and resolved names.

| Field | Type | Description |
|-------|------|-------------|
| `file_item` | `FileItem` | The incoming file (its `destination` is already updated to the resolved name) |
| `original_destination` | `Path` | The first-choice path that already existed |
| `resolved_destination` | `Path` | The actual destination after counter-suffix applied |
| `counter` | `int` | The suffix number used (e.g., 1 for `report (1).pdf`) |

**Resolution Algorithm**:
```python
def resolve_conflict(destination: Path) -> Path:
    stem = destination.stem
    suffix = destination.suffix
    parent = destination.parent
    counter = 1
    while destination.exists():
        destination = parent / f"{stem} ({counter}){suffix}"
        counter += 1
    return destination
```

---

### 7. `MoveResult`

Records the outcome of a single file move operation.

| Field | Type | Description |
|-------|------|-------------|
| `file_item` | `FileItem` | The file that was moved |
| `success` | `bool` | Whether the move succeeded |
| `error` | `str | None` | Error message if move failed (OSError/PermissionError text) |

---

### 8. `OrganizeReport`

Summary generated after all moves complete.

| Field | Type | Description |
|-------|------|-------------|
| `plan` | `OrganizePlan` | The plan that was executed |
| `results` | `list[MoveResult]` | Per-file move outcomes |
| `total_moved` | `int` | Count of successfully moved files |
| `total_failed` | `int` | Count of files that could not be moved |
| `failed_files` | `list[MoveResult]` | Subset of results where `success == False` |

---

## Entity Relationships

```
TargetFolder
    │
    ├── contains (1..N) ──► FileItem
    │                           │
    │                           ├── assigned_to (1..1) ──► Category
    │                           │                              │
    │                           │                         maps_to (1..1) ──► Subfolder
    │                           │
    │                           └── may_produce (0..1) ──► ConflictRecord
    │
    └── summarized_as (1..1) ──► OrganizePlan
                                     │
                                     └── executed_as (0..1) ──► OrganizeReport
                                                                     │
                                                                     └── produces (1..N) ──► MoveResult
```

---

## State Machine: FileItem Processing

```
                     ┌──────────────────┐
                     │   DISCOVERED     │
                     │ (path found in   │
                     │  target folder)  │
                     └────────┬─────────┘
                              │ classify(extension)
                              ▼
                     ┌──────────────────┐
                     │   CATEGORIZED    │
                     │ (category set)   │
                     └────────┬─────────┘
                              │ compute_destination()
                              ▼
                     ┌──────────────────┐
                     │  DEST_COMPUTED   │
                     │ (destination     │
                     │  path set)       │
                     └────────┬─────────┘
                              │
               ┌──────────────┴──────────────┐
               │ conflict?                   │ no conflict
               ▼                             ▼
     ┌──────────────────┐          ┌──────────────────┐
     │ CONFLICT_RESOLVED│          │     READY        │
     │ (destination     │          │ (destination     │
     │  renamed)        │          │  unchanged)      │
     └────────┬─────────┘          └────────┬─────────┘
               └──────────────┬─────────────┘
                              │ dry-run: STOP HERE
                              │ execute: shutil.move()
                              ▼
               ┌──────────────┴──────────────┐
               │ success?                    │ error
               ▼                             ▼
     ┌──────────────────┐          ┌──────────────────┐
     │     MOVED        │          │     FAILED       │
     │ (file at new     │          │ (OSError caught, │
     │  destination)    │          │  reported)       │
     └──────────────────┘          └──────────────────┘
```
