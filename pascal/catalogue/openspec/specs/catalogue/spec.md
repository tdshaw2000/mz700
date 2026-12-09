# catalogue Specification

## Purpose

Keeps a list of music albums (name, artist, year and track listing) in the MZ-700's memory, and lets the user add and view them from a full-screen list, choosing albums with the cursor keys and commands with single key presses.

## Requirements

### Requirement: Album list screen
The program SHALL start on, and return to, a full-screen list. Row 0 SHALL show `A ADD  S SHOW  M MEMORY`, with the counter `n OF m` (the selected album and the album count) in columns 30 to 39. Each number SHALL be right-justified in 3 columns. Rows 1 to 23 SHALL show one album each, in the order added, in the old `L` format after a marker column: `>` on the selected album, a space on the others. Row 24 SHALL show `TAPE: W SAVE  R LOAD    H HELP  Q QUIT` and SHALL leave column 39 empty.

#### Scenario: Start-up with no albums
- **WHEN** the program is run
- **THEN** the screen clears, row 0 shows `A ADD  S SHOW  M MEMORY` with no counter, row 1 shows `NO ALBUMS`, and row 24 shows `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`

#### Scenario: List with albums
- **WHEN** `ABBEY ROAD` by `THE BEATLES` (1969) and `THE DARK SIDE OF THE MOON` by `PINK FLOYD` (1973) have been added, in that order, and album 1 is selected
- **THEN** row 1 shows `>  1 1969 ABBEY ROAD       THE BEATLES`, row 2 shows `   2 1973 THE DARK SIDE OF PINK FLOYD`, and the counter shows 1 OF 2

#### Scenario: Long artist is cut in the list
- **WHEN** an album by `ORCHESTRAL MANOEUVRES IN THE DARK` has been added
- **THEN** its row shows the artist as `ORCHESTRAL MA`

#### Scenario: The screen never scrolls
- **WHEN** the list shows a full page of 23 albums
- **THEN** row 0's bar is still at the top, and row 24's bar is still at the bottom

### Requirement: Moving the selection
Cursor down SHALL select the next album and cursor up the previous one, one album per press, without ENTER. A press held for a moment SHALL still move one album. The selection SHALL stop at the first and last album. Moving within a page SHALL change only the markers and the counter. Moving down from a page's last row SHALL show the next page, selecting its first row. Moving up from a page's first row SHALL show the previous page, selecting its last row. Each page holds 23 albums.

#### Scenario: Move down within a page
- **WHEN** 3 albums exist, album 1 is selected, and the user presses cursor down once
- **THEN** the `>` moves from row 1 to row 2, the counter shows 2 OF 3 (as two spaces, `2 OF`, three spaces and `3`: 10 characters), and the rest of the screen doesn't change

#### Scenario: Held key moves one album
- **WHEN** 3 albums exist, album 1 is selected, and the user holds cursor down for about a second
- **THEN** album 2 is selected, not album 3

#### Scenario: Stop at the ends
- **WHEN** album 1 is selected and the user presses cursor up, or the last album is selected and the user presses cursor down
- **THEN** nothing changes

#### Scenario: Next page
- **WHEN** 30 albums exist, album 23 is selected on row 23, and the user presses cursor down
- **THEN** the list is redrawn with albums 24 to 30 on rows 1 to 7, the `>` is on row 1, and the counter shows 24 OF 30

#### Scenario: Previous page
- **WHEN** 30 albums exist, album 24 is selected on row 1 of the second page, and the user presses cursor up
- **THEN** the list is redrawn with albums 1 to 23, the `>` is on row 23, and the counter shows 23 OF 30

#### Scenario: Other keys are ignored
- **WHEN** the list is showing and the user presses `X`, `L` or cursor right
- **THEN** nothing changes

### Requirement: Line-mode commands
The keys `A`, `M`, `W`, `R` and `H` SHALL each clear the screen, run their command from the top of the screen as their own requirements describe, then show `PRESS A KEY`. One key press, even held for a moment, SHALL then show the list again, with no further command run.

#### Scenario: Help and back
- **WHEN** the list is showing, the user presses `H`, and then presses SPACE at `PRESS A KEY`
- **THEN** the screen clears and shows the help, then `PRESS A KEY`, and after SPACE the list is shown again with the same album selected

#### Scenario: Held key at the end of a command
- **WHEN** the user holds `H` at `PRESS A KEY` after the help
- **THEN** the list is shown once, and the help doesn't run again

