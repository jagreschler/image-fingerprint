# Decisions

## 2026-12-08 — New repo, src layout, Git flow

This work lives in a new repository so the fingerprint library can be installed and tested on its own, apart from any photo app that uses it later.

**Src layout** means the installable code sits in `src/image_fingerprint/` rather than a package folder at the repository root. Tests and scripts then import the installed package, which matches what a user gets from `pip install`.

**Git flow** means everyday changes merge into `develop` through pull requests. `main` stays the stable line and is not the target of this work. Version numbers follow the pull request: this setup is `0.1.0` because it is pull request 1.

## 2026-12-08 — Folders by design pattern, one note per feature

Code folders are named for the design pattern the code implements, not for a product feature. The command-line program is an entry point, so it lives in `src/image_fingerprint/entry_points/`. A new pattern folder is added only when code of that pattern exists.

Each feature gets its own note in `docs/features/`. The note says what the feature does in plain English and lists the source and test files that belong to it. `docs/features.md` stays a short index: one line per feature, linking to that note.

Folders show the role of each piece of code. The feature notes show which files belong together when one feature uses more than one role.

## 2026-12-08 — Per-PR versions and pre-releases

Each merged pull request is a numbered snapshot. The version in `pyproject.toml` is `0.<pull request number>.0`, and the tag on that merge is the same number with a `v` in front. The version file and the tag always name the same snapshot. Pull request 3 is `0.3.0` and `v0.3.0`.

Merging into `develop` publishes that tag as a GitHub pre-release. The notes are the pull request's "What this does and why" section plus a link to the pull request, so a person can read what changed in plain English. If the tag is already there, the job stops and leaves it alone.

Weekly releases happen separately. A person approves a pull request from `develop` into `main`. That merge publishes a full release for the version already in `pyproject.toml`. It does not create a pre-release. If the pre-release for that version already exists, the job marks it as the latest full release.

## 2026-12-09 — phash, printed as 16 hex characters

A fingerprint has to treat a resized photo as the same picture. A hash of the file bytes changes when any byte changes, so a smaller copy looks like a different photo.

**phash** (perceptual hash) shrinks the image to a coarse light-and-dark pattern and stores that pattern in 64 bits. `imagehash.phash` is the function that does this, on a picture Pillow has opened. Photos that look alike differ by only a few bits. Photos that look different differ by many bits. That bit count is the Hamming distance.

Those 64 bits are written as 16 lowercase hexadecimal characters, with no prefix. Hex is plain text, it is short, and the same fingerprint is always the same 16 characters. Two fingerprints can be compared as text, or by counting the bits that differ.

## 2026-12-09 — Hamming distance, default threshold 8

A match means "these look like the same picture," not "these strings are identical." A resized copy can flip a few bits and still be the same photo, so comparing the hex text for equality would call that copy a different picture.

**Hamming distance** is the number of bits that differ. The command XORs the two 64-bit values and counts the 1 bits with `int.bit_count()`. Distance 0 means the fingerprints are the same. A small distance means the pictures look alike. A large distance means they do not.

The default threshold is 8. Distance 8 or less is a match, and 9 is not. Eight leaves room for a resize, and it still keeps a checkerboard and a stripe apart. The threshold is an argument (`--threshold` on the command line) so a caller can choose a stricter or looser limit.

## 2026-12-09 — Single linkage, written to a CSV

Photos of one scene often form a chain. A crop looks like the original, and a smaller copy looks like the crop, but the crop and another edit can sit farther apart than the threshold. **Single linkage** puts two photos in the same group when their fingerprints are within the threshold, or when a chain of photos connects them. Each pair is checked. Union-find records which photos belong together.

The command writes that result to a CSV and leaves every photo where it is. The file is a list a person can open, sort, and check. Moving or renaming would risk the only copy of a picture. The columns are `group`, `path`, and `fingerprint`. Group numbers start at 1, in the order of each group's first photo after the paths are sorted. A photo with no partner is still a row, in a group of its own.

## 2026-12-09 — A rename plan, not a rename

