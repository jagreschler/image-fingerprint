import csv
import subprocess
from pathlib import Path

from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.commands.fingerprint_image import FingerprintImage
from tests.cli_assertions import assert_one_line_cli_error
from tests.image_builders import (
    save_checkerboard,
    save_flat_with_stripe,
    save_resized_copy,
)


def file_bytes(folder: Path) -> dict[str, bytes]:
    recorded = {}
    for path in folder.rglob("*"):
        if path.is_file():
            recorded[path.relative_to(folder).as_posix()] = path.read_bytes()
    return recorded


def read_groups(output: Path) -> list[dict[str, str]]:
    with output.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_resized_copy_groups_with_the_original_and_files_stay_put(
    tmp_path: Path,
) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    checker = save_checkerboard(folder / "checker.jpg", size=64)
    save_resized_copy(checker, folder / "copy.jpg", size=32)
    save_flat_with_stripe(folder / "stripe.jpg")
    before = file_bytes(folder)
    output = tmp_path / "groups.csv"
    completed = subprocess.run(
        [
            "image-fingerprint",
            "group",
            str(folder),
            "--output",
            str(output),
        ],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert completed.stderr == ""
    assert completed.stdout == f"3 photos in 2 groups -> {output}\n"
    assert file_bytes(folder) == before
    rows = read_groups(output)
    fingerprint_command = FingerprintImage()
    groups = {}
    for row in rows:
        image_path = folder / row["path"]
        expected = fingerprint_command.call(path=str(image_path))
        assert row["fingerprint"] == expected
        groups[row["path"]] = row["group"]
    assert [row["path"] for row in rows] == ["checker.jpg", "copy.jpg", "stripe.jpg"]
    assert groups["checker.jpg"] == groups["copy.jpg"] == "1"
    assert groups["stripe.jpg"] == "2"


def test_threshold_joins_photos_only_within_that_distance(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    checker = save_checkerboard(folder / "checker.jpg")
    stripe = save_flat_with_stripe(folder / "stripe.jpg")
    fingerprint_command = FingerprintImage()
    checker_fingerprint = fingerprint_command.call(path=str(checker))
    stripe_fingerprint = fingerprint_command.call(path=str(stripe))
    compare = CompareFingerprints()
    comparison = compare.call(first=checker_fingerprint, second=stripe_fingerprint)
    joined = tmp_path / "joined.csv"
    joined_run = subprocess.run(
        [
            "image-fingerprint",
            "group",
            str(folder),
            "--output",
            str(joined),
            "--threshold",
            str(comparison.distance),
        ],
        capture_output=True,
        text=True,
    )
    split = tmp_path / "split.csv"
    split_run = subprocess.run(
        [
            "image-fingerprint",
            "group",
            str(folder),
            "--output",
            str(split),
            "--threshold",
            str(comparison.distance - 1),
        ],
        capture_output=True,
        text=True,
    )
    assert joined_run.returncode == 0
    assert split_run.returncode == 0
    joined_groups = {row["path"]: row["group"] for row in read_groups(joined)}
    split_groups = {row["path"]: row["group"] for row in read_groups(split)}
    assert joined_groups["checker.jpg"] == joined_groups["stripe.jpg"]
    assert split_groups["checker.jpg"] != split_groups["stripe.jpg"]


def test_unreadable_jpeg_is_skipped_and_the_run_succeeds(tmp_path: Path) -> None:
    folder = tmp_path / "photos"
    folder.mkdir()
    save_checkerboard(folder / "checker.jpg")
    (folder / "notes.jpg").write_text("not a picture", encoding="utf-8")
    before = file_bytes(folder)
    output = tmp_path / "groups.csv"
    completed = subprocess.run(
        ["image-fingerprint", "group", str(folder), "--output", str(output)],
        capture_output=True,
        text=True,
    )
    warning = completed.stderr.strip()
    rows = read_groups(output)
    assert completed.returncode == 0
    assert completed.stdout == f"1 photos in 1 groups -> {output}\n"
    assert "\n" not in warning
    assert "notes.jpg" in warning
    assert "Traceback" not in completed.stderr
    assert [row["path"] for row in rows] == ["checker.jpg"]
    assert file_bytes(folder) == before


def test_missing_folder_exits_with_an_error(tmp_path: Path) -> None:
    missing = tmp_path / "missing"
    output = tmp_path / "groups.csv"
    completed = subprocess.run(
        ["image-fingerprint", "group", str(missing), "--output", str(output)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, missing, "folder")
    assert not output.exists()
