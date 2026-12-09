from pathlib import Path

JPEG_SUFFIXES = {".jpg", ".jpeg"}


class ListJpegFiles:
    def call(self, *, folder: str) -> tuple[str, ...]:
        root = Path(folder)
        if not root.is_dir():
            raise FileNotFoundError(folder)
        paths = []
        for path in root.rglob("*"):
            if path.is_file() and path.suffix.lower() in JPEG_SUFFIXES:
                relative = path.relative_to(root).as_posix()
                paths.append(relative)
        paths.sort()
        return tuple(paths)