The next step after grouping is a name for each photo, but this command only writes the names. A person can open the CSV and check it. Nothing is renamed, moved, or edited. Applying the plan, and writing an undo file, is a later change. A wrong plan should be harmless.

Photos in one group share one GUID. A GUID is any UUID written as eight, four, four, four, and twelve hex characters. It does not have to be version 4, and it does not have to be lowercase. Matching ignores case, but the plan copies the letters exactly as they appear in the filename, so an uppercase id stays uppercase.

The original file is named `<guid>-original` plus its extension. An existing file whose name already ends in `-original` keeps that role. Otherwise the oldest file, by its modified time, is the original, unless that file is already an `-edited` name for this GUID. Every other unsorted file is an edit: `<guid>-edited-YYYY-MM-DD-HH-mm-SS`, using that file's modified time in local time. Two new edits saved in the same second move that timestamp forward one second, then another. The extension keeps the case it already has, such as `.JPG`.

A name that already has this GUID and an `-original` or `-edited` suffix is already sorted. It keeps that name and gets no row. A bare `<guid>.ext` is not sorted yet: it becomes `-original` when it is the original, and `-edited-<timestamp>` otherwise. A new name must not match a name that is staying, a name already on disk, or another planned name.

A group of one photo is left out of the plan. If a group already contains one GUID, that GUID is reused. A new name that is already taken skips that group with a warning instead of inventing a second name.

## 2026-12-09 — Apply the plan, and keep an undo

`apply-renames` changes names only. The bytes of each file stay the same. `undo-renames` puts those names back.

The whole plan is checked before the first rename. If a source file is missing, a destination already exists and is not itself moving in this plan, or the destination's folder does not exist, nothing is renamed and the undo file is not created. A row whose two paths are the same is skipped. An undo file that is already there is left untouched, and nothing is renamed.

A chain, where A moves to B and B moves to C, is renamed from the free end, so each step lands on a name that is already clear. A swap, where two files trade names, parks one file under a temporary name in the same folder, then finishes both moves. That temporary name is not a row in the undo file. The undo file is created and flushed before the first rename. Each finished planned rename is appended as the reverse pair and flushed, so a crash leaves an undo file for the renames that reached their final names. A rename that fails after that says which move failed and points at the undo file. Failing to create the undo file is a different error, and it names that file. `undo-renames` reads that file and uses the same checks.

## 2026-12-09 — The folder travels with the CSV

`group` scans a folder, then `rename-plan`, `apply-renames`, and `undo-renames` each asked for that folder again. The groups CSV now has a `folder` column, the absolute path that was scanned, on every row. `rename-plan` copies it into the plan CSV, and `apply-renames` copies it into the undo CSV. Each later command reads the column back, so `--folder` is optional. Passing `--folder` overrides the stored path. An older CSV that has no `folder` column still works when `--folder` is passed. If the column is missing and `--folder` is not, the command stops and names the CSV. Nothing is renamed in that case.

## 2026-12-09 — Output names include the time

`group --output`, `rename-plan --output`, and `apply-renames --undo` used to be required, and the usual names were `groups.csv`, `plan.csv`, and `undo.csv`. Running the command again wrote over the previous file, including an undo file that was the only record of a rename. Those three options are now optional. When one is left out, the command writes `<kind>-YYYY-MM-DD-HH-mm-SS.csv` in the current directory, using the local time, and prints that path. `kind` is `groups`, `plan`, or `undo`. A path that is passed in is used exactly as given.

## 2026-12-09 — Move renamed photos into GUID folders

Jason keeps photos in sixteen folders named `0` through `9` and `a` through `f`, one for the first character of the GUID. `apply-renames --move-to ROOT` renames each planned file and moves it to `ROOT/<that character>/<new name>`. The character is written in lowercase, and the folder is created when it is missing. A file that already sits in that folder is only renamed. Photos that are not in the plan stay where they are. Without `--move-to`, files are still renamed inside the folder they are in.

Every destination is checked before the first rename. If a destination file is already there, or two files would land on the same path, nothing changes. The undo file records where each file went and the original path it came from, so `undo-renames` can put it back in the original folder with its original name. An undo file from a rename that did not move still uses paths relative to one folder.

