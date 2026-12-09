import pytest

from image_fingerprint.commands.check_pull_request_version import CheckPullRequestVersion
from image_fingerprint.commands.check_pull_request_version import main


def test_matching_version_is_accepted() -> None:
    CheckPullRequestVersion(version="0.3.0", pull_request_number=3).call()


def test_wrong_version_names_the_one_to_set() -> None:
    command = CheckPullRequestVersion(version="0.2.0", pull_request_number=3)
    with pytest.raises(ValueError, match="Set version in pyproject.toml to 0.3.0"):
        command.call()


def test_cli_fails_when_the_version_is_wrong(tmp_path, monkeypatch, capsys) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nversion = "0.2.0"\n', encoding="utf-8")
    monkeypatch.setenv("PR_NUMBER", "3")
    monkeypatch.setenv("PYPROJECT", str(pyproject))
    exit_code = main()
    captured = capsys.readouterr()
    assert exit_code == 1
    assert captured.err.strip() == "Set version in pyproject.toml to 0.3.0"


def test_cli_passes_when_the_version_matches(tmp_path, monkeypatch, capsys) -> None:
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nversion = "0.3.0"\n', encoding="utf-8")
    monkeypatch.setenv("PR_NUMBER", "3")
    monkeypatch.setenv("PYPROJECT", str(pyproject))
    exit_code = main()
    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.err == ""
