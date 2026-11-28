# Design

## Context

Hisoft Pascal 4T 1.5 compiles on the MZ-700 itself. We work from the CPC464 edition of the manual. Relevant constraints from it:

- No `STRING` type. Text is `ARRAY[1..n] OF CHAR`, which 4T treats as a string type for `READ` and `WRITE` (manual 2.3.1.4).
- `READ` of a string fills it until it is full or the line ends, and pads the rest with `CHR(0)`. The rest of a longer line stays in the buffer until the next `READLN`.
- `READ` of an `INTEGER` aborts the program on anything that isn't a number, unless `ERRCHK` is set (2.4.1). It skips blank lines, and an over-large number still aborts with `Number too large`.
- `EOLN` is `TRUE` at the start of a program, and `READLN` reads a fresh line from the keyboard. The manual advises: prompt, `READLN`, then `READ`.
- `TOUT(NAME, START, SIZE)` and `TIN(NAME, START)` save and load raw memory to and from tape (manual 2.3.5.8-9). These are **unverified** on the MZ-700.

## Goals / Non-Goals

**Goals:**
- No input from the keyboard can crash the program.
- Raising the limits is a change to the `CONST` block alone. 4T constants can't be derived from each other, so some move together:
  - `ALBUMNUMBERDIGITS` and the album-number field width go with `MAXALBUMS`, which needs 3 digits past 99. The wider number field then takes a column from the list line, so `LISTNAMEWIDTH` or `LISTARTISTWIDTH` must drop by one.
  - `LISTNAMEWIDTH` and `LISTARTISTWIDTH` must each fit within `TITLELENGTH`, and the list line must stay within 39 columns.
- The data is laid out so tape storage can be added later without restructuring it.

**Non-Goals:**
- Lowercase input. Commands are matched as uppercase letters only. How the MZ-700 keyboard and 4T deliver lowercase is unverified, so lowercase falls to "unknown command".
- Saving memory by packing data tightly.

## Decisions

**One global record holds all the data.**
`CATALOGUE = RECORD COUNT: INTEGER; ALBUMS: ARRAY[1..MAXALBUMS] OF ALBUM END`. Each `ALBUM` is a record with `NAME: TITLE`, `ARTIST: TITLE`, `YEAR: INTEGER`, `TRACKCOUNT: INTEGER` and `TRACKS: ARRAY[1..MAXTRACKS] OF TITLE`, where `TITLE = ARRAY[1..TITLELENGTH] OF CHAR`.
- **Why:** later tape storage is then one `TOUT('CATALOGUE...', ADDR(CAT), SIZE(CAT))`.
- **Alternative considered:** pointers with `NEW`. They spread the data across the heap, which makes tape storage hard, and they gain nothing with fixed limits.
- **Size:** 2 + 10 × (20 + 20 + 2 + 2 + 12 × 20) = 2842 bytes.

**All input is read as a line of text.**
After each prompt, the program calls `READLN` and checks `EOLN` *before* any `READ`, so an empty line is caught without reading past it. It then reads into a `TITLE`.
- Commands use the first character.
- Years and album numbers are parsed by hand from the text: every character up to the first `CHR(0)` must be `'0'`–`'9'`. That avoids `READ` of an `INTEGER` and its abort.
- **The digit count is checked before any arithmetic.** 4T checks integer overflow (manual 3.2, option O), so building a value from too many digits would abort the program.
  - A year must have exactly `YEARDIGITS` (4) digits. An empty line at `YEAR?` cancels the add, as an empty name or artist does.
  - An album number may have at most `ALBUMNUMBERDIGITS` (2, enough for `MAXALBUMS`). Raise it with `MAXALBUMS`.
  - Anything longer is rejected as text. The largest value ever computed is 9999, well under `MAXINT` (32767).
- **Alternative considered:** `READ(INTEGER)` with `ERRCHK := TRUE`. That traps non-digits, but `READ` skips blank lines, so an empty line (cancel) can't be detected. `Number too large` isn't trapped, so it would still abort.

**Text length comes from `CHR(0)` padding.**
A procedure writes a `TITLE` character by character up to the first `CHR(0)` or a given width, padding with spaces to that width when asked, so the padding is never sent to the screen. The same procedure prints text in full (`TITLELENGTH`, no padding) and cut to a list column: `LISTNAMEWIDTH`, padded so the artist column lines up, or `LISTARTISTWIDTH`, cut only. What the MZ-700 shows for `CHR(0)` is unverified, so we avoid printing it at all. Input longer than `TITLELENGTH` is cut off by `READ` itself, and the next `READLN` discards the rest.

**Output layout.** No line uses the 40th column. Printing there may wrap the cursor, so the `WRITELN` after it would leave a blank line (unverified on the MZ-700, so avoided).
- **`L` list line, 39 columns:**
  - album number in a field of 2
  - a space, then the year in 4 digits
  - a space, then the name cut and padded to `LISTNAMEWIDTH` (16)
  - a space, then the artist cut to `LISTARTISTWIDTH` (14)
- **`S` header:** `NAME (YEAR)`, at most 20 + 7 = 27 columns, then the artist in full on its own line, at most 20.
- **Track lines:** a number in a field of 2, a space, then the title, at most 23 columns.
- **Owner's choice:** one line per album with both fields cut, rather than two lines per album.

**Named constants** for the limits, the output field widths and the number of digits in a year (`YEARDIGITS = 4`).

## Risks / Trade-offs

- [Compiler option C is on by default (manual 3.2). It checks the keyboard at every loop and procedure, and any key pressed pauses the run (manual 0.5), not just output in progress. So typing ahead may pause the program.] → We keep C on so ESC can still abort a runaway program while it is new. The manual test script includes typing straight after a listing, to show whether this matters on the MZ-700. If it does, a later change adds `(*$C-*)`. Unverified.
- [Cutting names to 16 characters in the list can make two albums look the same there.] → `S` shows the name and artist in full.
- [`CHR(0)` padding and empty-line handling may differ on the MZ-700 build.] → The manual test script covers an empty name, artist, year, track line and command line.
- [The roughly 20 KB free memory figure comes from the CPC manual.] → Compiling shows `End Address`; the manual test records it, so we know the headroom before raising limits.
- [Uppercase-only commands.] → Acceptable for v1. Revisit once lowercase behaviour is confirmed.
