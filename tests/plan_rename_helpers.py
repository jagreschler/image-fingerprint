from datetime import datetime
from pathlib import Path

from image_fingerprint.commands.plan_renames import PlanRenames
from image_fingerprint.value_objects.grouped_file import GroupedFile
from tests.rename_plan_doubles import GuidList, ModifiedTimes

GUID = "6a3c314e-2ce5-425d-8899-aa5b01072e4a"
OTHER = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee"
OLDER = datetime(2020, 1, 2, 3, 4, 5)
NEWER = datetime(2021, 6, 7, 8, 9, 10)
SAME = datetime(2020, 1, 2, 3, 4, 5)


def place(folder: Path, *relative_paths: str) -> None:
    for relative in relative_paths:
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(relative.encode("utf-8"))


def plan(
    folder: Path,
    files: tuple[GroupedFile, ...],
    guids: tuple[str, ...] = (),
    times: dict[str, datetime] | None = None,
) -> tuple:
    clock = times or {}
    full_times = {str(folder / relative): when for relative, when in clock.items()}
    guids_source = GuidList(guids)
    command = PlanRenames()
    rows = command.call(
        folder=str(folder),
        files=files,
        new_guid=guids_source,
        modified_time=ModifiedTimes(full_times),
        depth=None,
    )
    return rows, guids_source
