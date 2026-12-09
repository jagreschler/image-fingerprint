import pytest

from image_fingerprint.commands.read_project_version import ReadProjectVersion


def test_reads_the_project_version() -> None:
    text = '[project]\nname = "image-fingerprint"\nversion = "0.3.0"\n'
    version = ReadProjectVersion(text=text).call()
    assert version == "0.3.0"


def test_missing_version_is_rejected() -> None:
    text = '[project]\nname = "image-fingerprint"\n'
    command = ReadProjectVersion(text=text)
    with pytest.raises(ValueError, match="no project version"):
        command.call()
