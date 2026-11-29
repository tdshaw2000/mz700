# Design

## Context

See proposal.md for the motivation, and the `album-tape-builder` spec for what the tool must do.

**What the design relies on:**
- **The tape layout,** from "Tape layout" in `catalogue.md`: one block counted from `ALBUMCOUNT`, with the year array at +2, the start array at +402, `POOLUSED` at +802 and the pool at +804.
- **The owner's three `W` saves** in the emulator's data folder. Decoded on the host, they show:
  - **Header:** type `B0`, load address `C438`, exec `1200`, size 804 + `POOLUSED`, and a zeroed comment area.
  - **Name field:** the name, padded with `0D`, but with one or two `00` bytes around bytes 10–11 of the 17-byte field.
    - `cat_test_002.tmz` and `cat_test_001.tmz` have one `00`, at byte 11.
    - `cat_test_fullcat.tmz` has two, at bytes 10–11: `FULLCAT 0D 0D 00 00 0D...`.
    - These are probably whatever was left in RAM. That's **unverified**.
    - `tools/mzf.py` pads all 17 bytes with `0D`.
  - **Numbers:** little-endian words. `cat_test_002.tmz` holds years `1969, 1973` and starts `1, 49`.
  - **Unused year and start slots:** non-zero, because they hold whatever was in RAM.
- **What `cat_test_002.tmz` holds:** `ABBEY ROAD` / `THE BEATLES` / 1969, with `COME TOGETHER` and `SOMETHING`, then `THE DARK SIDE OF THE MOON` / `PINK FLOYD` / 1973, with no tracks. `POOLUSED` is 86.
- **Existing host code:**
  - `tools/mzf.py` builds an MZF record.
  - `tools/tests/tape_fixture.py` pulls the MZF record out of a `.tmz`.
  - `pas2mzf` sets the pattern for the command line: errors as `<file>: ...` on stderr, exit status 1, and `--copy-to`.

## Goals / Non-Goals

**Goals:**
- One module per job, each tested on its own: parsing the file, the catalogue's limits and layout, and the command line.
- No knowledge of the catalogue copied into the tool beyond what `catalogue.pas` can't say: the declaration order, the type byte and the exec address.
- Errors that say exactly where to fix the file.

**Non-Goals:**
- Reading `.tmz` files outside the tests.
- Any tolerance of bad input: no warnings, no partial builds, no automatic fixes.

## Decisions

**1. Three modules.**

```
 albums file --> album_file.parse() --> [Album(name, artist, year, tracks, line)]
                                                  |
 catalogue.pas --> catalogue_tape.read_limits() --+--> catalogue_tape.check()  --> SpaceReport
                                                  |                                 or errors
                                                  +--> catalogue_tape.body() --> mzf.build_record()
                                                                                       |
                                     albums2mzf (CLI): --check / --name / --copy-to <--+
```

- **`tools/album_file.py`:** parses the file into albums, each carrying the line number of its `NAME`. It checks the grammar only: keys, order, missing or duplicate keys, and blank-line separation.
- **`tools/catalogue_tape.py`:**
  - reads the limits from the `CONST` block
  - checks albums against them: text, tracks, year, count and pool
  - computes the space report and forecast
  - builds the body and the load address
- **`tools/albums2mzf.py`:** reads the arguments, prints the report or the errors, and writes and copies the file.
- **Why split the grammar from the limits:** the grammar never changes when the program's limits do. Testing them apart keeps each test about one rule.
- **Alternative: one module.** Rejected. It mixes three reasons to change.

**2. The file format.**
- **Lines:** a key line is `^(NAME|ARTIST|YEAR|SOURCE|TRACK)(?: +(.*?))? *$`. The value part is optional, so a bare key matches with an empty value. A line whose first character is `#` is a comment. A line that is empty, or only spaces, separates blocks.
- **Encoding:** the file is read as UTF-8, so a `# was:` comment can hold the real title with accents. Values are checked character by character against the catalogue's range, so any non-ASCII character in a value is rejected there.
- **Comments:** only whole-line comments exist. That way `#`, an allowed tape character (code 35), can still appear in a value.
- **Key order:** fixed (`NAME`, `ARTIST`, `YEAR`, `SOURCE`?, `TRACK`*). One order means one way to write each album, so diffs stay clean and the parser stays simple.
- **A bare key:** `TRACK` with no value is parsed as an empty value, so it reaches the length check and gets a clear "empty" error instead of "unknown key".

