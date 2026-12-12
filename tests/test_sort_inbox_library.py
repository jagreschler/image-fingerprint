import subprocess
from datetime import datetime
from pathlib import Path

import pytest

from image_fingerprint.entry_points.rename_plan_subcommand import rename_plan_subcommand
from image_fingerprint.queries.find_jpegs_with_guid_prefix import FindJpegsWithGuidPrefix
from tests.image_builders import save_checkerboard, save_flat_with_stripe


def test_sort_from_an_inbox_lays_out_a_sibling_library_and_undo_restores(
    tmp_path: Path,
) -> None:
    inbox = tmp_path / "inbox"
    library = tmp_path / "library"
    inbox.mkdir()
    save_checkerboard(inbox / "pair-a.jpg", size=64)
    (inbox / "pair-b.jpg").write_bytes((inbox / "pair-a.jpg").read_bytes())
    save_flat_with_stripe(inbox / "lone.jpg")
    for index in range(17):
        guid = f"{index:02x}000000-1111-4111-8111-111111111111"
        path = library / guid[0] / f"{guid}-original.jpg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"jpeg")
    before = _snapshot(inbox, library)
    completed = _sort(inbox, library, tmp_path)
    assert completed.returncode == 0, completed.stderr
    assert "Traceback" not in completed.stderr
    plan = next(tmp_path.glob("plan-*.csv")).read_text(encoding="utf-8")
    assert "../library/" in plan
    library_files = sorted(library.rglob("*.jpg"))
    assert len(library_files) == 19
    for path in library_files:
        relative = path.relative_to(library)
        guid = path.name[:36].lower()
        assert relative.parts == (guid[0], guid[:2], path.name)
    assert sorted(path.name for path in inbox.rglob("*.jpg")) == ["lone.jpg"]
    again = _sort(inbox, library, tmp_path)
    assert again.returncode == 0, again.stderr
    assert "0 files to rename" in again.stdout
    assert "Renamed" not in again.stdout
    undo = next(tmp_path.glob("undo-*.csv"))
    restored = subprocess.run(
        ["image-fingerprint", "undo-renames", str(undo)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    assert restored.returncode == 0, restored.stderr
    assert _snapshot(inbox, library) == before


def test_rename_plan_lists_the_library_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    inbox = tmp_path / "inbox"
    library = tmp_path / "library"
    inbox.mkdir()
    (inbox / "shot.jpg").write_bytes(b"jpeg")
    groups = tmp_path / "groups.csv"
    groups.write_text("group,path\n1,shot.jpg\n", encoding="utf-8")
    calls: list[str] = []
    original = FindJpegsWithGuidPrefix.call

    def counted(self: FindJpegsWithGuidPrefix, *, root: str) -> tuple[str, ...]:
        calls.append(root)
        return original(self, root=root)

    monkeypatch.setattr(FindJpegsWithGuidPrefix, "call", counted)
    rename_plan_subcommand(
        groups_csv=str(groups),
        output=str(tmp_path / "plan.csv"),
        folder=str(inbox),
        move_to=str(library),
        per_folder=1,
        now=datetime(2026, 12, 11),
    )
    assert calls == [str(library)]


def _snapshot(inbox: Path, library: Path) -> dict[str, bytes]:
    root = inbox.parent
    recorded: dict[str, bytes] = {}
    for folder in (inbox, library):
        for path in folder.rglob("*.jpg"):
            recorded[path.relative_to(root).as_posix()] = path.read_bytes()
    return recorded


def _sort(inbox: Path, library: Path, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "image-fingerprint",
            "sort",
            str(inbox),
            "--move-to",
            str(library),
            "--per-folder",
            "1",
        ],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
