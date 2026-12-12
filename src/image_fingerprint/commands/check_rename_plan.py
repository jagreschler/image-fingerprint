from pathlib import Path

from image_fingerprint.value_objects.file_rename import FileRename


class CheckRenamePlan:
    def call(self, *, folder: str, renames: tuple[FileRename, ...]) -> tuple[str, ...]:
        moves = [row for row in renames if row.old_path != row.new_path]
        moving_away = {row.old_path for row in moves}
        problems: list[str] = []
        seen_old: set[str] = set()
        seen_new: set[str] = set()
        root = Path(folder)
        for row in moves:
            self._check_source(
                root=root,
                row=row,
                seen_old=seen_old,
                problems=problems,
            )
            self._check_destination(
                root=root,
                row=row,
                moving_away=moving_away,
                seen_new=seen_new,
                problems=problems,
            )
        return tuple(problems)

    def _check_source(self, *, root, row, seen_old, problems) -> None:
        if row.old_path in seen_old:
            problems.append(f"Name already used: {row.old_path}")
        seen_old.add(row.old_path)
        source = root / row.old_path
        if not source.is_file():
            problems.append(f"Missing file: {row.old_path}")

    def _check_destination(self, *, root, row, moving_away, seen_new, problems) -> None:
        if row.new_path in seen_new:
            problems.append(f"Name already used: {row.new_path}")
            seen_new.add(row.new_path)
            return
        seen_new.add(row.new_path)
        named = Path(row.new_path)
        if not named.is_absolute():
            parent = named.parent
            parent_path = root / parent
            if parent.as_posix() != "." and not parent_path.is_dir():
                problems.append(f"Missing folder: {parent.as_posix()}")
        destination = root / row.new_path
        blocked = destination.exists() and row.new_path not in moving_away
        if blocked:
            problems.append(f"Name already used: {row.new_path}")
