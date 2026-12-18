from pathlib import Path

JPEG_SUFFIXES = {".jpg", ".jpeg"}


class ListJpegFiles:
    def call(self, *, folder: str) -> tuple[str, ...]:
        root = Path(folder)
        if not root.is_dir():
            raise FileNotFoundError(folder)
        paths = []
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() not in JPEG_SUFFIXES:
                continue
            if _empty(path):
                continue
            relative = path.relative_to(root).as_posix()
            paths.append(relative)
        paths.sort()
        return tuple(paths)


def _empty(path: Path) -> bool:
    try:
        return path.stat().st_size == 0
    except OSError:
        return False
