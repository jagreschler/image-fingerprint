import subprocess
from pathlib import Path


def assert_one_line_cli_error(
    completed: subprocess.CompletedProcess[str],
    path: Path,
    word: str,
) -> None:
    error_line = completed.stderr.strip()
    assert completed.returncode != 0
    assert completed.stdout == ""
    assert "\n" not in error_line
    assert error_line != ""
    assert "Traceback" not in completed.stderr
    assert word in error_line.lower()
    assert str(path) in error_line