## 2026-12-09 — Real suffixes still carry the GUID

A GUID is the UUID at the start of the filename. A suffix after it, such as `-orig` or `-edit-px`, does not hide the id. The letters are copied as written. A new id is generated only when no file in the group has one.

The original is the file whose suffix after that GUID is `-orig` or `-original`, in any case, even when an edit is older. A name that merely ends in `-original` and has no GUID is still treated as the original. When nothing is marked, the oldest file is the original, and an existing `-edited` name is not chosen for that role.

A marked original is written as `<guid>-original` plus the extension it already has. Every other unsorted file, including `-edit-px`, `-edit-px-01`, and a bare `<guid>.ext`, is `<guid>-edited-YYYY-MM-DD-HH-mm-SS`. Two of those saved in the same second move that timestamp forward one second, then another. A file that is already exactly `<guid>-original` or `<guid>-edited...` keeps that name.

## 2026-12-09 — One GUID when a group already has several

The same picture is sometimes saved under more than one GUID. `rename-plan` used to skip that group. It now picks one GUID and renames the rest to it. A file already named `<guid>-original` supplies the GUID, so files that are already sorted keep their names. If several files are `-original` under different GUIDs, the oldest of those wins. Otherwise the GUID is the one on the oldest file, the same oldest used to choose the original. Other files follow the usual original and edited names, and a file that is already named correctly is left out of the plan.

## 2026-12-09 — One command sorts a folder

Jason was running `group`, then `rename-plan`, then `apply-renames`. `sort FOLDER` runs those three in that order and prints the same three summary lines. It writes the same timestamped groups, plan, and undo files in the current directory. `--move-to ROOT` is passed to the rename step, and `--threshold N` is passed to grouping. If the plan has nothing to rename, or a safety check fails, `sort` stops and does not rename anything. `undo-renames` on the undo file puts every file back.

## 2026-12-09 — A taken edited name moves forward one second

`sort --move-to ROOT` puts each renamed file in `ROOT/<first GUID character>/`. The plan used to look for a clash only in the folder the file already lived in. A name that was free there could still be taken at the real destination, which is common when that folder is inside the folder being scanned and an earlier run already put a file there. Apply then refused the whole plan.

The plan checks the folder the file will land in. With `--move-to`, that is `ROOT/<character>/<name>`. Without it, that is the file's own folder. If an edited name is already on disk there, or already used by another file in this plan, the timestamp in the name moves forward one second and is tried again until it is free. `...-edited-2026-12-02-10-55-04.jpg` becomes `...-edited-2026-12-02-10-55-05.jpg`. The same step replaces the old `-2` and `-3` suffixes for copies that share a modified time in one folder. Only the name changes. The file's modified time stays the same. Apply still refuses a plan that would overwrite a file.

## 2026-12-09 — A correct filename still moves when the folder is wrong

`sort FOLDER --move-to ROOT` used to skip a file whose planned name already matched its current name. The file never got a plan row, so it stayed in the folder it was already in, even when that folder was not `ROOT/<first GUID character>/`. Jason found leftover files in `ToonMe/added-at-start/by-guid/0` after a sort.

A matching filename is not enough to skip the move. The file is left out of the plan only when its full path is already the final destination. With `--move-to`, that destination is `ROOT/<character>/<name>`. If the file is somewhere else, the plan keeps the same filename and apply moves it. A file that is already there produces no row, so running sort again plans nothing. Without `--move-to`, a matching filename still means the file stays put. A group of one photo is still not renamed.

The collision check treats a file that is moving as leaving its current path, so the file does not count as blocking its own slot. The destination is claimed, so a later file does not take the same slot. An edited name that would land on a claimed slot still moves its timestamp forward one second.

## 2026-12-09 — Several folders share one parent in the CSV

`group` and `sort` take one or more folders and fingerprint every photo in them together, so a look-alike in one folder matches a photo in another. Jason will often pass the library itself: `sort ~/new-photos ROOT --move-to ROOT`. A new photo that matches a photo already in `ROOT/<character>/` joins that group. An existing `<guid>-original` supplies the GUID, the same rule used when a group already has a sorted name. The new photo moves into `ROOT/<character>/` as `<guid>-edited-<stamp>`. A file that is already at that full path stays out of the plan, so running the same sort again renames nothing.

