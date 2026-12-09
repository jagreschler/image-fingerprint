import re
from datetime import datetime, timedelta
from pathlib import Path

from image_fingerprint.commands.build_guid_folder_path import BuildGuidFolderPath
from image_fingerprint.value_objects.grouped_file import GroupedFile

_EDITED_STAMP = re.compile(
    r"^(?P<prefix>.+-edited-)"
    r"(?P<stamp>\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})"
    r"(?P<suffix>-\d+)?"
    r"(?P<ext>\.[^.]+)$"
)


class ShiftTakenEditedNames:
    def call(
        self,
        *,
        root: str,
        named: tuple[tuple[GroupedFile, str], ...],
        taken: set[str],
    ) -> tuple[tuple[tuple[GroupedFile, str], ...], set[str]]:
        builder = BuildGuidFolderPath()
        claimed = set(taken)
        shifted: list[tuple[GroupedFile, str]] = []
        for member, relative_path in named:
            if relative_path == member.path:
                shifted.append((member, relative_path))
                continue
            filename = Path(relative_path).name
            if _EDITED_STAMP.match(filename) is None:
                destination = builder.call(root=root, filename=filename)
                claimed.add(destination)
                shifted.append((member, relative_path))
                continue
            free_name, destination = self._free_name(
                root=root,
                filename=filename,
                claimed=claimed,
                builder=builder,
            )
            claimed.add(destination)
            shifted.append((member, self._replace_name(relative_path, free_name)))
        return tuple(shifted), claimed

    def _free_name(
        self,
        *,
        root: str,
        filename: str,
        claimed: set[str],
        builder: BuildGuidFolderPath,
    ) -> tuple[str, str]:
        candidate = filename
        destination = builder.call(root=root, filename=candidate)
        while destination in claimed or Path(destination).exists():
            candidate = self._one_second_later(candidate)
            destination = builder.call(root=root, filename=candidate)
        return candidate, destination

    def _one_second_later(self, filename: str) -> str:
        matched = _EDITED_STAMP.match(filename)
        if matched is None:
            raise ValueError(filename)
        when = datetime.strptime(matched.group("stamp"), "%Y-%m-%d-%H-%M-%S")
        later = when + timedelta(seconds=1)
        stamp = later.strftime("%Y-%m-%d-%H-%M-%S")
        suffix = matched.group("suffix") or ""
        return f"{matched.group('prefix')}{stamp}{suffix}{matched.group('ext')}"

    def _replace_name(self, relative_path: str, filename: str) -> str:
        parent = Path(relative_path).parent.as_posix()
        if parent == ".":
            return filename
        return f"{parent}/{filename}"
