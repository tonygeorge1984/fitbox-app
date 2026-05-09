import shutil
from dataclasses import dataclass
from pathlib import Path

from folderizer.categorizer import categorize


@dataclass
class PlanEntry:
    source: Path
    destination: Path
    has_conflict: bool = False
    original_destination: Path | None = None


def resolve_conflict(destination: Path) -> Path:
    stem = destination.stem
    suffix = destination.suffix
    parent = destination.parent
    counter = 1
    candidate = destination
    while candidate.exists():
        candidate = parent / f"{stem} ({counter}){suffix}"
        counter += 1
    return candidate


def build_plan(folder: Path) -> list[PlanEntry]:
    entries = []
    for item in sorted(folder.iterdir(), key=lambda p: p.name.lower()):
        if not item.is_file() or item.is_symlink():
            continue
        category = categorize(item)
        destination = folder / category / item.name
        original = destination
        has_conflict = destination.exists()
        if has_conflict:
            destination = resolve_conflict(destination)
        entries.append(PlanEntry(
            source=item,
            destination=destination,
            has_conflict=has_conflict,
            original_destination=original if has_conflict else None,
        ))
    return entries


def execute_plan(
    plan: list[PlanEntry],
) -> tuple[int, int, list[tuple[Path, str]]]:
    moved = 0
    failed = 0
    failures: list[tuple[Path, str]] = []
    for entry in plan:
        entry.destination.parent.mkdir(exist_ok=True)
        try:
            shutil.move(str(entry.source), str(entry.destination))
            moved += 1
        except OSError as exc:
            failed += 1
            failures.append((entry.source, str(exc)))
    return moved, failed, failures
