# Albums files

An albums file is a plain-text list of albums, kept on the host. `tools.albums2mzf` turns it into a tape image that the catalogue's `R` command loads (*Confirmed*, see below), so a collection doesn't have to be typed in on the MZ-700. The behaviour is specified in `openspec/specs/album-tape-builder/spec.md`, and its design in `openspec/changes/archive/2026-11-29-album-tape-builder/design.md`.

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
- a `NAME`, `ARTIST`, `YEAR` or `SOURCE` line repeated within one block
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

The tape is laid out as `W` saves a catalogue, and its body matches a `W` save byte for byte (apart from unused slots, which are zero). Loading it replaces every album in memory, as with any saved catalogue.

**`R` loads a built tape** (*Confirmed* at `1dd375e`, with the sample and the character set album). Two things differ from a real `W` save, and neither matters:

- **The name field** is padded with `0D` bytes, where 4T's saves hold one or two `00` bytes among them. `TIN` still found the name.
- **The file format:** the builder writes an `.mzf`, and mz800emu serves it to a running program's `TIN`, not only to 4T's `G`.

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

## Session procedure

How a Claude session builds a catalogue tape with the owner, one album at a time. Follow it as written.

### Where the working file lives

The owner's real albums file is a working file, kept **outside the repo**, next to their tape saves in the emulator folder (Claude's memory holds the path). Only `sample.albums` and `charset.albums` are committed. Start a new file with a `#` comment line naming the collection. If the owner names an existing file, carry on from its last album.

### 1. Gather

For each album the owner names:

1. **Check the working file for it** before researching. Search, ignoring case and accents, the `NAME` and `ARTIST` lines and the `# was:` comments, because fitting may have changed the stored name. If an album looks the same, show the owner the existing block and ask whether to add this one anyway. Two albums that look alike can both belong (different editions, for example), so a match is a question for the owner, never a reason to refuse. The builder doesn't look for duplicates, on purpose: it stays simple, and whoever provides the albums is responsible for them.
2. **Research it,** through MusicBrainz first (its release group, then the release with the standard track list).
   - **The year** is the original release year, not a reissue's.
   - **The track list** is the standard edition's: the original release's, without bonus tracks or a deluxe edition's extras.
   - **`SOURCE`** holds the MusicBrainz release-group link. Look it up; never make up an ID.
   - **Search the file's `SOURCE` lines for that link.** A match means the same release group is already there, so treat it as in step 1, unless the owner has already answered about that same existing block. A match with a different block is new, so ask again.
3. **During research, ask the owner only when the choice changes what goes on tape:**
   - the editions' track lists differ in a way that matters (for example, UK and US versions)
   - two artists share the name
   - the original year is unclear
   
   Otherwise take the defaults above, without asking.
4. **Fit the text to the MZ-700,** with judgment, not by cutting blindly:
   - Uppercase everything. Fold accents (`Ö` to `O`, `É` to `E`). Spell out or drop anything outside the safe characters below.
   - Keep each `NAME`, `ARTIST` and `TRACK` to 32 characters or fewer. Shorten by dropping a leading `THE`, a subtitle or a parenthesised part, or by abbreviating, so that the title stays recognisable. Don't just cut at 32.
   - For **every** value that differs from the real title in more than case, put a `# was: <real title>` comment line straight **above** the changed line. The comment is UTF-8, so it keeps the accents.
5. **Show the owner the fitted block,** with its `# was:` lines, and append it to the file only once they agree.
6. **Run `--check`** on the file and pass on the four report lines.
7. **If the check fails,** take the block back out at once, so the file always stays buildable. Tell the owner what failed and ask what to do: shorten something, drop tracks, or start a second file (and so a second tape) if the pool is full.

**The safe characters** are codes 32 to 93: the space, the digits, the letters `A`–`Z` and the symbols ``!"#$%&'()*+,-./:;<=>?@[\]``. The builder accepts codes 94 and 95 as well, but they show differently on the MZ-700, so don't use them: `^` shows as `↑` and `_` as `←`. The apostrophe shows slanted, like `´`. The owner has used it in program listings with no issue, so treat it as the MZ-700's apostrophe and use it as normal. *(Confirmed with the character set album at `1dd375e`.)*

### 2. Confirm

When the owner says the list is complete, show:

- **The whole list,** in the list screen's layout: the album number right-aligned in 3 columns, the year, the name cut or padded to 16 characters, then the artist cut to 13. For example:
  ```
    1 1969 ABBEY ROAD       THE BEATLES
    2 1973 THE DARK SIDE OF PINK FLOYD
  ```
- **Every change** the fitting made: each `# was:` line, with the value it stands above.
- **The final space report** from `--check`.

Wait for the owner to agree the list, or fix it and show it again.

### 3. Build

Once the owner agrees the list:

1. Build with `--copy-to` the emulator folder, and `--name` if the owner wants a name other than `MUSICCAT` (see "Building a tape" above).
2. Hand over the load steps:
   - in mz800emu, mount `<NAME>.mzf` as the tape for playback
   - in the catalogue, press `R`, then press ENTER at `FILE NAME (MUSICCAT)?`, or type the name
   - expect `Found <NAME>`, `Loading`, then `LOADED n ALBUMS`, with `n` the album count
   - `R` replaces every album in memory, so save anything unsaved with `W` first
3. Ask the owner to report what the screen shows, and check that `n` matches the album count.
