from pathlib import Path

from image_fingerprint.commands.check_rename_plan import CheckRenamePlan
from image_fingerprint.commands.perform_renames import PerformRenames
from image_fingerprint.value_objects.file_rename import FileRename
from image_fingerprint.value_objects.rename_result import RenameResult


class ApplyRenames:
    def call(
        self,
        *,
        folder: str,
        renames: tuple[FileRename, ...],
        undo_path: str,
    ) -> RenameResult:
        if Path(undo_path).exists():
            problem = f"Undo file already exists: {undo_path}"
            return RenameResult(renamed=0, problems=(problem,))
        checker = CheckRenamePlan()
        problems = checker.call(folder=folder, renames=renames)
        if problems:
            return RenameResult(renamed=0, problems=problems)
        performer = PerformRenames()
        renamed = performer.call(folder=folder, renames=renames, undo_path=undo_path)
        return RenameResult(renamed=renamed, problems=())
