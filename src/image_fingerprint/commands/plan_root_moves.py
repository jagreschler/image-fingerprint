import os
import sys
from pathlib import Path

from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath
from image_fingerprint.queries.guid_jpegs_under import GuidJpegsUnder
from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow


class PlanRootMoves:
    def call(
        self,
        *,
        folder: str,
        root: str,
        depth: int,
        planned: tuple[RenamePlanRow, ...],
    ) -> tuple[RenamePlanRow, ...]:
        listed = GuidJpegsUnder()
        photos = listed.call(root=root)
        sources = self._sources(folder=folder, planned=planned)
        claimed = self._claimed(root=root, depth=depth, planned=planned)
        group = self._group(planned)
        rows: list[RenamePlanRow] = []
        for photo in photos:
            current = Path(photo)
            if current in sources:
                continue
            destination = self._destination(root=root, filename=current.name, depth=depth)
            if destination is None or current == destination:
                continue
            if destination in claimed or destination.exists():
                print(f"Skipping {current}: destination already used", file=sys.stderr)
                continue
            relative = Path(os.path.relpath(current, start=folder)).as_posix()
            rows.append(RenamePlanRow(old_path=relative, new_path=relative, group=group))
            claimed.add(destination)
        rows.sort(key=lambda row: row.old_path)
        return tuple(rows)

    def _sources(self, *, folder: str, planned: tuple[RenamePlanRow, ...]) -> set[Path]:
        base = Path(folder)
        return {(base / row.old_path).resolve() for row in planned}

    def _claimed(
        self,
        *,
        root: str,
        depth: int,
        planned: tuple[RenamePlanRow, ...],
    ) -> set[Path]:
        claimed: set[Path] = set()
        for row in planned:
            destination = self._destination(root=root, filename=row.new_path, depth=depth)
            if destination is not None:
                claimed.add(destination)
        return claimed

    def _destination(self, *, root: str, filename: str, depth: int) -> Path | None:
        builder = BuildGuidFolderPath()
        try:
            text = builder.call(root=root, filename=filename, depth=depth)
        except ValueError:
            return None
        return Path(text)

    def _group(self, planned: tuple[RenamePlanRow, ...]) -> int:
        if len(planned) == 0:
            return 0
        highest = planned[0].group
        for row in planned:
            if row.group > highest:
                highest = row.group
        return highest + 1
