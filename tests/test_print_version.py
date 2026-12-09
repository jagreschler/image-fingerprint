import subprocess

from importlib.metadata import version


def test_version_option_prints_installed_package_version() -> None:
    package_version = version("image-fingerprint")
    completed = subprocess.run(
        ["image-fingerprint", "--version"],
        check=True,
        capture_output=True,
        text=True,
    )
    printed_version = completed.stdout.strip()
    assert printed_version == package_version
