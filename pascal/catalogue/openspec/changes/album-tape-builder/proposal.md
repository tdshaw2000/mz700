# Proposal

## Why

The catalogue can now save and load its albums on tape (`W`/`R`), but every album still has to be typed in on the MZ-700. The owner wants to name albums to Claude one at a time. Claude finds each album's details and builds the list up in a file. Once the owner has seen and agreed the whole list, a host-side tool turns it into a tape image that the catalogue's existing `R` loads.

## What Changes

- **An albums file format:** plain text that can be edited in vi. Each album is a block of tagged lines (`NAME`, `ARTIST`, `YEAR`, an optional `SOURCE`, then one `TRACK` line per track), with a blank line between albums and `#` comment lines. The file holds exactly what goes on tape, already fitted to the MZ-700.
- **A builder, `python3 -m tools.albums2mzf <file> [--check] [--name NAME] [--copy-to DIR]`:**
  - **Limits:** read from `catalogue.pas`'s `CONST` block, so the tool can't drift from the program.
  - **Validation:** strict. It rejects anything out of range and names the file, line, album and field. It never cuts or changes the data.
  - **`--check`:** validates and reports the space used, without writing a tape:
    - the last album's size
    - the album count against 200
    - the pool used and free, against 14500 bytes
    - a forecast of how many more albums would fit at the average size so far
  - **Overflow:** if the albums don't fit, it refuses and says how many do.
  - **Without `--check`:** it writes `pascal/catalogue/build/<NAME>.mzf`, laid out exactly as `W` saves. The header's load address is computed from the limits (`C438` today). `--copy-to` also copies the file into the emulator folder.
- **A session procedure,** written down so any later session follows it:
  - **Gather:** the owner names an album. Claude researches it, asking the owner only when the edition, artist or year is ambiguous. Claude shows the fitted entry, appends it once the owner agrees, then runs `--check`.
  - **Confirm:** the whole list is shown as `L` would show it, with every shortened title and the space totals.
  - **Build:** once the owner agrees the list, Claude builds the tape and hands over the load steps.
  - **Defaults:** the original release year, the standard edition, and a MusicBrainz ID per album.
  - **Fitting:** text is uppercase, with no accents, and each field is 32 characters or fewer. Every title Claude shortens is marked with a `# was:` comment.
- **Committed album files:** a sample file and a character-set check file. Real collections are working files kept outside the repo.

**Out of scope:**
- A decoder from `.tmz` to an albums file. The tests use the owner's save as a byte-level reference instead.
- Splitting a large collection across several tapes automatically. One tape per run. Claude splits the list by hand if asked.
- Any change to `catalogue.pas` or to the catalogue's behaviour. `R` already loads these tapes.
- Automating the research in code, for example calling the MusicBrainz API from Python. Research stays a conversation.
- A project skill for the session procedure. It starts as a document and can become a skill once it has settled.
- Fitting rules inside the builder, such as uppercasing, folding accents or cutting at 32. The builder only checks.
- Copying 4T's exact name-field padding. Whether the difference matters is **unverified**, and the manual test settles it.

## Capabilities

### New Capabilities

- `album-tape-builder`: the albums file format, the builder's checks, the space report, and the tape image it writes for the catalogue's `R`.

### Modified Capabilities

None. The catalogue's requirements don't change.

## Impact

- **New code, with full TDD and tests in `tools/tests/`:**
  - `tools/albums2mzf.py`, the command line
  - `tools/album_file.py`, the parser
  - `tools/catalogue_tape.py`, the limits, layout and body
- **Reused:** `tools/mzf.py` (`build_record`) and `tools/tests/tape_fixture.py`.
- **New fixture:** the owner's `cat_test_002.tmz` (Abbey Road and The Dark Side of the Moon, saved by `W`), copied unmodified into `tools/tests/fixtures/`.
- **New docs and data:**
  - `pascal/catalogue/albums.md`, covering the format, the tool and the session procedure
  - `pascal/catalogue/albums/sample.albums` and `pascal/catalogue/albums/charset.albums`
  - a "Loading a built tape" section in `catalogue.md`
  - a pointer in `pascal/CLAUDE.md`, so new sessions find the procedure
- **Coupling:** the builder reads `catalogue.pas`'s `CONST`s and assumes the five saved variables keep their declaration order, as "Tape layout" in `catalogue.md` already requires. A change to that order would now break the builder as well as old tapes, and the builder's tests would show it.
