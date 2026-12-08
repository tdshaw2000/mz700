# album-tape-builder Specification

## Purpose

Turns a plain-text list of albums, built up on the host, into a tape image that the catalogue's `R` command loads, and reports how much of the catalogue's space the list uses as it grows.

## Requirements

### Requirement: Albums file layout
An albums file SHALL hold one or more album blocks, separated by one or more blank lines. Each block SHALL have, in this order, one `NAME` line, one `ARTIST` line and one `YEAR` line, then an optional `SOURCE` line, then zero or more `TRACK` lines in track order. Each line is the key, one or more spaces, then the value. Trailing spaces are not part of the value. A line starting with `#` is a comment and is ignored.

#### Scenario: Sample file is accepted
- **WHEN** the user runs `python3 -m tools.albums2mzf pascal/catalogue/albums/sample.albums --check`
- **THEN** it reports 2 albums and exits with status 0

#### Scenario: Comment lines are ignored
- **WHEN** a file has a `# was: Sgt. Pepper's Lonely Hearts Club Band` line between an album's `NAME` and `ARTIST` lines
- **THEN** `--check` accepts the file and the comment has no effect on the report

#### Scenario: Keys out of order
- **WHEN** an album's `YEAR` line comes before its `ARTIST` line
- **THEN** `--check` prints an error naming the file and the `YEAR` line's number, and exits with status 1

#### Scenario: Unknown key
- **WHEN** a file has a line `LABEL EMI` inside an album
- **THEN** `--check` prints an error naming the file, the line number and the unknown key `LABEL`, and exits with status 1

#### Scenario: Missing key
- **WHEN** an album block has no `YEAR` line
- **THEN** `--check` prints an error naming the file and the block's `NAME` line number, saying `YEAR` is missing, and exits with status 1

### Requirement: Source is not stored
A `SOURCE` value SHALL be accepted with any content and SHALL NOT be written to the tape.

#### Scenario: Source left off the tape
- **WHEN** the sample file is built once as it is and once with its `SOURCE` lines removed
- **THEN** the two `.mzf` files are identical

### Requirement: Field text
Each `NAME`, `ARTIST` and `TRACK` value SHALL be 1 to `TITLELENGTH` characters long (32 today). Every character SHALL lie between the catalogue's `FIRSTPRINTABLE` and `LASTPRINTABLE`, which is codes 32 to 95 today: the space, digits, uppercase letters and the ASCII symbols in that range. The builder SHALL NOT change a value. It rejects any value that breaks these rules.

#### Scenario: Value too long
- **WHEN** an album's `NAME` value is 33 characters long
- **THEN** `--check` prints an error naming the file, the line number, the album and `NAME`, saying the limit is 32, and exits with status 1

#### Scenario: Lowercase rejected
- **WHEN** a `TRACK` value is `Something`
- **THEN** `--check` prints an error naming the file and the line number, saying the value has a character outside the allowed range, and exits with status 1

#### Scenario: Empty track rejected
- **WHEN** a file has a line that is just `TRACK`
- **THEN** `--check` prints an error naming the file and the line number, and exits with status 1

### Requirement: Track count
An album SHALL have 0 to `MAXTRACKS` tracks (40 today).

#### Scenario: Album with no tracks
- **WHEN** an album has no `TRACK` lines
- **THEN** `--check` accepts it

#### Scenario: Too many tracks
- **WHEN** an album has 41 `TRACK` lines
- **THEN** `--check` prints an error naming the file, the album's `NAME` line number and the album, saying the limit is 40, and exits with status 1

### Requirement: Year
A `YEAR` value SHALL be exactly `YEARDIGITS` digits (4 today).

#### Scenario: Short year rejected
- **WHEN** a `YEAR` value is `77`
- **THEN** `--check` prints an error naming the file and the line number, and exits with status 1

### Requirement: Album count
A file SHALL hold 1 to `MAXALBUMS` albums (200 today).

#### Scenario: Empty file rejected
- **WHEN** a file holds only comments and blank lines
- **THEN** `--check` prints an error saying the file has no albums, and exits with status 1

#### Scenario: Too many albums
- **WHEN** a file holds 201 albums of 5 bytes each
- **THEN** `--check` prints an error naming album 201 and its `NAME` line, saying the limit is 200, and exits with status 1

### Requirement: Pool fit
The albums SHALL fit in the catalogue's text pool of `POOLSIZE` bytes (14500 today). An album's size is 1 byte for its track count plus, for its name, its artist and each track, the value's length plus 1. If they don't fit, the builder SHALL name the first album that doesn't fit and say how many albums do.

#### Scenario: Overflow names the first album that doesn't fit
- **WHEN** a file's first 62 albums fit in the pool and its 63rd doesn't
- **THEN** `--check` prints an error naming the file, album 63's `NAME` line and the album, giving the bytes it needs and the bytes free, saying albums 1 to 62 fit, and exits with status 1

#### Scenario: Exactly full
- **WHEN** a file's albums use exactly 14500 bytes
- **THEN** `--check` accepts it and reports 0 bytes free

### Requirement: Limits come from the catalogue
The builder SHALL take `MAXALBUMS`, `MAXTRACKS`, `TITLELENGTH`, `POOLSIZE`, `YEARDIGITS`, `FIRSTPRINTABLE`, `LASTPRINTABLE`, `TAPENAMELENGTH` and `DEFAULTTAPENAME` from `pascal/catalogue/catalogue.pas`. If the file can't be read, or a value is missing, it SHALL stop with an error naming it and write nothing.

