# image-fingerprint

`image-fingerprint` is a small Python library that will build a perceptual hash for a photo, plus a command that groups similar photos into a CSV. This first setup only installs the package, the `image-fingerprint` command, and the test runner. Hashing and grouping come in later changes.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

`pip install -e ".[dev]"` installs this project in place, so edits show up without reinstalling, and it also installs pytest. After that, `image-fingerprint --version` prints the installed package version and `image-fingerprint --help` shows the command options.

## Glossary

**Perceptual hash** — a short fingerprint of how an image looks. Photos that look alike get similar hashes even when the files differ in size, name, or compression.