The groups and plan CSVs still have one `folder` column, and every path in the file is still relative to it. That folder is the common parent of the folders that were passed. With one folder, the common parent is the folder itself, so a one-folder run and an older CSV stay the same. A photo that sits in two of the folders, because one folder is inside the other, is listed once. When the groups file has no photos, `rename-plan` writes an empty plan and does not ask for a folder. That is the second sort after every matching photo has already moved out.

## 2026-12-09 — A rename across drives copies, then deletes

`sort` into a GUID library on another volume failed with `[Errno 18] Cross-device link`. `os.rename` cannot move a file from one drive to another, so apply stopped and undo would have had the same limit on the way back.

A move still tries `os.rename` first, which is what happens on one drive. When that raises `EXDEV`, the file is copied with `shutil.copy2`, which keeps the modified time, onto a temporary name in the destination folder. That temporary file is renamed into place, and only then is the source deleted. If the source cannot be deleted, the destination copy is removed and the move is not recorded, so the photo is not left in both places. Apply and undo both use this path. If the copy stops halfway, the temporary file is removed and the source stays, so the destination is never a partial photo. An existing destination is still never replaced. A later sort moves whatever is not already in its final place, and the sort after that plans nothing.

## 2026-12-09 — A JPEG missing its last bytes is still a photo

Some real JPEGs are a few bytes short at the end. Pillow raises `OSError: image file is truncated`, and `FingerprintImage` turned that into `ValueError`, so `sort` printed `Skipping, not an image`. macOS Preview opens the same files.

While a file is hashed, Pillow is allowed to load a truncated image. The previous value of that setting is put back afterward, including when the hash fails, so other Pillow use in the same process is unchanged. A file that is not an image still raises `ValueError` and is skipped.

## 2026-12-09 — A JPEG without its end marker is listed, then repaired

A JPEG is supposed to end with the two bytes `FF D9`. Some files are missing them. Fingerprinting can still read those files, so the check does not ask Pillow. It reads the last two bytes.

`sort` and `group` write `needs-repair-<timestamp>.csv` when a photo that was fingerprinted does not end that way, using the same timestamp as the groups file. A file skipped as not an image is not listed. The paths are relative to the same folder the groups CSV stores, and that folder is saved in the file the same way. The command prints how many files need repair and the `repair` command to run. When every JPEG already ends correctly, it prints nothing extra and writes no repair file.

`repair` appends `FF D9` to each listed file that does not already end with it. A file that already ends correctly is left unchanged, so running the command again changes nothing. The original modified time is restored after the append, because an edited name is taken from that time. A missing file is reported on one line and skipped.

## 2026-12-09 — A borderline phash is checked against two more hashes

A phash distance of 8 can be a real match or a false one. One false match was phash 8, dhash 18, and ahash 15. A true duplicate of the same original was 0, 0, and 0.

The borderline band is the top two distances at whatever threshold is in use (`BORDERLINE_WIDTH` is 2): `threshold - 1` through `threshold`. With the default threshold of 8, that is still 7 and 8, so distance 6 or less matches on phash alone. A borderline pair also compares `imagehash.dhash` and `imagehash.average_hash`, and matches only when the average of the three distances is under the threshold. Above the threshold is not a match. The other two hashes are read only for a photo in a borderline pair, each file at most once per run. The groups CSV is unchanged. `compare` still reports the phash distance against the threshold.

## 2026-12-09 — Fingerprints are remembered between runs

Grouping the same folder again was decoding every photo, even when nothing had changed. The hashes are stored in a SQLite file, `fingerprints.sqlite`, under the user cache directory: `~/Library/Caches/image-fingerprint` on macOS, and `$XDG_CACHE_HOME/image-fingerprint` or `~/.cache/image-fingerprint` elsewhere. `IMAGE_FINGERPRINT_CACHE` overrides that path.

