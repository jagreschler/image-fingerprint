# Command line

The `image-fingerprint` command is the way to run this package from the terminal. `--version` prints the version that was installed. `--help` prints a short description of the command and the options it accepts. `fingerprint PATH` prints the perceptual hash of one image. The files for that feature are listed in `docs/features.md`. Writing a CSV is not part of this command yet.

## Main files

- `src/image_fingerprint/entry_points/cli.py`
- `tests/test_cli.py`
