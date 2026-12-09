# image-fingerprint

`image-fingerprint` builds a perceptual hash for photos, compares two photos, and groups a folder of JPEG photos into a CSV. `image-fingerprint fingerprint PATH` prints one hash. `image-fingerprint compare PATH_A PATH_B` prints how many bits differ and whether that is the same picture. `image-fingerprint group FOLDER --output groups.csv` writes one row per photo and does not move or edit the files. `image-fingerprint rename-plan GROUPS_CSV --output plan.csv` writes a preview of new names and does not rename anything. `image-fingerprint apply-renames PLAN_CSV --undo undo.csv` renames the files in that plan. `image-fingerprint undo-renames UNDO_CSV` reverses that rename. Each CSV remembers the photo folder, so `--folder` is optional and overrides the stored path.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

`pip install -e ".[dev]"` installs this project in place, so edits show up without reinstalling, and it also installs pytest. After that, `image-fingerprint --version` prints the installed package version, and `image-fingerprint --help` shows the command options. `image-fingerprint fingerprint PATH` prints one image's hash. `image-fingerprint compare PATH_A PATH_B` prints a line such as `distance 3: same picture`. `image-fingerprint group FOLDER --output groups.csv` prints a line such as `12 photos in 9 groups -> groups.csv`. `image-fingerprint rename-plan GROUPS_CSV --output plan.csv` prints a line such as `5 files to rename in 2 groups -> plan.csv`. `image-fingerprint apply-renames PLAN_CSV --undo undo.csv` prints a line such as `Renamed 5 files -> undo: undo.csv`. `image-fingerprint undo-renames UNDO_CSV` prints a line such as `Restored 5 files`. `--folder FOLDER` overrides the folder stored in the CSV. `--threshold N` sets how many differing bits still count as the same picture, for both compare and group. The default is 8.

## Glossary

**Perceptual hash** — a short fingerprint of how an image looks. Photos that look alike get similar hashes even when the files differ in size, name, or compression.
