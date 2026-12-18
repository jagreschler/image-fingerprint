from pathlib import Path

from image_fingerprint.value_objects.empty_files import EmptyFiles


class FindEmptyFiles:
    def call(self, *, root: str) -> EmptyFiles:
        folder = Path(root)
        if not folder.is_dir():
            raise FileNotFoundError(root)
        paths: list[str] = []
        for path in folder.rglob("*"):
            if not path.is_file():
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size != 0:
                continue
            paths.append(path.relative_to(folder).as_posix())
        paths.sort()
        return EmptyFiles(root=root, paths=tuple(paths))
