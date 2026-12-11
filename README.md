# image-fingerprint

`image-fingerprint` builds a perceptual hash for photos and uses it to compare and group them.

## Install or update

pipx gives each command-line tool its own isolated environment, so no clone is needed. These steps assume [Homebrew](https://brew.sh) is already installed.

1. Install pipx and add its folder to `PATH`. Quit Terminal and open it again so the new `PATH` takes effect.

```bash
brew install pipx && pipx ensurepath
```

2. Install the tool.

```bash
pipx install "git+https://github.com/jagreschler/image-fingerprint.git@develop"
```

3. Check it works.

```bash
image-fingerprint --version
```

4. To update after a merge, run the install again with `--force`.

```bash
pipx install --force "git+https://github.com/jagreschler/image-fingerprint.git@develop"
```

## Sort a folder

Sort similar JPEGs in one step:

```bash
image-fingerprint sort FOLDER [FOLDER ...] --move-to ROOT
```

That groups every folder together, writes a rename plan, and renames each planned file into GUID-prefix folders under `ROOT`. Every file uses the same depth. Depth 1 is `ROOT/f/`. Depth 2 is `ROOT/f/f1/`. Photos that look alike match even when they start in different folders. Pass `ROOT` as one of the folders when new photos should join pictures already in the library: a match takes that picture's GUID, and a file already at its final path stays there. It writes `groups-`, `plan-`, and `undo-` CSV files named with the local time in the current directory, and prints one summary line per step. The CSV stores the common parent of the folders, and paths in the file are relative to that parent. One folder still stores that folder. `--threshold N` sets how many differing bits still count as the same picture. The default is 8. `--per-folder N` sets how many photos belong in one folder. The default is 100. A photo outside `ROOT` that is not in a pair stays where it is. A GUID-named JPEG already under `ROOT` moves to that depth folder and keeps its name, including a one-of-a-kind photo and a library that sits beside the folder being sorted. If that name is already used there, the file is skipped and named on stderr. If the plan is empty, nothing is renamed. A taken edited name moves forward one second until it is free. Apply still stops if a destination file is already there. Running the same sort again renames nothing once every file is already in the right place.

Or run the steps yourself:

1. `image-fingerprint group FOLDER [FOLDER ...]`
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

`pip install -e ".[dev]"` installs this project in place, so edits show up without reinstalling, and it also installs pytest.

### Commands

- `image-fingerprint --version` prints the installed package version.
- `image-fingerprint --help` shows the command options.
- `image-fingerprint overlaps` prints which folders share likely-duplicate photos, using only hashes already in the cache. It does not rename or change any photo.
- `image-fingerprint duplicate-report` writes those same pairs to one HTML page, with the original photos side by side, and does not copy or change any photo.
- `image-fingerprint forget PATH` removes cached fingerprints for photos inside that folder and leaves the files on disk.
- `image-fingerprint prune FOLDER` removes cached fingerprints whose files are no longer on disk and leaves every row whose file is still there.
- `image-fingerprint fingerprint PATH` prints one image's hash.
- `image-fingerprint compare PATH_A PATH_B` prints a line such as `distance 3: same picture`.
- `image-fingerprint group FOLDER [FOLDER ...]` prints a line such as `12 photos in 9 groups -> groups-2026-12-09-17-19-00.csv`.
- `image-fingerprint rename-plan GROUPS_CSV` prints a line such as `5 files to rename in 2 groups -> plan-2026-12-09-17-19-00.csv`.
- `image-fingerprint apply-renames PLAN_CSV` prints a line such as `Renamed 5 files -> undo: undo-2026-12-09-17-19-00.csv`.
- `image-fingerprint undo-renames UNDO_CSV` prints a line such as `Restored 5 files`.
- `image-fingerprint sort FOLDER [FOLDER ...]` runs group, then rename-plan, then apply-renames. It writes the groups, plan, and undo CSVs. If the plan is empty, nothing is renamed. With `--move-to`, each renamed file goes into GUID-prefix folders at one depth, and a GUID-named JPEG already under `ROOT` moves there too.
- `image-fingerprint repair REPAIR_CSV` appends a missing JPEG end marker to the files listed in that CSV. It prints a line such as `Repaired 2 files, 1 already fine`.

### Options

- `--folder FOLDER` overrides the folder stored in the CSV.
- `--threshold N` sets how many differing bits still count as the same picture, for compare, group, overlaps, duplicate-report, and sort. The default is 8.
- `--move-to ROOT` moves each renamed file into GUID-prefix folders under `ROOT`, the same depth for every file. Depth 1 is `ROOT/f/`. Depth 2 is `ROOT/f/f1/`. A GUID-named JPEG already under `ROOT` moves to that folder too, keeping its name. On rename-plan it also checks names in that folder and moves a taken edited time forward.
- `--per-folder N` sets how many photos belong in one folder, for sort, rename-plan, and apply-renames. The default is 100. The depth is the smallest one, starting at 1, where the photos that will be under `ROOT`, divided by 16 to that power, is at most N. That keeps depth 1 up to 1,600 photos and depth 2 up to 25,600.
- `--output PATH` writes the groups CSV, the rename plan, or the duplicate-report HTML to that path instead of the timestamped name.
- `--undo PATH` writes the undo CSV to that path instead of `undo-<timestamp>.csv`.

## Glossary

**Perceptual hash** — a short fingerprint of how an image looks. Photos that look alike get similar hashes even when the files differ in size, name, or compression.
