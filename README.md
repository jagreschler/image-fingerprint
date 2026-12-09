# image-fingerprint

`image-fingerprint` builds a perceptual hash for one photo. `image-fingerprint fingerprint PATH` prints that hash. Grouping similar photos into a CSV comes in a later change.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

`pip install -e ".[dev]"` installs this project in place, so edits show up without reinstalling, and it also installs pytest. After that, `image-fingerprint --version` prints the installed package version, `image-fingerprint --help` shows the command options, and `image-fingerprint fingerprint PATH` prints one image's hash.

## Glossary

**Perceptual hash** — a short fingerprint of how an image looks. Photos that look alike get similar hashes even when the files differ in size, name, or compression.
