from pathlib import Path

from image_fingerprint.repositories.fingerprint_cache import FingerprintCache

SAME = "0000000000000000"
DISTANT = "ffffffffffffffff"
SIX = "000000000000003f"
EIGHT = "ff00000000000000"
NINE = "01ff000000000000"


def store(
    path: Path,
    *,
    phash: str,
    dhash: str | None = None,
    ahash: str | None = None,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.is_file():
        path.write_bytes(b"photo")
    recorded = path.stat()
    FingerprintCache.current().store(
        path=str(path.resolve()),
        size=recorded.st_size,
        mtime_ns=recorded.st_mtime_ns,
        phash=phash,
        dhash=dhash,
        ahash=ahash,
    )


def folder(root: Path, name: str) -> str:
    return str((root / name).resolve())