**3. The limits are read from `catalogue.pas`, not copied.**
- **What's matched:** in the `CONST` block (from `CONST` to `TYPE`), lines of the form `NAME=<integer>;`, `NAME='<char or string>';` and `NAME=CHR(<integer>);`.
- **What's needed:** the nine names in the spec. Any of them missing is an error.
- **The path:** found from the tool's own location (`<repo>/pascal/catalogue/catalogue.pas`), so the tool works from any working directory.
- **Alternative: copy the constants, with a test that compares them.** Rejected. It's the same parsing, plus a second copy that has to be kept in step.

**4. The load address is computed:**
- `ALBUMCOUNT` = 10000h − `POOLSIZE` − 2 − 2×`MAXALBUMS` − 2×`MAXALBUMS` − 2
- that's `C438` today
- **Why it holds:** it follows from the confirmed rule that globals are allocated down from `FFFF` in declaration order, and from the five variables' fixed order.
- **The test:** it pins the result to the fixture's `C438`. If `POOLSIZE` or `MAXALBUMS` changes, the computed address moves with it, and only the fixture test needs a new save.
- **Not covered:** a change to the variables' order or types. That breaks the layout, and `catalogue.md` already forbids it. The builder's docstring points at "Tape layout".

**5. The header goes through `mzf.build_record`,** with type `B0` and exec `1200`. Those two are named constants in `catalogue_tape.py`, because `catalogue.pas` can't state them.
- **The name field differs from 4T's** where 4T's saves hold `00` bytes (see Context). The fixture test leaves the name field out of the header comparison.
- **Why that's probably fine:** the monitor most likely stops comparing names at the first `0D`, so `TIN` should still match. That's **unverified**. The first manual load settles it.
- **If the load fails:** `mzf` gains an option to pad as 4T does. That's a small, separate change.

**6. Strict validation, with all errors reported in one run.**
- **Grammar errors** stop the parse at the first one, because what follows can't be trusted.
- **Limit errors** are collected for every album and reported together, in file order, as `<file>:<line>: album <n> (<NAME>): <problem>`.
- **Pool overflow** is reported once, at the first album that doesn't fit, with the bytes it needs and the bytes free, and with "albums 1 to n−1 fit".
  - **Every parsed album counts** towards the pool total, even one that failed another check.
  - **Overflow is listed with the other limit errors** in the same run.
  - **Why:** a value that's too long only makes its album bigger, so the overflow figures can only err on the side of caution. *(Judgment call, review of #42.)*
- **Why:** during a session, one run shows every problem in the newest album. It only matters when a file has been edited by hand.

**7. The space report and forecast:**
- **Average:** `POOLUSED // count`.
- **Forecast:** `min(free // average, MAXALBUMS − count)`.
- **Format:** the exact wording in the spec, in plain lowercase host text. It isn't screen output for the MZ-700.
- **When it's printed:** after `--check` succeeds, and after a build.

**8. The output goes in `pascal/catalogue/build/`,** whatever the input path, because real albums files live outside the repo.
- **Checking happens first:** the `.mzf` is only written after validation passes.
- **The copy folder is checked before anything is written,** as `pas2mzf` does with `--copy-to`.
- **The build folder is a parameter of `main()`,** whose default is `pascal/catalogue/build/`, found from the tool's own location. The command line always uses the default. Tests pass a temporary folder.
- **A name check:** `--name` must be 1 to `TAPENAMELENGTH` characters (8 today), each `A`–`Z` or `0`–`9`. The pattern is built from the limit that was read, not written as a fixed 8.
  - **No spaces:** 4T turns a space into `0D`, so a space would end the name, the case the tape spec leaves out of scope.
  - **No symbols:** keeping to letters and digits avoids questions about how the emulator's file names and the monitor handle other characters. It can be widened later.

