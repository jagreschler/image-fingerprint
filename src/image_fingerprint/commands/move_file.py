import errno
import shutil
from pathlib import Path

from image_fingerprint.commands.move_cached_fingerprint import MoveCachedFingerprint


class MoveFile:
    def call(self, *, source: Path, destination: Path) -> None:
        source_key = str(source.resolve())
        destination_key = str(destination.resolve())
        if destination.exists():
            raise FileExistsError("File exists")
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            source.rename(destination)
        except OSError as error:
            if error.errno != errno.EXDEV:
                raise
            self._copy(source=source, destination=destination)
        MoveCachedFingerprint().call(source=source_key, destination=destination_key)

    def _copy(self, *, source: Path, destination: Path) -> None:
        temporary = self._temporary(destination)
        try:
            shutil.copy2(source, temporary)
            if destination.exists():
                raise FileExistsError("File exists")
            temporary.rename(destination)
        except BaseException:
            if temporary.exists():
                temporary.unlink()
            raise
        try:
            source.unlink()
        except BaseException:
            destination.unlink()
            raise

    def _temporary(self, destination: Path) -> Path:
        number = 1
        while True:
            candidate = destination.parent / f".move-file-{number}"
            if not candidate.exists():
                return candidate
            number += 1
