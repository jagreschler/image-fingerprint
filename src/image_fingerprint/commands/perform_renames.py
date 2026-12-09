import csv
import os
from pathlib import Path

from image_fingerprint.errors.rename_failed import RenameFailed
from image_fingerprint.value_objects.file_rename import FileRename


class PerformRenames:
    def call(
        self,
        *,
        folder: str,
        renames: tuple[FileRename, ...],
        undo_path: str | None,
    ) -> int:
        pending = [
            (row.old_path, row.old_path, row.new_path)
            for row in renames
            if row.old_path != row.new_path
        ]
        stored_folder = str(Path(folder).resolve())
        if undo_path is None:
            return self._finish(
                folder=folder,
                pending=pending,
                writer=None,
                handle=None,
                stored_folder=stored_folder,
            )
        handle = Path(undo_path).open("x", encoding="utf-8", newline="")
        try:
            writer = csv.writer(handle)
            writer.writerow(["old_path", "new_path", "folder"])
            self._flush(handle)
            count = self._finish(
                folder=folder,
                pending=pending,
                writer=writer,
                handle=handle,
                stored_folder=stored_folder,
            )
        finally:
            handle.close()
        return count

    def _finish(self, *, folder, pending, writer, handle, stored_folder) -> int:
        remaining = list(pending)
        finished = 0
        parks = 0
        while remaining:
            currents = {current for _, current, _ in remaining}
            ready = [item for item in remaining if item[2] not in currents]
            if len(ready) == 0:
                if parks >= len(remaining):
                    raise RuntimeError("rename plan is blocked")
                self._park_one(folder=folder, remaining=remaining, currents=currents)
                parks += 1
                continue
            parks = 0
            for item in ready:
                finished = self._complete(
                    folder=folder,
                    item=item,
                    remaining=remaining,
                    writer=writer,
                    handle=handle,
                    finished=finished,
                    stored_folder=stored_folder,
                )
        return finished

    def _complete(
        self,
        *,
        folder,
        item,
        remaining,
        writer,
        handle,
        finished,
        stored_folder,
    ) -> int:
        original, current, final = item
        self._move(folder=folder, source=current, destination=final)
        if writer is not None:
            writer.writerow([final, original, stored_folder])
            self._flush(handle)
        remaining.remove(item)
        return finished + 1

    def _park_one(self, *, folder, remaining, currents) -> None:
        original, current, final = remaining[0]
        taken = set(currents)
        for item in remaining:
            taken.add(item[0])
            taken.add(item[2])
        temp = self._temp_name(folder=folder, current=current, taken=taken)
        self._move(folder=folder, source=current, destination=temp)
        remaining[0] = (original, temp, final)

    def _temp_name(self, *, folder: str, current: str, taken: set[str]) -> str:
        parent = Path(current).parent
        number = 1
        while True:
            relative = parent / f".apply-renames-{number}"
            text = relative.as_posix()
            full = Path(folder) / relative
            if text not in taken and not full.exists():
                return text
            number += 1

    def _move(self, *, folder: str, source: str, destination: str) -> None:
        source_path = Path(folder) / source
        destination_path = Path(folder) / destination
        if destination_path.exists():
            self._failed(source=source, destination=destination, reason="File exists")
        try:
            source_path.rename(destination_path)
        except OSError as error:
            reason = str(error).strip() or error.__class__.__name__
            self._failed(source=source, destination=destination, reason=reason)

    def _failed(self, *, source: str, destination: str, reason: str) -> None:
        raise RenameFailed(old_path=source, new_path=destination, reason=reason)

    def _flush(self, handle) -> None:
        handle.flush()
        os.fsync(handle.fileno())
