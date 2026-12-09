# Features

- [Command line](features/command-line.md)
- [Versions and releases](features/versions-and-releases.md)
- Fingerprint one image: `src/image_fingerprint/commands/fingerprint_image.py`, `src/image_fingerprint/entry_points/cli.py`, `src/image_fingerprint/entry_points/fingerprint_subcommand.py`, `tests/test_fingerprint_image.py`, `tests/image_builders.py`
- Compare two images: `src/image_fingerprint/commands/compare_fingerprints.py`, `src/image_fingerprint/value_objects/fingerprint_comparison.py`, `src/image_fingerprint/entry_points/compare_subcommand.py`, `tests/test_compare_fingerprints.py`, `tests/test_compare_cli.py`
- Group photos in a folder: `src/image_fingerprint/commands/group_photos.py`, `src/image_fingerprint/commands/list_jpeg_files.py`, `src/image_fingerprint/commands/collect_photo_fingerprints.py`, `src/image_fingerprint/commands/write_groups_csv.py`, `src/image_fingerprint/value_objects/grouped_photo.py`, `src/image_fingerprint/value_objects/photo_fingerprint.py`, `src/image_fingerprint/entry_points/group_subcommand.py`, `tests/test_group_photos.py`, `tests/test_group_cli.py`, `tests/test_group_cli_errors.py`, `tests/group_cli_helpers.py`, `tests/test_list_jpeg_files.py`, `tests/test_collect_photo_fingerprints.py`, `tests/test_write_groups_csv.py`
