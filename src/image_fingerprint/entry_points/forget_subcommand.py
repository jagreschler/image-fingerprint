import sqlite3
import sys

from image_fingerprint.commands.forget_folder import ForgetFolder


def forget_subcommand(*, path: str) -> None:
    try:
        forgotten = ForgetFolder().call(path=path)
    except sqlite3.Error:
        print("Can't update the fingerprint cache.", file=sys.stderr)
        raise SystemExit(1) from None
    if forgotten.count == 0:
        print(f"Nothing cached under {forgotten.folder}.")
        return
    if forgotten.count == 1:
        label = "photo"
    else:
        label = "photos"
    print(f"Forgot {forgotten.count} {label} under {forgotten.folder}.")
