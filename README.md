# image-fingerprint

`image-fingerprint` builds a perceptual hash for photos and uses it to compare and group them.

## Sort a folder

Sort similar JPEGs in one step:

```bash
image-fingerprint sort FOLDER --move-to ROOT
```

That groups the folder, writes a rename plan, and renames each planned file into `ROOT/<first GUID character>/`. It writes `groups-`, `plan-`, and `undo-` CSV files named with the local time in the current directory, and prints one summary line per step. `--threshold N` sets how many differing bits still count as the same picture. The default is 8. A photo that is not in a pair stays where it is. If the plan is empty, nothing is renamed. A taken edited name moves forward one second until it is free. Apply still stops if a destination file is already there.

Or run the steps yourself:

1. `image-fingerprint group FOLDER`
2. `image-fingerprint rename-plan GROUPS_CSV --move-to ROOT`
3. `image-fingerprint apply-renames PLAN_CSV --move-to ROOT`
4. `image-fingerprint undo-renames UNDO_CSV`

`--folder FOLDER` overrides the folder stored in a CSV. `--output` and `--undo` use a path you pass instead of the timestamped name.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

`pip install -e ".[dev]"` installs this project in place, so edits show up without reinstalling, and it also installs pytest. After that, `image-fingerprint --version` prints the installed package version, and `image-fingerprint --help` shows the command options. `image-fingerprint fingerprint PATH` prints one image's hash. `image-fingerprint compare PATH_A PATH_B` prints a line such as `distance 3: same picture`. `image-fingerprint group FOLDER` prints a line such as `12 photos in 9 groups -> groups-2026-12-09-17-19-00.csv`. `image-fingerprint rename-plan GROUPS_CSV` prints a line such as `5 files to rename in 2 groups -> plan-2026-12-09-17-19-00.csv`. `image-fingerprint apply-renames PLAN_CSV` prints a line such as `Renamed 5 files -> undo: undo-2026-12-09-17-19-00.csv`. `image-fingerprint undo-renames UNDO_CSV` prints a line such as `Restored 5 files`. `--folder FOLDER` overrides the folder stored in the CSV. `--threshold N` sets how many differing bits still count as the same picture, for both compare and group. The default is 8.

## Glossary

**Perceptual hash** — a short fingerprint of how an image looks. Photos that look alike get similar hashes even when the files differ in size, name, or compression.