### Requirement: Selection after a command
After `A` adds an album, that album SHALL be selected. After `R` loads a catalogue with albums, album 1 SHALL be selected. After any other line-mode command the selection SHALL stay the same album. Closing the album popup SHALL select the album last shown, as the Closing the popup requirement describes. When albums exist and none was selected, album 1 SHALL be selected. The list SHALL show the page holding the selected album.

#### Scenario: New album is selected
- **WHEN** 30 albums exist, album 1 is selected, and the user adds an album with `A`
- **THEN** after `PRESS A KEY` the list shows albums 24 to 31, with album 31 selected and the counter showing 31 OF 31

#### Scenario: First album after the first add
- **WHEN** the catalogue is empty and the user adds an album with `A`
- **THEN** after `PRESS A KEY` the list shows the album on row 1 with the `>`, and the counter shows 1 OF 1

### Requirement: Help
The `H` command SHALL list each key with a short description, one per line, within 40 columns.

#### Scenario: Help lists the commands
- **WHEN** the user presses `H` on the list
- **THEN** eight lines appear, one each for `UP/DOWN`, `A`, `S/ENTER`, `M`, `W`, `R`, `H` and `Q`, with `UP/DOWN` shown as `UP/DOWN  SELECT AN ALBUM`, `S/ENTER` as `S/ENTER  SHOW THE SELECTED ALBUM`, `M` as `M  MEMORY DUMP`, `W` as `W  SAVE TO TAPE`, `R` as `R  LOAD FROM TAPE` and `Q` as `Q  QUIT (UNSAVED ALBUMS ARE LOST)`, then `PRESS A KEY`

### Requirement: Add an album
The `A` command SHALL ask `NAME?`, then `ARTIST?`, then `YEAR?`, then track titles one per line at `TRACK 1?`, `TRACK 2?` and so on, finishing at an empty line. The album SHALL then be added after the existing albums. An empty line at `NAME?` or `ARTIST?` SHALL show `CANCELLED` and add nothing.

