import subprocess
from datetime import datetime
from pathlib import Path

import pytest

from image_fingerprint.commands.build_timestamped_path import BuildTimestampedPath
from image_fingerprint.commands.compare_fingerprints import DEFAULT_THRESHOLD
from image_fingerprint.entry_points.duplicate_report_subcommand import (
    duplicate_report_subcommand,
)
from image_fingerprint.repositories.fingerprint_cache import FingerprintCache
from tests.overlap_helpers import DISTANT, SAME, folder, store

WHEN_NAME = "duplicate-report-2026-12-10-04-42-00.html"


def test_the_default_name_uses_html() -> None:
    path = BuildTimestampedPath().call(
        kind="duplicate-report",
        given=None,
        now=datetime(2026, 12, 10, 4, 42, 0),
        suffix=".html",
    )
    assert path == WHEN_NAME


def test_the_page_lists_pairs_most_first_and_escapes_names(tmp_path: Path) -> None:
    tricky = tmp_path / "beach" / "a<b&.jpg"
    store(tricky, phash=SAME)
    store(tmp_path / "beach" / "b.jpg", phash=DISTANT)
    store(tmp_path / "edits" / "a.jpg", phash=SAME)
    store(tmp_path / "edits" / "b.jpg", phash=DISTANT)
    store(tmp_path / "summer" / "only.jpg", phash=SAME)
    before = tricky.read_bytes()
    output = tmp_path / "report.html"
    duplicate_report_subcommand(threshold=DEFAULT_THRESHOLD, output=str(output))
    page = output.read_text(encoding="utf-8")
    beach = folder(tmp_path, "beach")
    edits = folder(tmp_path, "edits")
    summer = folder(tmp_path, "summer")
    headings = page.split("<h2>")[1:]
    assert len(headings) == 3
    assert headings[0].startswith(f"2 likely duplicates: {beach} &lt;-&gt; {edits}")
    assert headings[1].startswith(f"1 likely duplicate: {beach} &lt;-&gt; {summer}")
    assert headings[2].startswith(f"1 likely duplicate: {edits} &lt;-&gt; {summer}")
    assert "a&lt;b&amp;.jpg" in page
    assert "a<b&.jpg" not in page
    assert Path(tricky.resolve()).as_uri() in page
    assert 'loading="lazy"' in page
    assert "max-width:240px" in page
    assert "distance 0" in page
    assert tricky.read_bytes() == before


def test_an_empty_report_writes_no_file(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
    output = tmp_path / "report.html"
    duplicate_report_subcommand(threshold=DEFAULT_THRESHOLD, output=str(output))
    captured = capsys.readouterr()
    assert captured.out == "No likely duplicates across folders.\n"
    assert not output.exists()


def test_a_broken_cache_writes_nothing(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    store(tmp_path / "beach" / "a.jpg", phash=SAME)
    output = tmp_path / "report.html"
    cache = FingerprintCache.current()
    connection = cache._connection
    assert connection is not None
    connection.close()
    with pytest.raises(SystemExit) as raised:
        duplicate_report_subcommand(threshold=DEFAULT_THRESHOLD, output=str(output))
    captured = capsys.readouterr()
    assert raised.value.code == 1
    assert captured.out == ""
    assert "No likely duplicates" not in captured.err
    assert "cache" in captured.err
    assert not output.exists()


def test_the_command_prints_the_timestamped_html_and_leaves_photos(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    photo = tmp_path / "beach" / "a.jpg"
    store(photo, phash=SAME)
    store(tmp_path / "edits" / "a.jpg", phash=SAME)
    before = photo.read_bytes()
    FingerprintCache.close_current()
    monkeypatch.chdir(tmp_path)
    completed = subprocess.run(
        ["image-fingerprint", "duplicate-report"],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert completed.stdout.startswith("1 likely duplicate pair -> duplicate-report-")
    assert completed.stdout.strip().endswith(".html")
    written = list(tmp_path.glob("duplicate-report-*.html"))
    assert len(written) == 1
    page = written[0].read_text(encoding="utf-8")
    assert "file://" in page
    assert photo.read_bytes() == before
