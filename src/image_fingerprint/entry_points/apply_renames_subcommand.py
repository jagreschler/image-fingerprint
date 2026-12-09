import sys
from pathlib import Path

from image_fingerprint.commands.apply_renames import ApplyRenames
from image_fingerprint.commands.read_csv_folder import ReadCsvFolder
from image_fingerprint.commands.read_file_renames import ReadFileRenames
from image_fingerprint.errors.rename_failed import RenameFailed


def apply_renames_subcommand(
    *,
    plan_path: str,
    undo_path: str,
    folder: str | None = None,
) -> None:
    renames = _read_plan(plan_path)
    folder = _chosen_folder(given=folder, csv_path=plan_path)
    if not Path(folder).is_dir():
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    command = ApplyRenames()
    try:
        result = command.call(folder=folder, renames=renames, undo_path=undo_path)
    except RenameFailed as error:
        print(
            f"Rename failed: {error.old_path} -> {error.new_path} ({error.reason}). "
            f"Undo file lists what was done: {undo_path}",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    except OSError:
        print(f"Can't write: {undo_path}", file=sys.stderr)
        raise SystemExit(1) from None
    if result.problems:
        for line in result.problems:
            print(line, file=sys.stderr)
        raise SystemExit(1) from None
    word = "file" if result.renamed == 1 else "files"
    print(f"Renamed {result.renamed} {word} -> undo: {undo_path}")


def _read_plan(plan_path: str):
    reader = ReadFileRenames()
    try:
        return reader.call(path=plan_path)
    except FileNotFoundError:
        print(f"No such file: {plan_path}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a rename CSV: {plan_path}", file=sys.stderr)
        raise SystemExit(1) from None


def _chosen_folder(*, given: str | None, csv_path: str) -> str:
    if given:
        return given
    reader = ReadCsvFolder()
    stored = reader.call(path=csv_path)
    if not stored:
        print(f"No folder in {csv_path}. Pass --folder.", file=sys.stderr)
        raise SystemExit(1) from None
    return stored