#### Scenario: Add an album with tracks
- **WHEN** the user presses `A`, then types `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then an empty line at `TRACK 3?`
- **THEN** the screen shows `ADDED ALBUM 1` and `PRESS A KEY`

#### Scenario: Add an album with no tracks
- **WHEN** the user presses `A`, types a name, an artist, a valid year, then an empty line at `TRACK 1?`
- **THEN** the album is added with no tracks and `ADDED ALBUM n` is shown

#### Scenario: Empty name cancels
- **WHEN** the user presses `A` and then types an empty line at `NAME?`
- **THEN** the screen shows `CANCELLED` and `PRESS A KEY`, and no album is added

#### Scenario: Empty artist cancels
- **WHEN** the user presses `A`, types a name, and then an empty line at `ARTIST?`
- **THEN** the screen shows `CANCELLED` and `PRESS A KEY`, and no album is added

### Requirement: Year validation
The year SHALL be exactly four digits. An empty line SHALL show `CANCELLED` and add nothing. Any other input SHALL show `YEAR MUST BE 4 DIGITS` and ask for the year again, without leaving the program.

#### Scenario: Empty year cancels
- **WHEN** the user presses `A`, types a name, an artist, and then an empty line at `YEAR?`
- **THEN** the screen shows `CANCELLED` and `PRESS A KEY`, and no album is added

#### Scenario: Letters in the year
- **WHEN** the user types `19X9` at `YEAR?`
- **THEN** the screen shows `YEAR MUST BE 4 DIGITS` and `YEAR?` again

#### Scenario: Too few digits
- **WHEN** the user types `69` at `YEAR?`
- **THEN** the screen shows `YEAR MUST BE 4 DIGITS` and `YEAR?` again

#### Scenario: Too many digits
- **WHEN** the user types `99999` at `YEAR?`
- **THEN** the screen shows `YEAR MUST BE 4 DIGITS` and `YEAR?` again, and the program keeps running

### Requirement: Text length limit
Album names, artists and track titles SHALL hold up to 32 characters. Longer input SHALL be cut to its first 32 characters. Only the characters entered SHALL take up storage.

#### Scenario: Long name is shortened
- **WHEN** the user adds an album named `THE RISE AND FALL OF ZIGGY STARDUST` and then shows it with `S`
- **THEN** its name appears as `THE RISE AND FALL OF ZIGGY STARD`

#### Scenario: Long artist is shortened
- **WHEN** the user adds an album by `ORCHESTRAL MANOEUVRES IN THE DARK` and then shows it with `S`
- **THEN** its artist appears as `ORCHESTRAL MANOEUVRES IN THE DAR`

### Requirement: Catalogue limit
The catalogue SHALL be full when it holds 200 albums, or when the pool has less room than the smallest possible album, 5 bytes. When it's full, `A` SHALL show `CATALOGUE FULL` and ask for nothing. If the pool fills while an album is being entered, that album SHALL be dropped whole, with `CATALOGUE FULL - ALBUM NOT ADDED`.

#### Scenario: Adding to a full catalogue
- **WHEN** the generator has stopped, the user has added one album by hand sized from `M`'s free-byte count to leave fewer than 5 bytes free (an album takes name length + artist length + 3 bytes, plus 33 for each 32-character track), and the user then presses `A`
- **THEN** the screen shows `CATALOGUE FULL` and `PRESS A KEY`, with no `NAME?` prompt

#### Scenario: Pool fills during an add
- **WHEN** the generator has stopped with `CATALOGUE FULL`, and the user adds an album by hand with long track titles until the pool runs out
- **THEN** the screen shows `CATALOGUE FULL - ALBUM NOT ADDED`, and after `PRESS A KEY` the counter's album count is unchanged and the list doesn't show the album

### Requirement: Opening the popup
`S` or ENTER on the list SHALL open a popup showing the selected album. A press held for a moment SHALL open the popup once and leave it open. With no albums, `S` and ENTER SHALL do nothing.

#### Scenario: ENTER opens the popup
- **WHEN** album 1 is selected and the user presses ENTER on the list
- **THEN** the same popup appears as for `S`

#### Scenario: Held key opens once
- **WHEN** the list is showing and the user holds ENTER for about a second
- **THEN** the popup opens and stays open

#### Scenario: Show with no albums
- **WHEN** the catalogue is empty and the user presses `S` or ENTER
- **THEN** nothing changes

### Requirement: Show an album
The popup SHALL cover rows 1 to 24, leaving row 0. Rows 1 and 23 SHALL be frame edges (`+`, 38 `-`, `+`), and rows 2 to 22 SHALL have `!` in columns 0 and 39. From column 2, rows 2 to 4 SHALL show the name, artist and year in full, row 5 `TRACKS f-l OF n` or `NO TRACKS`, and rows 6 to 22 up to 17 tracks, each numbered in 2 columns, then a space and its title. Other rows inside the frame SHALL be blank. Row 24 SHALL show `</> ALBUM  UP/DOWN TRACKS  ENTER CLOSE`, leaving column 39 empty.

#### Scenario: Show an album's tracks
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES` (1969) with tracks `COME TOGETHER` and `SOMETHING`, it is selected, and the user presses `S`
- **THEN** row 0 is unchanged and the counter still shows album 1. Row 1 is the frame's top edge. Each side is `!`. From column 2, row 2 shows `ABBEY ROAD`, row 3 `THE BEATLES`, row 4 `1969`, row 5 `TRACKS 1-2 OF 2`, row 6 ` 1 COME TOGETHER` and row 7 ` 2 SOMETHING`. Rows 8 to 22 are blank between the `!` in columns 0 and 39. Row 23 is the frame's bottom edge, and row 24 shows `</> ALBUM  UP/DOWN TRACKS  ENTER CLOSE`. The screen doesn't scroll.

#### Scenario: Show an album with no tracks
- **WHEN** the user shows an album that has no tracks
- **THEN** rows 2 to 4 show its name, artist and year, row 5 shows `NO TRACKS`, and rows 6 to 22 are blank inside the frame

#### Scenario: Long track list pages
- **WHEN** the user shows an album with more than 17 tracks, such as a generated one with 40
- **THEN** row 5 shows `TRACKS 1-17 OF 40` and rows 6 to 22 show tracks 1 to 17, with no `-- SPACE FOR MORE --`. The rest are reached by scrolling, as the Scrolling the track list requirement describes.

#### Scenario: Full-length text
- **WHEN** the user shows an album whose name, artist and first track title are each 32 characters long
- **THEN** each shows in full: the name and artist end in column 33, the first track's title in column 36, and each `!` in column 39 is still in place

### Requirement: Quit
The `Q` command SHALL clear the screen, print `GOODBYE` on its top line and then end the program. Albums not saved with `W` are lost. What happens after the program ends is outside this requirement.

