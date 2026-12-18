# Design patterns

Folders under `src/image_fingerprint/` are named for the role of the code in them. This page names each role the code actually uses, and points at a few real files.

## Command

A command does one job. The class name is a verb, and the method is `call`. Callers pass the inputs as keyword arguments.

- `src/image_fingerprint/commands/plan_renames.py`
- `src/image_fingerprint/commands/move_file.py`
- `src/image_fingerprint/commands/group_photos.py`

## Query

A query answers a question from files or from numbers already in hand. It does not rename a photo or write the cache.

- `src/image_fingerprint/queries/find_jpegs_with_guid_prefix.py`
- `src/image_fingerprint/queries/find_empty_files.py`
- `src/image_fingerprint/queries/guid_folder_depth.py`

## Value object

A value object is a small frozen record passed from one command to another. It has no `call`.

- `src/image_fingerprint/value_objects/rename_plan_row.py`
- `src/image_fingerprint/value_objects/repair_result.py`
- `src/image_fingerprint/value_objects/empty_files.py`

## Repository

A repository reads and writes the fingerprint cache. Other code asks the repository instead of opening the database itself.

- `src/image_fingerprint/repositories/fingerprint_cache.py`
- `src/image_fingerprint/repositories/forget_cached_folder.py`
- `src/image_fingerprint/repositories/delete_cached_paths.py`

## Presenter

A presenter turns a result into text or a page a person can read. It does not decide which photos match.

- `src/image_fingerprint/presenters/count_progress.py`
- `src/image_fingerprint/presenters/render_duplicate_report.py`
- `src/image_fingerprint/presenters/present_empty_files.py`

## Entry point

An entry point is the command-line program. It reads the arguments and calls the command or query that does the work.

- `src/image_fingerprint/entry_points/cli.py`
- `src/image_fingerprint/entry_points/sort_subcommand.py`
- `src/image_fingerprint/entry_points/register_subcommands.py`

## Protocol

A protocol is the shape of a function a command can be given. Remembering a fingerprint takes any function that hashes one file, and `ComputePhash` is the function this program passes.

- `src/image_fingerprint/protocols/compute_hash.py`
- `src/image_fingerprint/commands/compute_phash.py`
- `src/image_fingerprint/commands/remember_phash.py`

## Index

An index finds photos whose fingerprints are close, so grouping does not compare every photo with every other photo.

- `src/image_fingerprint/indexes/phash_index.py`

## Validator

A validator rejects a bad input before the rest of the work runs. A bad `--per-folder` value is refused at the command line. A rename plan that would overwrite a file is refused before any file moves. A groups file with the wrong columns is refused before a plan is written.

- `src/image_fingerprint/entry_points/register_file_subcommands.py`
- `src/image_fingerprint/commands/check_rename_plan.py`
- `src/image_fingerprint/commands/read_groups_csv.py`
