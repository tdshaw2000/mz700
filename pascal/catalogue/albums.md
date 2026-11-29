# Albums files

An albums file is a plain-text list of albums, kept on the host. `tools.albums2mzf` turns it into a tape image for the catalogue's `R` command, so a collection doesn't have to be typed in on the MZ-700. **Whether `R` loads it is unverified** until the manual test in `catalogue.md` has been run (see below). The behaviour is specified in `openspec/changes/album-tape-builder/specs/album-tape-builder/spec.md`.

## File format

The file is UTF-8 text, edited in vi. It holds one block per album, with one or more blank lines between blocks. A line of spaces counts as blank.

Each block is a set of key lines, always in this order:

| Key | How many | Value |
|---|---|---|
| `NAME` | exactly 1 | the album's name |
| `ARTIST` | exactly 1 | the artist |
| `YEAR` | exactly 1 | the year, 4 digits |
| `SOURCE` | 0 or 1 | where the details came from, such as a MusicBrainz link. It isn't written to the tape. |
| `TRACK` | 0 to 40 | one track title, in track order |

- **A key line** is the key in uppercase at the start of the line, one or more spaces, then the value. Trailing spaces aren't part of the value. A key with no value (just `TRACK`) is read as an empty value, which the builder then rejects.
- **A comment** is a line whose first character is `#`. Comments can go anywhere, including between keys, and are ignored. A `#` anywhere else is part of the value.
- **Values go on tape exactly as written.** The builder never changes them. `NAME`, `ARTIST` and `TRACK` values must be 1 to 32 characters, each with a code from 32 to 95: the space, digits, uppercase letters and the ASCII symbols in that range. So there are no lowercase letters and no accents.

The limits (32 characters, 40 tracks, 4 year digits, 200 albums, a 14500-byte pool and the character range) are read from `catalogue.pas`'s `CONST` block each time the builder runs, so they follow the program.

Example, with a shortened title marked by a `# was:` comment:

```
# Example albums file
NAME ABBEY ROAD
ARTIST THE BEATLES
YEAR 1969
TRACK COME TOGETHER
TRACK SOMETHING

# was: Sgt. Pepper's Lonely Hearts Club Band
NAME SGT PEPPER'S LONELY HEARTS CLUB
ARTIST THE BEATLES
YEAR 1967
SOURCE https://musicbrainz.org/release-group/9f7a4c28-8fa2-3113-929c-c47a9f7982c3
# was: Sgt. Pepper's Lonely Hearts Club Band
TRACK SGT PEPPER'S LONELY HEARTS CLUB
# was: With a Little Help From My Friends
TRACK A LITTLE HELP FROM MY FRIENDS
```

**Grammar errors** stop the check at the first one, giving its line:

- an unknown key, such as `LABEL`, or a key in lowercase
- a key out of order, such as `YEAR` before `ARTIST`
- a duplicate `NAME`, `ARTIST`, `YEAR` or `SOURCE`
- a missing `NAME`, `ARTIST` or `YEAR`, reported at the block's `NAME` line (or its first line, if `NAME` is the one missing)
- a `NAME` straight after another album's lines, with no blank line between them

## Building a tape

Run the builder from the repo root. It reads the albums file and the limits in `catalogue.pas`, checks every album, then prints a four-line space report. Check a file without writing anything:

```
python3 -m tools.albums2mzf pascal/catalogue/albums/sample.albums --check
```

```
last album: 2 THE DARK SIDE OF THE MOON, 38 bytes
albums: 2 of 200
pool: 86 of 14500 bytes used, 14414 free
forecast: room for about 198 more albums (average 43 bytes)
```

- **The last album** is the newest one, with its number and its size in the pool. An album takes 1 byte for its track count, plus each name, artist and track's length + 1.
- **The forecast** is the free bytes divided by the average album size so far, capped at the albums left before 200. Later albums may be bigger or smaller, so it's only a guide.

Build the tape and copy it to the emulator folder:

```
python3 -m tools.albums2mzf pascal/catalogue/albums/sample.albums --copy-to <emulator folder>
```

- **The output** is always `pascal/catalogue/build/<NAME>.mzf`, whichever folder the albums file is in. `build/` is gitignored. The file is written only once every album has passed, and the builder prints the same report, then `wrote <path>`.
- **`--name NAME`** sets the tape name, which `R` will ask for. The default is the catalogue's `MUSICCAT`. A name is 1 to 8 characters, each an uppercase letter or a digit. For example, `--name ROCK` writes `ROCK.mzf`, and at `R` you would type `ROCK`.
- **`--copy-to DIR`** also copies the file into `DIR`, which must already exist. It's checked before anything is written.
- **`--check`** never writes or changes a file, even with `--name` or `--copy-to`.

The tape is laid out as `W` saves a catalogue, and its body matches a `W` save byte for byte (apart from unused slots, which are zero). If `R` loads it, it replaces every album in memory, as with any saved catalogue.

**Unverified:** that `R` loads a built tape at all. Two things differ from a real `W` save and haven't been tried in the emulator:

- **The name field** is padded with `0D` bytes, where 4T's saves hold one or two `00` bytes among them. The monitor probably stops comparing at the first `0D`, but that hasn't been seen.
- **The file format:** the builder writes an `.mzf`. mz800emu has only been seen serving an `.mzf` to 4T's `G`, not to a running program's `TIN`.

If `Found` never appears, or the load hangs or ends in `BAD TAPE`, suspect one of these first (design risks in `openspec/changes/album-tape-builder/design.md`).

### Errors

Every error exits with status 1 and writes nothing.

- **A grammar error** stops at the first one: `<file>:<line>: <problem>`, for example `mine.albums:2: YEAR must come after ARTIST`. See "File format" above.
- **Limit errors** are all listed, in file order, as `<file>:<line>: album <n> (<NAME>): <problem>`:
  - `NAME is 33 characters; the limit is 32`, or the same for `ARTIST` or `TRACK n`. Shorten the value.
  - `TRACK n is empty`: a bare `TRACK` line.
  - `NAME has the character 'b' (code 98), outside the allowed range 32 to 95`: a lowercase letter, an accent, a tab or a symbol the catalogue can't hold. Write it in uppercase, without the accent.
  - `YEAR '69' must be exactly 4 digits`.
  - `41 tracks; the limit is 40`, on the album's `NAME` line.
  - `too many albums; the limit is 200`, on album 201's `NAME` line.
  - `needs 232 bytes but only 116 of the 14500-byte pool are free; albums 1 to 62 fit`, on the first album that doesn't fit. Every album counts towards the pool, even one with another error. Split the list into two files and build two tapes.
- **`<file>: the file has no albums`:** the file holds only comments and blank lines.
- **`albums2mzf: ...`** covers the rest:
  - a bad `--name`: `tape name 'COLLECTION' is longer than 8 characters`, or `may hold only uppercase letters and digits`, or `the tape name is empty`
  - a missing `--copy-to` folder
  - an albums file that can't be read, or isn't UTF-8 text
  - a `catalogue.pas` that can't be read, or that lacks one of the limits
