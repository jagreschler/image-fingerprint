import sys
from pathlib import Path

from image_fingerprint.commands.read_csv_folder import ReadCsvFolder
from image_fingerprint.commands.read_file_renames import ReadFileRenames
from image_fingerprint.commands.undo_renames import UndoRenames
from image_fingerprint.errors.rename_failed import RenameFailed


def undo_renames_subcommand(
    *,
    undo_path: str,
    folder: str | None = None,
) -> None:
    renames = _read_undo(undo_path)
    folder = _chosen_folder(given=folder, csv_path=undo_path)
    if not Path(folder).is_dir():
        print(f"No such folder: {folder}", file=sys.stderr)
        raise SystemExit(1) from None
    command = UndoRenames()
    try:
        result = command.call(folder=folder, renames=renames)
    except RenameFailed as error:
        print(
            f"Restore failed: {error.old_path} -> {error.new_path} ({error.reason})",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    if result.problems:
        for line in result.problems:
            print(line, file=sys.stderr)
        raise SystemExit(1) from None
    word = "file" if result.renamed == 1 else "files"
    print(f"Restored {result.renamed} {word}")


def _read_undo(undo_path: str):
    reader = ReadFileRenames()
    try:
        return reader.call(path=undo_path)
    except FileNotFoundError:
        print(f"No such file: {undo_path}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a rename CSV: {undo_path}", file=sys.stderr)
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