A row is a hit only when the absolute path, the size, and the modified time in nanoseconds all match. A miss or a mismatch recomputes the hash and updates that row. phash is stored when a photo is fingerprinted. dhash and ahash are stored when a borderline pair needs them. A move keeps the same row and only changes the path, because a move keeps the size and the modified time. The database is opened once for the run. Rows are committed every 500 stores, and again when the run finishes. A missing cache is created. A corrupt one is deleted and created again, and the run continues.

## 2026-12-10 — Fingerprinting shows a progress line

Grouping or sorting tens of thousands of photos can sit at a blank terminal for a long time. While those photos are fingerprinted, a single line on stderr shows how many are done, how many there are, and how many phashes came from the cache: `Fingerprinting 1,234 of 50,000 (980 from cache)`. The line starts with a carriage return so it overwrites itself, and a newline is written when fingerprinting finishes.

The line is written only when stderr is a terminal. A pipe, a log, or a test capture stays empty. The stream can be replaced in tests. Redraws wait at least a tenth of a second, and the last photo is always drawn, so a huge folder does not spend its time writing to the terminal. A "Skipping, not an image" warning clears that line first, prints on its own line, and then the progress line is drawn again. The cache count comes from the phash lookup itself: a stored phash is a hit, and a recomputed one is not.

## 2026-12-10 — Overlaps reads the cache and does not rename

Jason wants to see which folders share likely-duplicate photos before he chooses what to sort. `overlaps` only reads the fingerprint cache. It does not decode a photo, and it does not rename, move, or write a photo file. A cached path that is no longer on disk is skipped. Photos in the same parent folder are not counted.

Comparing every cached photo with every other one does not scale. About 50,000 photos is roughly 1.25 billion pairs, and that is what `group` does inside one folder. `overlaps` instead splits each 64-bit phash into one more band than the threshold (9 bands at the default of 8). Two hashes within the threshold must share at least one identical band, so each photo is compared only with the photos in those bands. Each phash is parsed to an integer once. A candidate is dropped with a bit count before the borderline check, and that check reuses one comparison object for the whole run. The same borderline rule as `group` is then applied. dhash and ahash are used only when both photos already have them in the cache. Missing extra hashes are not computed, and that borderline pair is left out.

## 2026-12-10 — Checking JPEG end markers shows a progress line

After the photos are fingerprinted, `group` reads the last two bytes of each one. `sort` does the same check, because it calls `group`. On a large folder that read sat at a blank terminal. It now writes one line to stderr: `Verifying file integrity 1,234 of 17,906`.

That line is drawn by `CountProgress`, the same presenter fingerprinting uses. The caller passes `label` and `cached`. Neither has a default. Fingerprinting passes `Fingerprinting` and the cache count, so its line stays `Fingerprinting 1,234 of 50,000 (980 from cache)`. The integrity check passes `cached=None`, so the parenthetical is left off. Each file is read by `NeedsEndMarkerRepair`, which is true when the file is shorter than two bytes or does not end with `FF D9`. An unreadable file raises `OSError`. The integrity check catches that and leaves the file off the repair list, because appending a marker cannot fix it. The line is written only on a terminal, redraws wait a tenth of a second, the last file is always shown, and the line ends with a newline. The repair list is unchanged: a short JPEG is still written to `needs-repair-<timestamp>.csv`, and a folder that is already fine still prints nothing extra.

## 2026-12-10 — A duplicate report is one HTML page

Jason does not want to open CSVs to check which photos match across folders. `duplicate-report` reads the same cache as `overlaps` and writes one HTML file. Each folder pair is a section, most matches first, with the same heading as the overlaps line. Each match is two pictures side by side. The browser opens the original files through a `file://` link. Nothing is copied, decoded, renamed, or moved. The page is written only when there is at least one pair. Otherwise the command prints `No likely duplicates across folders.` and leaves no file. The default name is `duplicate-report-<timestamp>.html` in the current directory. One ranking groups those pairs by folder and sorts them. `overlaps` prints that ranking, and `duplicate-report` renders it in the same order.

## 2026-12-10 — Forget removes cached fingerprints for one folder

