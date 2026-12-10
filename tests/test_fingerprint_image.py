import subprocess
from pathlib import Path

from PIL import Image, ImageFile

from image_fingerprint.commands.compare_fingerprints import CompareFingerprints
from image_fingerprint.commands.fingerprint_image import FingerprintImage
from tests.cli_assertions import assert_one_line_cli_error
from tests.image_builders import (
    save_checkerboard,
    save_flat_with_stripe,
    save_resized_copy,
)

FEW_BITS = 4
MANY_BITS = 16


def test_fingerprint_is_16_lowercase_hex_characters(tmp_path: Path) -> None:
    image_path = save_checkerboard(tmp_path / "checker.png")
    command = FingerprintImage()
    fingerprint = command.call(path=str(image_path))
    assert len(fingerprint) == 16
    assert set(fingerprint) <= set("0123456789abcdef")


def test_same_image_always_has_the_same_fingerprint(tmp_path: Path) -> None:
    first_path = save_checkerboard(tmp_path / "first.png")
    second_path = save_checkerboard(tmp_path / "second.png")
    command = FingerprintImage()
    first_fingerprint = command.call(path=str(first_path))
    second_fingerprint = command.call(path=str(second_path))
    assert first_fingerprint == second_fingerprint


def test_resized_copy_stays_within_a_few_bits(tmp_path: Path) -> None:
    original_path = save_checkerboard(tmp_path / "original.png", size=64)
    resized_path = save_resized_copy(original_path, tmp_path / "resized.png", size=32)
    command = FingerprintImage()
    original_fingerprint = command.call(path=str(original_path))
    resized_fingerprint = command.call(path=str(resized_path))
    compare = CompareFingerprints()
    comparison = compare.call(
        first=original_fingerprint,
        second=resized_fingerprint,
    )
    assert comparison.distance <= FEW_BITS


def test_different_images_differ_by_many_bits(tmp_path: Path) -> None:
    checker_path = save_checkerboard(tmp_path / "checker.png")
    stripe_path = save_flat_with_stripe(tmp_path / "stripe.png")
    command = FingerprintImage()
    checker_fingerprint = command.call(path=str(checker_path))
    stripe_fingerprint = command.call(path=str(stripe_path))
    compare = CompareFingerprints()
    comparison = compare.call(
        first=checker_fingerprint,
        second=stripe_fingerprint,
    )
    assert comparison.distance >= MANY_BITS


def test_cli_prints_the_fingerprint(tmp_path: Path) -> None:
    image_path = save_checkerboard(tmp_path / "checker.png")
    command = FingerprintImage()
    fingerprint = command.call(path=str(image_path))
    completed = subprocess.run(
        ["image-fingerprint", "fingerprint", str(image_path)],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert completed.stdout == f"{fingerprint}\n"
    assert completed.stderr == ""


def test_cli_missing_file_exits_with_an_error(tmp_path: Path) -> None:
    missing_path = tmp_path / "missing.png"
    completed = subprocess.run(
        ["image-fingerprint", "fingerprint", str(missing_path)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, missing_path, "file")


def test_a_truncated_jpeg_gets_a_fingerprint_and_the_setting_is_restored(
    tmp_path: Path,
) -> None:
    image_path = tmp_path / "short.jpg"
    Image.new("RGB", (32, 32), (20, 40, 60)).save(image_path, format="JPEG")
    whole = image_path.read_bytes()
    image_path.write_bytes(whole[:-8])
    command = FingerprintImage()
    ImageFile.LOAD_TRUNCATED_IMAGES = False
    try:
        fingerprint = command.call(path=str(image_path))
        assert len(fingerprint) == 16
        assert set(fingerprint) <= set("0123456789abcdef")
        assert ImageFile.LOAD_TRUNCATED_IMAGES is False
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        again = command.call(path=str(image_path))
        assert again == fingerprint
        assert ImageFile.LOAD_TRUNCATED_IMAGES is True
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = False


def test_cli_non_image_exits_with_an_error(tmp_path: Path) -> None:
    notes_path = tmp_path / "notes.txt"
    notes_path.write_text("not a picture", encoding="utf-8")
    completed = subprocess.run(
        ["image-fingerprint", "fingerprint", str(notes_path)],
        capture_output=True,
        text=True,
    )
    assert_one_line_cli_error(completed, notes_path, "image")
