import sqlite3
import sys
from pathlib import Path

from image_fingerprint.commands.forget_folder import ForgetFolder


def forget_subcommand(*, path: str) -> None:
    expanded = Path(path).expanduser()
    resolved = str(expanded.resolve())
    try:
        count = ForgetFolder().call(path=resolved)
    except sqlite3.Error:
        print("Can't update the fingerprint cache.", file=sys.stderr)
        raise SystemExit(1) from None
    if count == 0:
        print(f"Nothing cached under {resolved}.")
        return
    if count == 1:
        label = "photo"
    else:
        label = "photos"
    print(f"Forgot {count} {label} under {resolved}.")