Jason scans his folders, then uses `duplicate-report` to decide which ones he still wants in later reports. `forget PATH` deletes the cache rows for that folder and leaves every photo file where it is. The path is expanded (`~`) and resolved to an absolute path, the same way a stored fingerprint path is saved, so `./memes` and `~/x` match even when that folder is already gone.

A row is removed when its path is exactly that folder, or when it continues with `/` after that folder. The check is `substr(path, 1, ?) = ?` with the length and the prefix passed as parameters. `memes` does not match `memes2`. A `_` or `%` in the name stays a literal character. The delete is committed. Running the command again is safe and prints `Nothing cached under <path>.`

## 2026-12-10 — Prune drops cache rows whose files are gone

Jason wants a later duplicate report to skip photos he already deleted, and to keep every photo that is still on disk. `prune FOLDER` removes a cached row only when that file is no longer there. Running it again is safe and prints `Nothing to prune under <path>.`

The folder is expanded and resolved once, the same way a stored path is saved. If that folder is not on disk, nothing is deleted. An external drive that is not mounted must not wipe the cache for it. The command prints `Folder not found: <path>. Nothing pruned.` and exits 1.

The rows under the folder use the same prefix rule as `forget`. That rule lives once, in `FolderPrefix`: the path equals the folder, or `substr` matches `folder + '/'`, with the length and the prefix passed as parameters. `memes` does not match `memes2`.

Each missing path is deleted with its own `DELETE ... WHERE path = ?`, and those deletes share one commit. A folder of tens of thousands of missing files stays under SQLite's variable limit. The count is how many rows `total_changes` grew by. The prefix read lives in `CachedPathsUnder`. Deleting those missing paths lives in `DeleteCachedPaths`. `forget`'s delete moved to `ForgetCachedFolder` so `fingerprint_cache.py` stays the open cache and does not grow past 150 lines. Each of those classes asks the open cache for its connection.

## 2026-12-10 — Grouping compares candidate pairs only

Jason grouped 35,145 photos. After fingerprinting, the command sat at full CPU with nothing new on the screen. It compared every photo with every later photo, about 617 million pairs, and built a new comparison for each pair.

Grouping now uses the same `PhashIndex` as `overlaps`. The index splits a 64-bit phash into one more band than the threshold: 9 bands at the default of 8. Two hashes that differ in at most that many bits cannot differ in every band, so they share one band and the earlier photo comes back as a candidate. That is the pigeonhole principle, and it is why a pair within the threshold is not missed. The index cannot make more than 64 bands. A threshold of 64 would need 65, so a pair that differs in every bit would be missed. Every threshold from 0 through 63, including the default, is covered.

A candidate whose full distance is above the threshold is dropped before the match decision. The pairs that remain use the same `MatchPhotos` rule as before, including the borderline dhash and ahash check. `CompareFingerprints` and `DecideBorderline` are created once for the whole run. `PhotoGroups` is the union-find that builds the same groups as comparing every pair. `FingerprintBits` is the one place a hex fingerprint becomes an integer, for both grouping and compare. While that runs, stderr shows `Grouping 1,234 of 35,145` on a terminal, with the same timing rules as the fingerprinting line.

## 2026-12-10 — GUID folders share one depth

Jason's library has about 14,000 photos. One folder per first GUID character puts about 800 files in a folder.

`sort --move-to ROOT`, `rename-plan --move-to`, and `apply-renames --move-to` put every moved photo at the same depth, the way git stores objects. Each level adds one more character of the GUID, in lowercase. Depth 1 is `ROOT/f/`. Depth 2 is `ROOT/f/f1/`. Depth 3 is `ROOT/f/f1/f1b/`. A file named `f1bd5a37-5273-4678-8829-1f6be7905a78-original` at depth 2 lands in `ROOT/f/f1/`.

The depth is the smallest d, starting at 1, where the number of photos that will be under ROOT, divided by 16 to the power d, is at most `--per-folder`. Those photos are the GUID-named JPEGs already under ROOT, plus every photo in this run that belongs to a group of two or more and is not already one of those. The default limit is 100, so depth 1 holds up to 1,600 photos, depth 2 up to 25,600, and depth 3 up to 409,600. `GuidFolderDepth` is that rule. It is not a table of sizes.