**9. Fixtures and samples:**
- **The owner's save:** `cat_test_002.tmz` is copied unmodified into `tools/tests/fixtures/`. It's the only save the tests need.
  - **`cat_test_001.tmz` isn't added.** It's an empty catalogue, which the builder refuses.
  - **`cat_test_fullcat.tmz` isn't added either.** Its random albums can't be rewritten as an albums file without a decoder.
- **Committed album files:**
  - `pascal/catalogue/albums/sample.albums` holds the fixture's two albums, with `SOURCE` lines and an example comment.
  - The byte-level test builds the sample file itself, so the documentation's example can't go stale.
  - `pascal/catalogue/albums/charset.albums` holds one album, `CHARSET TEST` by `MZ700`, year `2026`. Its two tracks are the characters for codes 33–63 (31 characters) and 64–95 (32 characters). The space, code 32, is in the name. A test builds it too.

**10. The session procedure is a document,** in `pascal/catalogue/albums.md`, with a one-line pointer in `pascal/CLAUDE.md`:
- **Gather:** the owner names an album, and Claude researches it, through MusicBrainz first.
  - **Defaults:** the original release year and the standard edition's track list.
  - **When Claude asks:** only when the choice changes what goes on tape: the editions' track lists differ, two artists share the name, or the original year is unclear.
  - **Fitting:** uppercase, accents folded, the safe characters only, each field 32 characters or fewer, chosen with judgment rather than cut blindly. Each change gets a `# was:` comment line above the changed field.
  - **Then:** Claude shows the block and appends it once the owner agrees. It runs `--check` and passes the report on. On failure, Claude takes the block back out at once, so the file always stays buildable, and asks what to do.
- **Confirm:** when the owner says the list is complete, Claude shows the whole list in `L`'s layout (number, year, name, artist), every `# was:` change, and the final space report.
- **Build:** once the owner agrees the list, Claude runs the build with `--copy-to` the emulator folder, then gives the load steps: mount the file, `R`, the name.
- **Where the working file lives:** outside the repo, next to the owner's tape saves. The committed doc doesn't give the owner's personal path; Claude's memory holds it.
- **The safe characters:** letters, digits, the space and `' & - . , ( ) ! ? / :`, until the character set album has been seen in the emulator.
- **Alternative: a project skill.** Deferred. Whether skills in `catalogue/.claude/` are found from the other launch folders is **unverified**, and the steps should settle first.

## Risks / Trade-offs

- **[`TIN` rejects the `0D`-padded name]** → the manual test's first load shows it. *Mitigation:* add 4T-style padding to `mzf` (decision 5).
- **[mz800emu won't serve an `.mzf` to a runtime `TIN`]** It has only been seen to serve `G`. → The first load shows it. *Mitigation:* write a `.tmz` instead, using the layout `tape_fixture.py` already reads. *(Judgment call, review of #42: we write an `.mzf` now, and switch to `.tmz` only if that load fails.)*
- **[Some characters in 32–95 show as other glyphs]** → The character set album records them. *Mitigation:* the procedure's safe set. The builder's range follows `catalogue.pas`, so it doesn't change.
- **[`catalogue.pas` changes its layout]** → `catalogue.md` forbids reordering. A change to `POOLSIZE` or `MAXALBUMS` is followed automatically, except by the fixture test, which then needs a new save.
- **[Research gets an album wrong]** → Every album is shown before it's appended, and the whole list again before the build. The file can also be fixed by hand.
- **[The `CONST` parser is fragile]** → It matches only the simple forms the file uses, and fails loudly on a missing name. A test runs it against the real `catalogue.pas`.

## Migration Plan

Nothing to migrate. These are new files only, and `catalogue.pas` is unchanged. Rollback is deleting the new files.

## Open Questions

- Does `TIN` accept our name padding, and does mz800emu serve an `.mzf` to it? The first manual load answers both. A failure changes only the header writer or the output format, not the specs.
- Which of codes 32–95 show differently on the MZ-700? The character set album answers it. The answer changes only the safe set in `albums.md`.
