import sqlite3
import sys

from image_fingerprint.commands.prune_folder import PruneFolder
from image_fingerprint.errors.folder_not_found import FolderNotFound


def prune_subcommand(*, path: str) -> None:
    try:
        pruned = PruneFolder().call(path=path)
    except FolderNotFound as error:
        print(f"Folder not found: {error.path}. Nothing pruned.", file=sys.stderr)
        raise SystemExit(1) from None
    except sqlite3.Error:
        print("Can't update the fingerprint cache.", file=sys.stderr)
        raise SystemExit(1) from None
    if pruned.count == 0:
        print(f"Nothing to prune under {pruned.folder}.")
        return
    if pruned.count == 1:
        label = "photo"
    else:
        label = "photos"
    print(f"Pruned {pruned.count} missing {label} under {pruned.folder}.")
