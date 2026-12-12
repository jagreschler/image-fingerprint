from pathlib import Path

from image_fingerprint.commands.list_jpeg_files import ListJpegFiles


class CollectJpegPaths:
    def call(self, *, folders: tuple[str, ...], base: str) -> tuple[str, ...]:
        lister = ListJpegFiles()
        base_path = Path(base)
        found: list[str] = []
        seen: set[str] = set()
        for folder in folders:
            relatives = lister.call(folder=folder)
            for relative in relatives:
                full = (Path(folder) / relative).resolve()
                stored = full.relative_to(base_path).as_posix()
                if stored in seen:
                    continue
                seen.add(stored)
                found.append(stored)
        found.sort()
        return tuple(found)
