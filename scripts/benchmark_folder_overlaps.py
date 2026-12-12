import os
import random
import sqlite3
import tempfile
import time
from pathlib import Path

from image_fingerprint.queries.find_folder_overlaps import FindFolderOverlaps
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache

PHOTO_COUNT = 50_000
NEAR_PAIRS = 100
THRESHOLD = 8


def main() -> None:
    rng = random.Random(24)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        cache_path = root / "fingerprints.sqlite"
        os.environ["IMAGE_FINGERPRINT_CACHE"] = str(cache_path)
        started = time.perf_counter()
        _fill(root=root, cache_path=cache_path, rng=rng)
        filled = time.perf_counter()
        FingerprintCache.close_current()
        overlaps = FindFolderOverlaps().call(threshold=THRESHOLD)
        finished = time.perf_counter()
        FingerprintCache.close_current()
    counted = 0
    for overlap in overlaps:
        if overlap.left.endswith("near-left") or overlap.right.endswith("near-left"):
            counted += overlap.count
    print(f"fill {filled - started:.2f}s")
    print(f"overlaps {finished - filled:.2f}s")
    print(f"folder pairs {len(overlaps)}")
    print(f"near-left pairs {counted}")
    if counted < NEAR_PAIRS:
        raise SystemExit(1)


def _fill(*, root: Path, cache_path: Path, rng: random.Random) -> None:
    left = root / "near-left"
    right = root / "near-right"
    left.mkdir()
    right.mkdir()
    rows: list[tuple[str, int, int, str, None, None]] = []
    for number in range(PHOTO_COUNT):
        folder = root / f"folder-{number % 20}"
        folder.mkdir(exist_ok=True)
        path = folder / f"{number}.jpg"
        path.touch()
        bits = rng.getrandbits(64)
        rows.append((str(path), 1, 1, f"{bits:016x}", None, None))
    for number in range(NEAR_PAIRS):
        bits = rng.getrandbits(64)
        flipped = bits ^ 0xF
        source = left / f"{number}.jpg"
        other = right / f"{number}.jpg"
        source.touch()
        other.touch()
        rows.append((str(source), 1, 1, f"{bits:016x}", None, None))
        rows.append((str(other), 1, 1, f"{flipped:016x}", None, None))
    connection = sqlite3.connect(cache_path)
    connection.execute(
        """
        CREATE TABLE fingerprints (
            path TEXT PRIMARY KEY,
            size INTEGER NOT NULL,
            mtime_ns INTEGER NOT NULL,
            phash TEXT,
            dhash TEXT,
            ahash TEXT
        )
        """
    )
    connection.executemany(
        "INSERT INTO fingerprints (path, size, mtime_ns, phash, dhash, ahash) VALUES (?, ?, ?, ?, ?, ?)",
        rows,
    )
    connection.commit()
    connection.close()


if __name__ == "__main__":
    main()
