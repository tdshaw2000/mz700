# Albums files

An albums file is a plain-text list of albums, kept on the host. `tools.albums2mzf` turns it into a tape image that the catalogue's `R` command loads, so a collection doesn't have to be typed in on the MZ-700. The behaviour is specified in `openspec/changes/album-tape-builder/specs/album-tape-builder/spec.md`.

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

NAME SGT PEPPER'S LONELY HEARTS CLUB
# was: Sgt. Pepper's Lonely Hearts Club Band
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