#### Scenario: Quit returns to 4T
- **WHEN** the user presses `Q` on the list
- **THEN** the screen clears and shows `GOODBYE`, and the program ends. Inside 4T, the editor's `>` follows, possibly via `Run?`

### Requirement: Track count limit
An album SHALL hold at most 40 tracks. After the 40th track the program SHALL show `ALBUM FULL` and finish adding the album without asking for more tracks.

#### Scenario: Last track ends entry
- **WHEN** the user enters 40 track titles while adding an album
- **THEN** the screen shows `ALBUM FULL`, then `ADDED ALBUM n`, with no 41st track prompt

### Requirement: Paging
Output within `M` that would run past 22 lines SHALL pause after each 22 lines with `-- SPACE FOR MORE --`. SPACE SHALL show the next page, without ENTER. Any other key SHALL end only the current section, and `M` SHALL go on to its next prompt. A single press of SPACE, even held for a moment, SHALL turn one page.

#### Scenario: Next page on SPACE
- **WHEN** the pool holds more than 176 bytes and the user presses `M`, skips the index if it pauses, and answers `DUMP FROM BYTE?` with `1`
- **THEN** 22 dump lines appear, then `-- SPACE FOR MORE --`. After pressing SPACE once, the next dump lines appear, up to 22 more.

#### Scenario: Exactly one page has no pause
- **WHEN** exactly 18 albums exist and the user presses `M`
- **THEN** 22 lines appear (3 summary lines, the index heading and 18 index lines), then `DUMP FROM BYTE?`, with no `-- SPACE FOR MORE --`

#### Scenario: Held SPACE turns one page
- **WHEN** the pool holds more than 352 bytes, so its dump runs past two pages, the user presses `M`, answers `DUMP FROM BYTE?` with `1`, and holds SPACE for about a second at the dump's first pause
- **THEN** only the next page appears, and the dump pauses again with `-- SPACE FOR MORE --`

#### Scenario: Stop on another key
- **WHEN** the dump shows `-- SPACE FOR MORE --` and the user presses `Q`
- **THEN** the dump stops, `GENERATE HOW MANY?` appears, and the program keeps running

### Requirement: Memory summary
The `M` command SHALL first show where the text pool and index sit in memory (in hex), how many pool bytes are used and free out of the total, and how many albums there are out of the maximum. It SHALL then show the index, paged: one line per album with its number, its start position in the pool, its year and its byte count.

#### Scenario: Summary and index
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES` (1969) with tracks `COME TOGETHER` and `SOMETHING`, and the user presses `M`
- **THEN** the summary shows 48 pool bytes used, 14452 free, and 1 album, and the index shows album 1 starting at 1, year 1969, 48 bytes

### Requirement: Pool dump
After the index, `M` SHALL ask `DUMP FROM BYTE?`. A position from 1 to the last byte used SHALL show the pool from there to the last byte used, paged, 8 bytes per line: the memory address and the bytes in hex, then the same bytes as characters, with non-printing bytes shown as `.`. An empty line SHALL skip the dump. Any other answer SHALL show `NO SUCH BYTE` and skip the dump.

#### Scenario: Dump of the pool
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES`, and the user presses `M` and answers `DUMP FROM BYTE?` with `1`
- **THEN** the first dump line shows `0A 41 42 42 45 59 20 52` and `.ABBEY R`: the length byte 10, then the start of `ABBEY ROAD`

#### Scenario: Skip the dump
- **WHEN** the user presses ENTER alone at `DUMP FROM BYTE?`
- **THEN** no dump appears, and `M` goes on to its next prompt

#### Scenario: Position that isn't in the pool
- **WHEN** the user answers `DUMP FROM BYTE?` with `0`, a position past the last byte used, `A`, or `99999`
- **THEN** the screen shows `NO SUCH BYTE`, no dump appears, and `M` goes on to its next prompt

### Requirement: Test data generator
After the dump, `M` SHALL ask `GENERATE HOW MANY?`. A number from 1 to 200 SHALL add that many albums of random content. Generation SHALL stop early at the first album that doesn't fit, or when the catalogue is full, showing `CATALOGUE FULL`, and SHALL report how many albums were added. An empty line SHALL skip generating. Any other answer SHALL show `BAD NUMBER`.

#### Scenario: Random content
- **WHEN** albums are generated
- **THEN** each has a name and an artist of random length from 1 to 32 letters (not necessarily readable), a random year from 1950 to 2025, and from 0 to 40 tracks with random-length titles, as `S` and the dump show

