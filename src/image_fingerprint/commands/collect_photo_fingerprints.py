import sys
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

from image_fingerprint.commands.compute_phash import ComputePhash
from image_fingerprint.commands.remember_phash import RememberPhash
from image_fingerprint.commands.show_fingerprint_progress import ShowFingerprintProgress
from image_fingerprint.value_objects.photo_fingerprint import PhotoFingerprint
from image_fingerprint.value_objects.remembered_phash import RememberedPhash


class CollectPhotoFingerprints:
    def call(
        self,
        *,
        folder: str,
        paths: tuple[str, ...],
        stream: TextIO | None = None,
        clock: Callable[[], float] | None = None,
    ) -> tuple[PhotoFingerprint, ...]:
        output = sys.stderr if stream is None else stream
        progress = ShowFingerprintProgress(stream=output, clock=clock)
        hasher = ComputePhash()
        root = Path(folder)
        photos = []
        cached = 0
        total = len(paths)
        for index, relative in enumerate(paths, start=1):
            remembered = self._one(
                path=str(root / relative),
                compute=hasher.call,
                progress=progress,
                index=index,
                total=total,
                cached=cached,
                relative=relative,
                output=output,
            )
            if remembered is None:
                continue
            if remembered.from_cache:
                cached += 1
            progress.call(done=index, total=total, cached=cached)
            photo = PhotoFingerprint(path=relative, fingerprint=remembered.fingerprint)
            photos.append(photo)
        progress.call(done=total, total=total, cached=cached, finished=True)
        return tuple(photos)

    def _one(
        self,
        *,
        path: str,
        compute: Callable[..., str],
        progress: ShowFingerprintProgress,
        index: int,
        total: int,
        cached: int,
        relative: str,
        output: TextIO,
    ) -> RememberedPhash | None:
        try:
            return RememberPhash().call(path=path, compute=compute)
        except (ValueError, FileNotFoundError):
            progress.call(done=index, total=total, cached=cached, clear=True)
            print(f"Skipping, not an image: {relative}", file=output)
            progress.call(done=index, total=total, cached=cached, force=True)
            return None
