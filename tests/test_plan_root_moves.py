from pathlib import Path

import pytest

from image_fingerprint.commands.plan_root_moves import PlanRootMoves
from image_fingerprint.value_objects.rename_plan_row import RenamePlanRow

GUID = "f1bd5a37-5273-4678-8829-1f6be7905a78"
OTHER = "a1bd5a37-5273-4678-8829-1f6be7905a78"
NAME = f"{GUID}-original.jpg"
OTHER_NAME = f"{OTHER}-original.jpg"


def test_a_library_beside_the_folder_steps_up(tmp_path: Path) -> None:
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    root = tmp_path / "library"
    _place(root / "f" / NAME)
    rows = _moves(inbox, root, ())
    assert len(rows) == 1
    assert rows[0].old_path == f"../library/f/{NAME}"
    assert rows[0].new_path == rows[0].old_path


def test_a_shallow_file_keeps_its_name(tmp_path: Path) -> None:
    root = tmp_path / "root"
    _place(root / "f" / NAME)
    rows = _moves(tmp_path, root, ())
    assert len(rows) == 1
    assert rows[0].old_path == f"root/f/{NAME}"
    assert rows[0].new_path == rows[0].old_path
    assert Path(rows[0].new_path).name == NAME


def test_a_file_at_the_depth_adds_no_row(tmp_path: Path) -> None:
    root = tmp_path / "root"
    _place(root / "f" / "f1" / NAME)
    assert _moves(tmp_path, root, ()) == ()


def test_a_file_already_planned_is_not_repeated(tmp_path: Path) -> None:
    root = tmp_path / "root"
    _place(root / "f" / NAME)
    planned = (RenamePlanRow(old_path=f"root/f/{NAME}", new_path=NAME, group=3),)
    assert _moves(tmp_path, root, planned) == ()


def test_a_destination_claimed_by_the_plan_is_skipped(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "root"
    _place(root / "f" / NAME)
    planned = (RenamePlanRow(old_path="inbox/shot.jpg", new_path=NAME, group=1),)
    assert _moves(tmp_path, root, planned) == ()
    assert "destination already used" in capsys.readouterr().err


def test_a_taken_destination_is_skipped_and_the_other_file_moves(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = tmp_path / "root"
    _place(root / "f" / NAME)
    _place(root / "f" / "f1" / NAME)
    _place(root / "a" / OTHER_NAME)
    rows = _moves(tmp_path, root, ())
    captured = capsys.readouterr()
    assert len(rows) == 1
    assert rows[0].old_path == f"root/a/{OTHER_NAME}"
    assert "destination already used" in captured.err
    assert NAME in captured.err


def _moves(
    folder: Path,
    root: Path,
    planned: tuple[RenamePlanRow, ...],
) -> tuple[RenamePlanRow, ...]:
    command = PlanRootMoves()
    photos = tuple(sorted(str(path.resolve()) for path in root.rglob("*.jpg")))
    return command.call(
        folder=str(folder),
        root=str(root),
        depth=2,
        planned=planned,
        photos=photos,
    )


def _place(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"jpeg")
