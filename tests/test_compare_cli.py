import re
import subprocess
from pathlib import Path

from tests.cli_assertions import assert_one_line_cli_error
from tests.image_builders import (
    save_checkerboard,
    save_flat_with_stripe,
    save_resized_copy,
)


def test_resized_copy_is_the_same_picture(tmp_path: Path) -> None:
    original_path = save_checkerboard(tmp_path / "original.png", size=64)
    resized_path = save_resized_copy(original_path, tmp_path / "resized.png", size=32)
    completed = subprocess.run(
        ["image-fingerprint", "compare", str(original_path), str(resized_path)],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert re.fullmatch(r"distance \d+: same picture\n", completed.stdout)
    assert completed.stderr == ""


def test_checkerboard_and_stripe_are_different_pictures(tmp_path: Path) -> None:
    checker_path = save_checkerboard(tmp_path / "checker.png")
    stripe_path = save_flat_with_stripe(tmp_path / "stripe.png")
    completed = subprocess.run(
        ["image-fingerprint", "compare", str(checker_path), str(stripe_path)],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert re.fullmatch(r"distance \d+: different pictures\n", completed.stdout)
    assert completed.stderr == ""


def test_threshold_zero_still_matches_an_identical_image(tmp_path: Path) -> None:
    image_path = save_checkerboard(tmp_path / "checker.png")
    completed = subprocess.run(
        [
            "image-fingerprint",
            "compare",
            str(image_path),
            str(image_path),
            "--threshold",
            "0",
        ],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert re.fullmatch(r"distance 0: same picture\n", completed.stdout)


def test_missing_file_exits_with_an_error(tmp_path: Path) -> None:
    image_path = save_checkerboard(tmp_path / "checker.png")
    missing_path = tmp_path / "missing.png"
    completed = subprocess.run(
        ["image-fingerprint", "compare", str(image_path), str(missing_path)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, missing_path, "file")


def test_non_image_exits_with_an_error(tmp_path: Path) -> None:
    image_path = save_checkerboard(tmp_path / "checker.png")
    notes_path = tmp_path / "notes.txt"
    notes_path.write_text("not a picture", encoding="utf-8")
    completed = subprocess.run(
        ["image-fingerprint", "compare", str(notes_path), str(image_path)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, notes_path, "image")
