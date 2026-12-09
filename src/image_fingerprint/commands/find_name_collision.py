from pathlib import Path


class FindNameCollision:
    def call(
        self,
        *,
        folder: str,
        new_paths: tuple[str, ...],
        reserved: set[str],
    ) -> bool:
        if len(new_paths) != len(set(new_paths)):
            return True
        root = Path(folder)
        for new_path in new_paths:
            if new_path in reserved or (root / new_path).exists():
                return True
        return False
