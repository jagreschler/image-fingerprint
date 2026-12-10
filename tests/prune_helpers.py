import sqlite3
from pathlib import Path

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache

PHASH = "0000000000000000"


def store(path: Path) -> None:
    FingerprintCache.current().store(
        path=str(path.resolve()),
        size=1,
        mtime_ns=1,
        phash=PHASH,
    )


def saved_paths(database: Path) -> set[str]:
    other = sqlite3.connect(str(database))
    cursor = other.execute("SELECT path FROM fingerprints")
    rows = cursor.fetchall()
    other.close()
    found = set()
    for row in rows:
        found.add(row[0])
    return found
