# Command line

The `image-fingerprint` command is the way to run this package from the terminal. `--version` prints the version that was installed. `--help` prints a short description of the command and the options it accepts. `fingerprint PATH` prints the perceptual hash of one image. `compare PATH_A PATH_B` prints the bit distance and whether the two images match. `sort FOLDER [FOLDER ...]` groups the photos, writes a rename plan, and renames them. More than one folder matches look-alikes across those folders. The CSV stores their common parent, and the paths stay relative to it. One folder still stores that folder. `--move-to ROOT` also moves each renamed file into GUID-prefix folders under `ROOT`, all at one depth. `--per-folder N` sets how many photos belong in one folder. The default is 100. Passing `ROOT` as a folder lets a new photo take the GUID of a match already in the library, and leaves a file that is already in its depth folder. A GUID-named JPEG under `ROOT` that is in another folder moves to that depth and keeps its name, including a library that sits beside the folder being sorted. A taken edited name moves forward one second until that destination is free. `--threshold N` is the same limit as `group`. `group FOLDER [FOLDER ...]` writes groups of similar JPEGs and does not change the photos. `rename-plan GROUPS_CSV` writes a preview of new names and does not rename the photos. `apply-renames PLAN_CSV` renames those files and writes an undo CSV. `--move-to ROOT` also moves each renamed file into those same GUID-prefix folders. `--per-folder N` is the same limit as `sort`. `--output` and `--undo` are optional. Left out, the file is `groups-`, `plan-`, or `undo-` plus the local time, in the current directory. A path that is passed is used as given. `undo-renames UNDO_CSV` puts the names back. Those three commands read the photo folder from the CSV. `--folder` is optional and overrides that stored path. The files for each feature are listed in `docs/features.md`.

## Main files

- `src/image_fingerprint/entry_points/cli.py`
- `src/image_fingerprint/entry_points/register_subcommands.py`
- `src/image_fingerprint/entry_points/chosen_folder.py`
- `src/image_fingerprint/entry_points/fingerprint_subcommand.py`
- `src/image_fingerprint/entry_points/compare_subcommand.py`
- `src/image_fingerprint/entry_points/sort_subcommand.py`
- `src/image_fingerprint/entry_points/group_subcommand.py`
- `src/image_fingerprint/entry_points/rename_plan_subcommand.py`
- `src/image_fingerprint/entry_points/apply_renames_subcommand.py`
- `src/image_fingerprint/entry_points/undo_renames_subcommand.py`
- `tests/test_cli.py`