The plan checks names in the folder the file will actually land in. A taken edited name still moves forward one second. Apply still refuses to overwrite a file. The plan records the depth, and apply uses that recorded depth, so the folders match the ones the plan checked. A file whose full path is already the destination stays out of the plan. Running the same sort again moves nothing. A group of one photo is still not renamed.

## 2026-12-11 — Photos already in the library move to the shared depth

The depth rule left Jason's existing library at `ROOT/<first character>/`. Those photos are often one of a kind, so the rename plan never listed them, and the crowded folders stayed crowded.

`rename-plan --move-to ROOT` and `sort --move-to ROOT` now walk `ROOT` after the grouping plan. Each GUID-named JPEG whose folder is not the depth folder gets a plan row. The filename stays the same. Apply moves it, and the undo CSV records the old location, so `undo-renames` puts it back. A file already in that folder adds no row. A file the grouping step already planned is not listed again. Running the same sort after that moves nothing.

The plan stores that move as a path relative to the folder being sorted. Sorting an inbox while the library sits beside it writes a path that steps up out of the inbox. Apply follows that path, and undo puts the inbox photos and the library photos back.

If the destination name is already taken, by a file on disk or by another row in this plan, that one file is skipped. Stderr says `Skipping <path>: destination already used`. The rest of the plan still runs. Apply still refuses to overwrite a file that did get a row.

## 2026-12-11 — A map of the design patterns in this code

The folders already say what role each file plays. A reader still had to open the tree to learn which of those roles this project uses.

`docs/design-patterns.md` is that list. Each entry says what the role is for here, and names one to three files that play it. A role is listed only when the code has it. `docs/features.md` links to the page.

## 2026-12-12 — A release sync does not publish another pre-release

Copying the weekly release merge from `main` back onto `develop` keeps the subject `Merge pull request #36 from jagreschler/develop`. The tag job read 36 from that subject and compared it with version 0.35.0. The job failed. The same reading can publish a stray pre-release.

A pre-release is published only when a feature pull request is merged into `develop`. The number comes from that merge event, and the tag is placed on the merge commit. A push that only brings `main` and `develop` back together does nothing. A commit that already has a version tag is left alone. Merging `develop` into `main` still promotes that version to the full release.

## 2026-12-17 — A 0-byte file is reported on its own

A folder scan used to treat a 0-byte JPEG like any other file that is not a picture. `group` printed `Skipping, not an image` for it. An empty file is not a broken picture, and appending a JPEG end marker cannot fix it, so it does not belong in the repair CSV.

`group`, `sort`, and `rename-plan` walk the folders they are given. `sort` also walks `--move-to` when that library is a different folder. Each of those roots is checked for files whose size is 0. A 0-byte file is left out of fingerprinting, grouping, and the repair list. A non-empty file that is not a picture is still `Skipping, not an image`.

When a scanned root has an empty file, the command prints how many it found, then one ready-to-run line: `find <root> -size 0 -print -delete`. The path is quoted, so a folder name with a space is safe to paste. `--delete-empty` deletes those 0-byte files instead, prints how many were deleted in that root, and does not print the `find` line. A file with any bytes is left in place. Running the command again when no empty files remain changes nothing and prints nothing about them.

`overlaps` and `duplicate-report` read saved fingerprints. Empty files are reported by the commands that walk a folder: `group`, `sort`, and `rename-plan`.

## 2026-12-18 — Repair reports a file it cannot read

`repair` asked whether a listed file needed `FF D9`. When the file could not be opened, that check answered no, and `repair` counted the file as already fine. A permission error looked the same as a file that already ended correctly.

`NeedsEndMarkerRepair` now lets `OSError` through. `repair` catches it for that one path, prints `Can't read: <path>` on stderr, and records the path as unreadable. The other files in the CSV are still repaired. The summary stays `Repaired X files, Y already fine` when every listed file could be read. When one could not, it adds `, Z unreadable`. A missing file is still `Missing file: <path>`, and it stays on the missing list.

`group` and `sort` still leave an unreadable file off the repair list. `VerifyFileIntegrity` catches the same `OSError` and moves on.
