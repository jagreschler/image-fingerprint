import sys
from pathlib import Path

from image_fingerprint.commands.read_repair_paths import ReadRepairPaths
from image_fingerprint.commands.repair_end_marker import RepairEndMarker
from image_fingerprint.entry_points.chosen_folder import chosen_folder


def repair_subcommand(*, repair_csv: str, folder: str | None = None) -> None:
    reader = ReadRepairPaths()
    try:
        paths = reader.call(path=repair_csv)
    except FileNotFoundError:
        print(f"No such file: {repair_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    except ValueError:
        print(f"Not a repair CSV: {repair_csv}", file=sys.stderr)
        raise SystemExit(1) from None
    stored = chosen_folder(given=folder, csv_path=repair_csv)
    if not Path(stored).is_dir():
        print(f"No such folder: {stored}", file=sys.stderr)
        raise SystemExit(1) from None
    command = RepairEndMarker()
    repaired, already_fine, missing = command.call(folder=stored, paths=paths)
    for relative in missing:
        print(f"Missing file: {relative}", file=sys.stderr)
    repaired_word = "file" if repaired == 1 else "files"
    print(f"Repaired {repaired} {repaired_word}, {already_fine} already fine")
