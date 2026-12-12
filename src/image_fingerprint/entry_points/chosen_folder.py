import sys

from image_fingerprint.commands.read_csv_folder import ReadCsvFolder


def chosen_folder(*, given: str | None, csv_path: str) -> str:
    if given:
        return given
    reader = ReadCsvFolder()
    stored = reader.call(path=csv_path)
    if not stored:
        print(f"No folder in {csv_path}. Pass --folder.", file=sys.stderr)
        raise SystemExit(1) from None
    return stored
