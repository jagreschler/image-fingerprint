from pathlib import Path


class FindNameCollision:
    def call(
        self,
        *,
        folder: str,
        new_paths: tuple[str, ...],
        reserved: set[str],
        moving_away: set[str] | None = None,
    ) -> bool:
        if len(new_paths) != len(set(new_paths)):
            return True
        leaving = moving_away or set()
        root = Path(folder)
        for new_path in new_paths:
            if new_path in reserved:
                return True
            if new_path in leaving:
                continue
            if (root / new_path).exists():
                return True
        return False