#### Scenario: Generate albums
- **WHEN** the catalogue is empty and the user answers `GENERATE HOW MANY?` with `5`
- **THEN** the screen shows `GENERATED 5`, and after `PRESS A KEY` the list shows 5 albums with years from 1950 to 2025

#### Scenario: Generate until full
- **WHEN** the user asks to generate more albums than fit
- **THEN** generation stops at the first album that doesn't fit, the screen shows `CATALOGUE FULL` and the number actually generated, and no partial album is kept

#### Scenario: Bad generate count
- **WHEN** the user answers `GENERATE HOW MANY?` with `0`, `A`, or `99999`
- **THEN** the screen shows `BAD NUMBER`, nothing is generated, and `PRESS A KEY` appears

#### Scenario: Skip a long index
- **WHEN** the index pauses with `-- SPACE FOR MORE --` and the user presses `Q`
- **THEN** the index stops and `M` goes on to `DUMP FROM BYTE?`

### Requirement: Tape file name
`W` and `R` SHALL ask `FILE NAME (MUSICCAT)?`. An empty line SHALL use the name `MUSICCAT`. A longer name SHALL be cut to its first 8 characters, and a shorter one SHALL be used as typed. Names containing a space are outside this requirement.

#### Scenario: Default name
- **WHEN** the user presses `W` and then presses ENTER alone at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING MUSICCAT`

#### Scenario: Name typed
- **WHEN** the user presses `W` and then types `ROCK` at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING ROCK`