#### Scenario: Limits follow the program
- **WHEN** `--check` runs on the sample file
- **THEN** the report gives the limits as 200 albums and 14500 bytes, matching `catalogue.pas`

### Requirement: Space report
After a successful check, and after a successful build, the builder SHALL print four lines:
- the last album's number, name and size in bytes
- the album count, out of `MAXALBUMS`
- the pool bytes used and free, out of `POOLSIZE`
- the forecast (see Forecast)

#### Scenario: Report for the sample
- **WHEN** the user runs `--check` on the sample file (`ABBEY ROAD` with 2 tracks, then `THE DARK SIDE OF THE MOON` with none)
- **THEN** it prints:
  ```
  last album: 2 THE DARK SIDE OF THE MOON, 38 bytes
  albums: 2 of 200
  pool: 86 of 14500 bytes used, 14414 free
  forecast: room for about 198 more albums (average 43 bytes)
  ```

### Requirement: Forecast
The forecast SHALL be the free pool bytes divided by the average album size so far, both rounded down. It SHALL be capped at the number of albums left before `MAXALBUMS`. It is labelled as a forecast, because later albums may be bigger or smaller.

#### Scenario: Forecast capped by the album limit
- **WHEN** the sample file is checked (14414 bytes free, average 43, which would allow 335)
- **THEN** the forecast is 198, the albums left before 200

#### Scenario: Forecast limited by the pool
- **WHEN** a file holds 50 albums using 14000 bytes (average 280)
- **THEN** the forecast is `room for about 1 more albums (average 280 bytes)`

### Requirement: Tape name
The tape name SHALL be `DEFAULTTAPENAME` (`MUSICCAT` today) unless `--name` gives another. A name SHALL be 1 to `TAPENAMELENGTH` characters (8 today), each an uppercase letter or a digit. Any other name is rejected, and nothing is written.

#### Scenario: Default name
- **WHEN** the user builds the sample file without `--name`
- **THEN** it writes `pascal/catalogue/build/MUSICCAT.mzf`

#### Scenario: Name too long
- **WHEN** the user builds with `--name COLLECTION`
- **THEN** it prints an error saying the name is longer than 8 characters, exits with status 1, and writes no file

### Requirement: Tape image
The tape image SHALL be one MZF record, laid out as the catalogue's `W` saves.
- **Header:** type `B0`, the name, a size of 804 plus the pool bytes used, exec address `1200`, and a zeroed comment area. The load address is `ALBUMCOUNT`'s address, worked out from `POOLSIZE` and `MAXALBUMS` (`C438` today).
- **Body:** the album count, the years, the start positions, the pool bytes used, then the pool, as 2-byte numbers, low byte first. Unused slots are zero.

#### Scenario: Matches a save made by W
- **WHEN** the sample file is built
- **THEN** its header has the same type, size, load address and exec address as the owner's `W` save of the same two albums (`cat_test_002.tmz`), and its body matches that save byte for byte, except in the unused year and start slots

### Requirement: Pool layout
The pool SHALL hold the albums in file order, with no gaps. Each album SHALL be laid out as its name, its artist, one byte holding its track count, then its tracks. Each text field SHALL be one length byte followed by its characters. Each album's start position SHALL be the position of its name's length byte, counting from 1.

#### Scenario: Sample pool
- **WHEN** the sample file is built
- **THEN** the start positions are 1 and 49, and the pool begins with byte 10 (the length of `ABBEY ROAD`), then `ABBEY ROAD`

### Requirement: Output file
Without `--check`, the builder SHALL write the tape image to `pascal/catalogue/build/<NAME>.mzf`, whatever folder the albums file is in, and only once the whole file has passed its checks. With `--copy-to DIR`, it SHALL also copy the file into `DIR`, which must already exist.

#### Scenario: Copied to the emulator folder
- **WHEN** the user builds the sample file with `--copy-to` naming an existing folder
- **THEN** `MUSICCAT.mzf` appears both in `pascal/catalogue/build/` and in that folder, with the same bytes

#### Scenario: Check writes nothing
- **WHEN** the user runs with `--check`
- **THEN** no `.mzf` is written or changed

#### Scenario: Missing copy folder
- **WHEN** the user builds with `--copy-to` naming a folder that doesn't exist
- **THEN** it prints an error, exits with status 1, and writes no file

### Requirement: Built tape loads in the catalogue
A tape image built from a valid file SHALL load with the catalogue's `R` command and show the albums exactly as written in the file.

#### Scenario: Load the sample
- **WHEN** the sample file is built as `MUSICCAT`, the `.mzf` is mounted in mz800emu, and the user presses `R` in the catalogue and presses ENTER at `FILE NAME (MUSICCAT)?`
- **THEN** the screen shows `Found MUSICCAT`, `Loading`, then `LOADED 2 ALBUMS`. After `PRESS A KEY` the list shows `ABBEY ROAD` (1969) and `THE DARK SIDE OF THE MOON` (1973) with album 1 selected, and `S` shows the tracks `COME TOGETHER` and `SOMETHING`.

#### Scenario: Character set album
- **WHEN** `charset.albums` is built as `CHARSET`, mounted, and loaded with `R` and the name `CHARSET`, and the user presses `S` with album 1 selected
- **THEN** the album's two tracks show the characters for codes 33 to 63 and 64 to 95, in order. Any character that shows as a different glyph from the host's is recorded, and the safe set in `albums.md` is updated to match.
