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

- `image-fingerprint --version` prints the version that is installed.
- `image-fingerprint --help` prints a short description of the command and the options it accepts.
- `image-fingerprint fingerprint PATH` prints the fingerprint of one picture.
- `image-fingerprint forget FOLDER` removes cached fingerprints for photos in that folder and leaves the photo files on disk.
- `image-fingerprint prune FOLDER` removes cached fingerprints whose files are gone and keeps every fingerprint whose file is still there.
- `image-fingerprint compare PATH_A PATH_B` prints how far apart two pictures look and whether they count as the same picture. It prints a line such as `distance 3: same picture`.
- `image-fingerprint group FOLDER [FOLDER ...]` writes a list of photos that look alike and leaves every photo where it is. It prints a line such as `12 photos in 9 groups -> groups-2026-12-09-17-19-00.csv`.
- `image-fingerprint overlaps` prints which folders share photos that look alike, using only fingerprints already saved, and leaves every photo unchanged.
- `image-fingerprint duplicate-report` writes a web page that shows each pair of photos that look alike side by side, using saved fingerprints, and leaves every photo unchanged.
- `image-fingerprint sort FOLDER [FOLDER ...]` runs group, rename-plan, and apply-renames in one step, writes the groups, plan, and undo CSVs, and with `--move-to` moves the renamed photos into GUID folders. It prints a line such as `Renamed 5 files -> undo: undo-2026-12-09-17-19-00.csv`.
- `image-fingerprint rename-plan GROUPS_CSV` writes a preview of the new names and leaves every photo where it is. It prints a line such as `5 files to rename in 2 groups -> plan-2026-12-09-17-19-00.csv`.
- `image-fingerprint apply-renames PLAN_CSV` renames the files in that plan and writes a file that can put them back. It prints a line such as `Renamed 5 files -> undo: undo-2026-12-09-17-19-00.csv`.
- `image-fingerprint repair REPAIR_CSV` adds the missing JPEG ending to each listed file that needs it. A file it cannot read is printed as `Can't read: photo.jpg` and counted on its own. It prints a line such as `Repaired 2 files, 1 already fine`, or `Repaired 2 files, 1 already fine, 1 unreadable` when a file could not be read.
- `image-fingerprint undo-renames UNDO_CSV` puts each renamed file back in its old name and place. It prints a line such as `Restored 5 files`.

### Options

- `--folder FOLDER` overrides the folder stored in the CSV.
- `--threshold N` sets how many differing bits still count as the same picture, for compare, group, overlaps, duplicate-report, and sort. The default is 8.
- `--move-to ROOT` moves each renamed file into GUID-prefix folders under `ROOT`, the same depth for every file. Depth 1 is `ROOT/f/`. Depth 2 is `ROOT/f/f1/`. A GUID-named JPEG already under `ROOT` moves to that folder too, keeping its name. On rename-plan it also checks names in that folder and moves a taken edited time forward.
- `--per-folder N` sets how many photos belong in one folder, for sort, rename-plan, and apply-renames. The default is 100. The depth is the smallest one, starting at 1, where the photos that will be under `ROOT`, divided by 16 to that power, is at most N. That keeps depth 1 up to 1,600 photos and depth 2 up to 25,600.
- `--output PATH` writes the groups CSV, the rename plan, or the duplicate-report HTML to that path instead of the timestamped name.
- `--undo PATH` writes the undo CSV to that path instead of `undo-<timestamp>.csv`.
- `--delete-empty` deletes 0-byte files under each folder that group, sort, or rename-plan scans, and prints how many it deleted. Without it, those commands print `find <folder> -size 0 -print -delete` when an empty file is there and leave the file on disk.

## Glossary

**Perceptual hash** — a short fingerprint of how an image looks. Photos that look alike get similar hashes even when the files differ in size, name, or compression.
