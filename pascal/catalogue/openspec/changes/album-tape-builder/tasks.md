# Tasks

This is host-side tooling, so it's under full TDD, with no waiver.

**How every code task runs:**
1. Write the failing tests first, against a stub that returns a deliberately wrong placeholder.
2. Run `python3 -m unittest discover -s tools/tests -t .` and show the red output, which must be clean assertion failures.
3. Then implement until it passes.

Test changes and production changes go in separate commits. Existing tests are never edited to make code pass. New untracked files are named before each `git add`.

## 1. Albums file grammar (`tools/album_file.py`)

- [x] 1.1 Write `tools/tests/test_album_file.py` against a stub `parse()` that returns `[]`. It covers:
  - one album with every key
  - blocks separated by one or more blank lines, and by lines of spaces only
  - `#` comment lines anywhere, including between keys
  - `SOURCE` present and absent
  - zero tracks, with tracks kept in order
  - several spaces between key and value, and trailing spaces dropped
  - a bare `TRACK` parsed as an empty value
  - each album carrying its `NAME` line number
  - errors, each naming the line: keys out of order, an unknown key, a duplicate key, a missing `NAME`/`ARTIST`/`YEAR`

  Verify: the run is red with assertion failures only, and every other test is still green.
- [x] 1.2 Implement `parse()` (design decisions 1–2). Verify: the full test run is green.
- [x] 1.3 Start `pascal/catalogue/albums.md` with its "File format" section, giving the grammar and a short example. Verify: the example parses, checked with a one-line `python3 -c` call to `parse()`.

## 2. Catalogue limits, checks and the tape body (`tools/catalogue_tape.py`)

- [x] 2.1 Copy the owner's `cat_test_002.tmz` unmodified from the emulator's data folder into `tools/tests/fixtures/`. Add `pascal/catalogue/albums/sample.albums` with its two albums (design decision 9). Verify: `cmp` against the original is silent, and the new files are named before `git add`.
- [x] 2.2 Write tests against stubs that return wrong placeholders, for the following. Verify: red with assertion failures only.
  - **Limits read from `catalogue.pas`:**
    - all nine values from the real file
    - the `CHR(95)` and `' '` forms
    - an error naming a missing constant
  - **The checks:** value length 1–32, the character range, 0–40 tracks, a 4-digit year, 1–200 albums, the pool fit including an exactly full pool, and the overflow message with "albums 1 to n−1 fit". Limit errors are collected and given in file order.
  - **The space report and forecast:**
    - the sample's exact four lines
    - the forecast capped by the album limit
    - the forecast limited by the pool
  - **The load address:** `C438` from today's limits.
  - **The body, against the fixture:**
    - the sample file is parsed and built
    - it matches the fixture's body byte for byte, except the unused year and start slots
    - the unused slots are zero
    - the header's type, size, load address and exec address match the fixture's
- [x] 2.3 Implement `read_limits`, `check`, the report, the load address and the body (design decisions 3, 4, 6, 7). Verify: the full test run is green.

## 3. Command line (`tools/albums2mzf.py`)

- [x] 3.1 Write `tools/tests/test_albums2mzf.py` against a stub `main()` that returns 0 and does nothing. Verify: red with assertion failures only. It covers:
  - `--check` on the sample: the report goes to stdout, exit status 0, and no file is written
  - a build: `pascal/catalogue/build/MUSICCAT.mzf` is written, and its bytes equal the record from group 2
  - `--name ROCK`
  - names rejected: `COLLECTION`, `rock`, `MY CAT`, and an empty name
  - `--copy-to` copies the file
  - a missing `--copy-to` folder: error, status 1, and no file written
  - an invalid file: `<file>:<line>:` errors on stderr, status 1, and no file written
  - `SOURCE` lines removed: the output is identical
  - `pascal/catalogue/albums/charset.albums` builds

  Tests that write files pass a temporary build folder to `main()`, so they never touch the real `build/` (design decision 8).
- [x] 3.2 Add `pascal/catalogue/albums/charset.albums` (design decision 9). Verify, with a `python3 -c` check on the parsed album:
  - the two `TRACK` values, joined, are exactly the characters for codes 33 to 95, in order
  - the `NAME` holds the space (code 32)
- [x] 3.3 Implement `main()` (design decision 8). Verify: the full test run is green, and `python3 -m tools.albums2mzf pascal/catalogue/albums/sample.albums --check` prints the spec's four lines.
- [x] 3.4 Add a "Building a tape" section to `albums.md`: the command, `--check`, `--name`, `--copy-to`, where the output goes, and what each error means. Verify: every command in it runs as written.

## 4. Session procedure and manual test

- [x] 4.1 Add a "Session procedure" section to `albums.md` (design decision 10):
  - the gather, confirm and build stages
  - the research defaults, and when to ask the owner
  - the fitting rules, the `# was:` comments and the safe characters
  - taking a failed album back out
  - the confirm stage's list layout
  - where working files live, without the owner's personal path

  Verify: each stage of the spec's report and confirm steps is covered.
- [x] 4.2 Add a line to `pascal/CLAUDE.md` pointing sessions at `catalogue/albums.md` for building catalogue tapes from an album list. Verify: the pointer resolves.
- [x] 4.3 Add a "Loading a built tape" section to `catalogue.md`, with one step per scenario of the spec's "Built tape loads in the catalogue" requirement:
  - **Load the sample:** build and copy `MUSICCAT`, mount it, `R` with ENTER, then the expected `Found MUSICCAT`, `Loading` and `LOADED 2 ALBUMS`, then `L` and `S` with `1`.
  - **Character set album:** build and load `CHARSET`, then `S` with `1`. Record any glyph that differs from the host's.
  - **If the load fails:** a "what to record" note covering `Found` not appearing, a hang, or `BAD TAPE`. Those point at the name padding or the `.mzf` format (design risks).

  Verify: there's one step per scenario, and each command in it runs on the host as written.

## 5. Record the results

- [ ] 5.1 After the owner's run, record in `pascal/CLAUDE.md` (under "Tape data"):
  - whether `TIN` accepted the `0D`-padded name and the `.mzf` format
  - any characters that show differently

  Update the safe set in `albums.md` to match. If the load failed, raise a follow-up change rather than fixing it here. Verify: each finding names the commit it was seen at.

## Workflow follow-up

- **PRs:** groups 1–3 can be one PR (the tool and its tests), and group 4 a second (the procedure and the manual test). The owner runs the manual test after the second merges. Group 5 goes in a third PR.
- **Leftover from #41:** the review nit queued from #41 (hedge `catalogue.md` step 7's "a later load would find any older copy first" as inferred) can go in group 4's PR as its own `docs:` commit, if the owner agrees.
- **After 5.1:** sync the spec delta into the main specs, which creates `openspec/specs/album-tape-builder/`, then archive the change.
- **After archiving:** update the catalogue backlog memory.
