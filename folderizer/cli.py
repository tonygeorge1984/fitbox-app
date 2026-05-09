import sys
import argparse
from collections import Counter
from pathlib import Path

from folderizer import __version__
from folderizer.validator import validate_folder
from folderizer.organizer import build_plan, execute_plan, PlanEntry


def _print_plan(folder: Path, plan: list[PlanEntry]) -> None:
    for entry in plan:
        dest_rel = entry.destination.relative_to(folder)
        annotation = "  [renamed: conflict]" if entry.has_conflict else ""
        print(f"  {entry.source.name:<35}→  {dest_rel}{annotation}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="folderizer",
        description="Organize folder contents into category-named subfolders.",
    )
    parser.add_argument("path", help="Target folder to organize")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would happen without moving any files",
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Skip confirmation prompt",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"folderizer {__version__}",
    )
    args = parser.parse_args()

    folder = validate_folder(args.path)

    print(f"\nScanning: {folder}")
    plan = build_plan(folder)

    if not plan:
        print("No files found to organize.")
        sys.exit(0)

    print(f"Found {len(plan)} file{'s' if len(plan) != 1 else ''} to organize:\n")
    _print_plan(folder, plan)
    print()

    if args.dry_run:
        print("Dry run complete. No files were moved.")
        sys.exit(0)

    if not args.yes:
        try:
            answer = input(f"Organize these {len(plan)} files? [y/N]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nCancelled. No files were moved.")
            sys.exit(0)
        if answer.lower() != "y":
            print("Cancelled. No files were moved.")
            sys.exit(0)

    print("Organizing...")
    moved, failed, failures = execute_plan(plan)

    failed_sources = {src for src, _ in failures}
    category_counts: Counter[str] = Counter()
    for entry in plan:
        if entry.source not in failed_sources:
            category_counts[entry.destination.parent.name] += 1

    print(f"\nDone. {moved} moved, {failed} failed.")
    if category_counts:
        print("\nFiles by category:")
        for cat, count in sorted(category_counts.items()):
            print(f"  {cat}: {count}")

    if failures:
        print("\nFailed files:")
        for src, err in failures:
            print(f"  - {src.name}: {err}")
        sys.exit(3)

    sys.exit(0)
