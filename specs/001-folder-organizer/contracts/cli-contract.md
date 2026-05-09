# CLI Contract: folderizer

**Feature**: 001-folder-organizer  
**Phase**: 1 – Design  
**Date**: 2026-05-08

This document defines the stable public interface for the `folderizer` CLI tool. Any change to invocation syntax, output format, or exit codes is a breaking change requiring a version bump.

---

## Invocation

```
folderizer <path> [OPTIONS]
python -m folderizer <path> [OPTIONS]
```

### Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `path` | Yes | Absolute or relative path to the folder to organize |

### Options

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--dry-run` | | false | Show the organize plan without moving any files |
| `--yes` | `-y` | false | Skip the interactive confirmation prompt |
| `--help` | `-h` | | Show help message and exit |
| `--version` | | | Show version and exit |

---

## Interaction Flow

### Normal Mode (no flags)

```
$ folderizer ~/Downloads

Scanning: /Users/alice/Downloads
Found 12 files to organize:

  report.pdf          → Documents/report.pdf
  photo.jpg           → Images/photo.jpg
  video.mp4           → Videos/video.mp4
  archive.zip         → Archives/archive.zip
  script.py           → Code/script.py
  unknown.xyz         → Others/unknown.xyz
  ...

Organize these 12 files? [y/N]: y

Organizing...
  ✓ report.pdf → Documents/
  ✓ photo.jpg → Images/
  ✗ locked.docx → FAILED (PermissionError: file is locked)
  ...

Done. 11 moved, 1 failed.

Failed files:
  - locked.docx: PermissionError: file is locked
```

### Dry-Run Mode (`--dry-run`)

```
$ folderizer ~/Downloads --dry-run

Scanning: /Users/alice/Downloads
Found 12 files to organize:

  report.pdf          → Documents/report.pdf
  photo.jpg           → Images/photo.jpg
  ...

Dry run complete. No files were moved.
```

### Non-Interactive Mode (`--yes`)

```
$ folderizer ~/Downloads --yes

Scanning: /Users/alice/Downloads
Found 12 files to organize.
Organizing...
  ✓ report.pdf → Documents/
  ...
Done. 12 moved, 0 failed.
```

### Conflict Notification

When a conflict is resolved, it is shown in both the plan preview and the summary:

```
  report.pdf          → Documents/report (1).pdf  [renamed: conflict]
```

### Empty Folder

```
$ folderizer ~/EmptyFolder

Scanning: /Users/alice/EmptyFolder
No files found to organize.
```

---

## Exit Codes

| Code | Meaning | When |
|------|---------|------|
| `0` | Success | All files moved successfully, or dry-run completed, or folder was empty |
| `1` | User input error | Invalid path, path does not exist, path is not a directory |
| `2` | Permission error | Folder is not readable or not writable |
| `3` | Partial failure | At least one file failed to move (other files were still processed) |

---

## Output Streams

| Content | Stream |
|---------|--------|
| Scan results, plan preview, progress, summary | `stdout` |
| Error messages (bad path, permission denied) | `stderr` |

---

## Output Format Specification

### Scan/Plan Line Format

Each file in the preview follows this format (tab-aligned columns):

```
  {original_filename:<30}  →  {destination_relative_path}  [{annotation}]
```

`{annotation}` is present only when relevant:
- `[renamed: conflict]` — file was renamed due to destination conflict

### Summary Line Format

```
Done. {N} moved, {M} failed.
```

Or on dry-run:

```
Dry run complete. No files were moved.
```

### Failed File Report Format

```
Failed files:
  - {filename}: {error_message}
```

---

## Invariants (must hold on every run)

1. If exit code is `0`, no files were lost, deleted, or overwritten.
2. A file appearing in the plan preview will be handled identically in the actual run (SC-005).
3. Subfolders are only created for categories that have at least one file (no empty subfolders from unused categories).
4. Files already inside subfolders of the target folder are never touched.
5. Symbolic links are never moved.
6. Conflict renaming produces a unique name: the destination does not exist after resolution.