#### Scenario: Long name is cut
- **WHEN** the user presses `W` and then types `COLLECTION` at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING COLLECTI`

### Requirement: Save to tape
The `W` command SHALL save every album to tape under the chosen name, then show `SAVED n ALBUMS`, where n is the album count. The save SHALL hold only the part of the text pool in use. Saving SHALL leave the albums in memory unchanged.

#### Scenario: Save a catalogue
- **WHEN** 2 albums have been added, and the user presses `W`, presses ENTER at the name prompt, and records when `↓ RECORD.PLAY` appears
- **THEN** the screen shows `WRITING MUSICCAT`, then `SAVED 2 ALBUMS`, then `PRESS A KEY`, and the list then still shows the 2 albums

#### Scenario: Save an empty catalogue
- **WHEN** no albums have been added and the user saves with `W`
- **THEN** the screen shows `SAVED 0 ALBUMS`, then `PRESS A KEY`

### Requirement: Load from tape
The `R` command SHALL load the catalogue saved under the chosen name, replacing every album in memory without asking, then show `LOADED n ALBUMS`, where n is the album count loaded. The loaded albums SHALL list, show and dump exactly as they did when saved.

#### Scenario: Load after a restart
- **WHEN** a 2-album catalogue was saved as `MUSICCAT`, the program has been run again, the user has generated 5 albums with `M` so the pool in memory no longer holds the saved albums, and then presses `R`, presses ENTER at the name prompt, and plays that tape when `↓ PLAY` appears
- **THEN** the screen shows `LOADED 2 ALBUMS`, then `PRESS A KEY`, and the list and `S` then show both albums with the same names, artists, years and tracks as before the save, with album 1 selected

#### Scenario: Load replaces the albums in memory
- **WHEN** 1 album has been added by hand, and the user loads a 2-album catalogue with `R`
- **THEN** the screen shows `LOADED 2 ALBUMS`, and the list then shows only the 2 albums from tape

#### Scenario: Full catalogue round trip
- **WHEN** the generator has filled the catalogue (`CATALOGUE FULL`), the user notes `M`'s summary and the last album's row on the list, saves with `W`, quits, and runs the program again. Then, so that the pool holds different bytes, the user adds one album by hand, generates until `CATALOGUE FULL` again, and loads with `R`.
- **THEN** `M`'s summary shows the same bytes used and album count as before the save, and the last album's row is the same as before the save

### Requirement: Loaded data check
After a load, the album count SHALL be from 0 to 200, the pool's used count from 0 to the pool size, and the albums' start positions SHALL begin at 1 and increase, with the last one leaving room for the smallest album (5 bytes) within the used pool. With no albums, the used count SHALL be 0. If any check fails, the catalogue SHALL be emptied and `BAD TAPE - CATALOGUE EMPTIED` shown instead of `LOADED n ALBUMS`.

#### Scenario: A file that isn't a catalogue
- **WHEN** the user presses `R`, enters `PROBEDAT` at the name prompt, and plays the tape probe's saved file
- **THEN** the screen shows `BAD TAPE - CATALOGUE EMPTIED`, then `PRESS A KEY`, and the list then shows `NO ALBUMS`

### Requirement: Browsing albums in the popup
In the popup, cursor right SHALL show the next album and cursor left the previous one, one album per press, even held for a moment. They SHALL stop at the last and first album. The selection and the top bar's counter SHALL follow the album shown. Each album SHALL be shown from its first track. The frame and row 24 SHALL stay as they are.

#### Scenario: Next album
- **WHEN** 2 albums exist, the popup shows album 1, and the user presses cursor right
- **THEN** rows 2 to 22 show album 2 as the Show an album requirement describes, the counter shows 2 OF 2, and the frame and row 24 don't change

#### Scenario: Previous album
- **WHEN** the popup shows album 2 and the user presses cursor left
- **THEN** the popup shows album 1 and the counter shows 1 OF 2

#### Scenario: Stop at the ends
- **WHEN** the popup shows album 1 and the user presses cursor left, or shows the last album and the user presses cursor right
- **THEN** nothing changes

#### Scenario: Held key moves one album
- **WHEN** 3 albums exist, the popup shows album 1, and the user holds cursor right for about a second
- **THEN** the popup shows album 2, not album 3

#### Scenario: Next album starts at track 1
- **WHEN** the popup shows a 40-track album scrolled to `TRACKS 5-21 OF 40`, and the user presses cursor right to an album with 20 tracks
- **THEN** row 5 shows `TRACKS 1-17 OF 20`

### Requirement: Scrolling the track list
When an album has more than 17 tracks, cursor down SHALL show the tracks from one later and cursor up from one earlier, one track per press, even held for a moment. They SHALL stop when the first or last track is shown. Row 5 SHALL show the tracks now shown. With 17 tracks or fewer, cursor up and down SHALL do nothing.

#### Scenario: Scroll down
- **WHEN** the popup shows an album with 40 tracks `T1` to `T40`, at `TRACKS 1-17 OF 40`, and the user presses cursor down
- **THEN** row 5 shows `TRACKS 2-18 OF 40`, and rows 6 to 22 show ` 2 T2` to `18 T18`

#### Scenario: Scroll up
- **WHEN** the popup shows that album at `TRACKS 2-18 OF 40` and the user presses cursor up
- **THEN** row 5 shows `TRACKS 1-17 OF 40`, and rows 6 to 22 show ` 1 T1` to `17 T17`

#### Scenario: Stop at the ends
- **WHEN** the popup shows that album at `TRACKS 1-17 OF 40` and the user presses cursor up, or at `TRACKS 24-40 OF 40` and the user presses cursor down
- **THEN** nothing changes

#### Scenario: Held key scrolls one track
- **WHEN** the popup shows that album at `TRACKS 1-17 OF 40` and the user holds cursor down for about a second
- **THEN** row 5 shows `TRACKS 2-18 OF 40`

#### Scenario: Short track list doesn't scroll
- **WHEN** the popup shows an album with 17 tracks or fewer, and the user presses cursor down or cursor up
- **THEN** nothing changes

### Requirement: Closing the popup
ENTER or SHIFT+BREAK SHALL close the popup and show the list again, with its bottom bar, the album last shown in the popup selected, and the page holding it. A press held for a moment SHALL close the popup once. Every other key, including the command letters and `Q`, SHALL be ignored while the popup is open.

#### Scenario: Close with ENTER
- **WHEN** the popup shows album 2 of 2, opened from album 1, and the user presses ENTER
- **THEN** the list is shown with album 2 selected, the counter shows 2 OF 2, and row 24 shows `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`

#### Scenario: Close with SHIFT+BREAK
- **WHEN** the popup is open and the user presses SHIFT+BREAK
- **THEN** the list is shown, with the album last shown selected

#### Scenario: Close on another page
- **WHEN** 30 albums exist, the popup was opened on album 23, the user presses cursor right, and then ENTER
- **THEN** the list shows albums 24 to 30, with album 24 selected and the counter showing 24 OF 30

#### Scenario: Held key closes once
- **WHEN** the popup is open and the user holds ENTER for about a second
- **THEN** the list is shown and the popup doesn't open again

#### Scenario: Other keys are ignored
- **WHEN** the popup is open and the user presses `X`, `S`, `A`, `M` or `Q`
- **THEN** nothing changes, and the program keeps running
