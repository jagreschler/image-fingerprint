from pathlib import Path


class DeleteEmptyFiles:
    def call(self, *, root: str, paths: tuple[str, ...]) -> int:
        folder = Path(root)
        deleted = 0
        for relative in paths:
            full = folder / relative
            try:
                if not full.is_file():
                    continue
                if full.stat().st_size != 0:
                    continue
                full.unlink()
            except OSError:
                continue
            deleted += 1
        return deleted
