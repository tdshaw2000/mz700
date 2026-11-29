# catalogue Specification

## Purpose

Keeps a list of music albums (name, artist, year and track listing) in the MZ-700's memory, and lets the user add, list and view them by typing single-letter commands at a prompt.

## Requirements

### Requirement: Command prompt
On start the program SHALL show a title line and a hint to type `H` for help. It SHALL then show a `>` prompt, read one line, act on its first character, and show the prompt again. Commands are the uppercase letters `A`, `L`, `S`, `M`, `W`, `R`, `H` and `Q`.

#### Scenario: Start-up
- **WHEN** the program is run
- **THEN** the screen shows `MUSIC CATALOGUE`, then `H FOR HELP`, then the `>` prompt

#### Scenario: Unknown command
- **WHEN** the user types `X` and ENTER at the prompt
- **THEN** the screen shows `UNKNOWN COMMAND - H FOR HELP` and the `>` prompt again

#### Scenario: Empty line
- **WHEN** the user presses ENTER alone at the prompt
- **THEN** the `>` prompt appears again with no message

### Requirement: Help
The `H` command SHALL list each command letter with a short description, one per line, within 40 columns.

#### Scenario: Help lists the commands
- **WHEN** the user types `H` and ENTER
- **THEN** eight lines appear, one each for `A`, `L`, `S`, `M`, `W`, `R`, `H` and `Q`, with `M` shown as `M  MEMORY DUMP`, `W` as `W  SAVE TO TAPE`, `R` as `R  LOAD FROM TAPE` and `Q` as `Q  QUIT (UNSAVED ALBUMS ARE LOST)`, then the `>` prompt

### Requirement: Add an album
The `A` command SHALL ask `NAME?`, then `ARTIST?`, then `YEAR?`, then track titles one per line at `TRACK 1?`, `TRACK 2?` and so on, finishing at an empty line. The album SHALL then be added after the existing albums. An empty line at `NAME?` or `ARTIST?` SHALL show `CANCELLED` and add nothing.

#### Scenario: Add an album with tracks
- **WHEN** the user types `A`, then `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then an empty line at `TRACK 3?`
- **THEN** the screen shows `ADDED ALBUM 1` and the `>` prompt

#### Scenario: Add an album with no tracks
- **WHEN** the user types `A`, a name, an artist, a valid year, then an empty line at `TRACK 1?`
- **THEN** the album is added with no tracks and `ADDED ALBUM n` is shown

#### Scenario: Empty name cancels
- **WHEN** the user types `A` and then an empty line at `NAME?`
- **THEN** the screen shows `CANCELLED`, no album is added, and the `>` prompt appears

#### Scenario: Empty artist cancels
- **WHEN** the user types `A`, a name, and then an empty line at `ARTIST?`
- **THEN** the screen shows `CANCELLED`, no album is added, and the `>` prompt appears

### Requirement: Year validation
The year SHALL be exactly four digits. An empty line SHALL show `CANCELLED` and add nothing. Any other input SHALL show `YEAR MUST BE 4 DIGITS` and ask for the year again, without leaving the program.

#### Scenario: Empty year cancels
- **WHEN** the user types `A`, a name, an artist, and then an empty line at `YEAR?`
- **THEN** the screen shows `CANCELLED`, no album is added, and the `>` prompt appears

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
- **WHEN** the generator has stopped, the user has added one album by hand sized from `M`'s free-byte count to leave fewer than 5 bytes free (an album takes name length + artist length + 3 bytes, plus 33 for each 32-character track), and the user then types `A`
- **THEN** the screen shows `CATALOGUE FULL` and the `>` prompt, with no `NAME?` prompt

#### Scenario: Pool fills during an add
- **WHEN** the generator has stopped with `CATALOGUE FULL`, and the user adds an album by hand with long track titles until the pool runs out
- **THEN** the screen shows `CATALOGUE FULL - ALBUM NOT ADDED`, the album count is unchanged, and `L` doesn't show the album

### Requirement: List albums
The `L` command SHALL show one line per album, in the order added: the album number right-aligned in 3 columns, the year, the name cut to 16 characters, and the artist cut to 13 characters, in 39 columns at most. With no albums it SHALL show `NO ALBUMS`. Long lists SHALL page as the Paging requirement describes.

#### Scenario: List with albums
- **WHEN** `ABBEY ROAD` by `THE BEATLES` (1969) and `THE DARK SIDE OF THE MOON` by `PINK FLOYD` (1973) have been added, in that order, and the user types `L`
- **THEN** two lines appear, `  1 1969 ABBEY ROAD       THE BEATLES` then `  2 1973 THE DARK SIDE OF PINK FLOYD`, then the `>` prompt

#### Scenario: Long artist is cut in the list
- **WHEN** an album by `ORCHESTRAL MANOEUVRES IN THE DARK` has been added and the user types `L`
- **THEN** its line shows the artist as `ORCHESTRAL MA`

#### Scenario: List when empty
- **WHEN** no albums have been added and the user types `L`
- **THEN** the screen shows `NO ALBUMS` and the `>` prompt

### Requirement: Show an album
The `S` command SHALL ask `ALBUM NUMBER?` and show that album's name and year on one line, its artist in full on the next, then its tracks numbered from 1, one per line. An album with no tracks SHALL show `NO TRACKS`. A long track list SHALL page as the Paging requirement describes.

#### Scenario: Show an album's tracks
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES` (1969) with tracks `COME TOGETHER` and `SOMETHING`, and the user types `S` then `1`
- **THEN** the screen shows `ABBEY ROAD (1969)`, then `THE BEATLES`, then ` 1 COME TOGETHER`, then ` 2 SOMETHING`, then the `>` prompt

#### Scenario: Show an album with no tracks
- **WHEN** the user shows an album that has no tracks
- **THEN** its name and year appear, then its artist, then `NO TRACKS`

#### Scenario: Long track list pages
- **WHEN** the user shows an album with more than 20 tracks, such as a generated one with 40
- **THEN** after 22 lines `-- SPACE FOR MORE --` appears, and SPACE shows the remaining tracks, then the `>` prompt

### Requirement: Album number validation
At `ALBUM NUMBER?`, anything other than the number of an existing album SHALL show `NO SUCH ALBUM` and return to the `>` prompt, without leaving the program.

#### Scenario: Number out of range
- **WHEN** 2 albums exist and the user types `S` then `3`
- **THEN** the screen shows `NO SUCH ALBUM` and the `>` prompt

#### Scenario: Not a number
- **WHEN** the user types `S` then `A`
- **THEN** the screen shows `NO SUCH ALBUM` and the `>` prompt

#### Scenario: Number too large for the machine
- **WHEN** the user types `S` then `99999`
- **THEN** the screen shows `NO SUCH ALBUM` and the `>` prompt, and the program keeps running

### Requirement: Quit
The `Q` command SHALL print `GOODBYE` on its own line and then end the program. Albums not saved with `W` are lost. What 4T shows after the program ends is outside this requirement.

#### Scenario: Quit returns to 4T
- **WHEN** the user types `Q` and ENTER
- **THEN** the screen shows `GOODBYE`, then 4T returns to its editor `>`, possibly via `Run?`

### Requirement: Track count limit
An album SHALL hold at most 40 tracks. After the 40th track the program SHALL show `ALBUM FULL` and finish adding the album without asking for more tracks.

#### Scenario: Last track ends entry
- **WHEN** the user enters 40 track titles while adding an album
- **THEN** the screen shows `ALBUM FULL`, then `ADDED ALBUM n`, with no 41st track prompt

### Requirement: Paging
Output that would run past 22 lines SHALL pause after each 22 lines with `-- SPACE FOR MORE --`. SPACE SHALL show the next page, without ENTER. Any other key SHALL stop the output and return to the `>` prompt, except within `M`, where it SHALL end only the current section and `M` SHALL go on to its next prompt. A single press of SPACE, even held for a moment, SHALL turn one page.

#### Scenario: Next page on SPACE
- **WHEN** there are 30 albums and the user types `L`
- **THEN** 22 lines appear, then `-- SPACE FOR MORE --`. After pressing SPACE once, the remaining 8 lines appear, then the `>` prompt.

#### Scenario: Exactly one page has no pause
- **WHEN** there are exactly 22 albums and the user types `L`
- **THEN** 22 lines appear, then the `>` prompt, with no `-- SPACE FOR MORE --`

#### Scenario: Held SPACE turns one page
- **WHEN** the pool holds more than 352 bytes, so its dump runs past two pages, the user types `M`, answers `DUMP FROM BYTE?` with `1`, and holds SPACE for about a second at the dump's first pause
- **THEN** only the next page appears, and the dump pauses again with `-- SPACE FOR MORE --`

#### Scenario: Stop on another key
- **WHEN** the listing shows `-- SPACE FOR MORE --` and the user presses `Q`
- **THEN** the listing stops and the `>` prompt appears

### Requirement: Memory summary
The `M` command SHALL first show where the text pool and index sit in memory (in hex), how many pool bytes are used and free out of the total, and how many albums there are out of the maximum. It SHALL then show the index, paged: one line per album with its number, its start position in the pool, its year and its byte count.

#### Scenario: Summary and index
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES` (1969) with tracks `COME TOGETHER` and `SOMETHING`, and the user types `M`
- **THEN** the summary shows 48 pool bytes used, 14452 free, and 1 album, and the index shows album 1 starting at 1, year 1969, 48 bytes

### Requirement: Pool dump
After the index, `M` SHALL ask `DUMP FROM BYTE?`. A position from 1 to the last byte used SHALL show the pool from there to the last byte used, paged, 8 bytes per line: the memory address and the bytes in hex, then the same bytes as characters, with non-printing bytes shown as `.`. An empty line SHALL skip the dump. Any other answer SHALL show `NO SUCH BYTE` and skip the dump.

#### Scenario: Dump of the pool
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES`, and the user types `M` and answers `DUMP FROM BYTE?` with `1`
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
- **THEN** the screen shows `GENERATED 5`, and `L` then lists 5 albums with years from 1950 to 2025

#### Scenario: Generate until full
- **WHEN** the user asks to generate more albums than fit
- **THEN** generation stops at the first album that doesn't fit, the screen shows `CATALOGUE FULL` and the number actually generated, and no partial album is kept

#### Scenario: Bad generate count
- **WHEN** the user answers `GENERATE HOW MANY?` with `0`, `A`, or `99999`
- **THEN** the screen shows `BAD NUMBER`, nothing is generated, and the `>` prompt appears

#### Scenario: Skip a long index
- **WHEN** the index pauses with `-- SPACE FOR MORE --` and the user presses `Q`
- **THEN** the index stops and `M` goes on to `DUMP FROM BYTE?`

### Requirement: Tape file name
`W` and `R` SHALL ask `FILE NAME (MUSICCAT)?`. An empty line SHALL use the name `MUSICCAT`. A longer name SHALL be cut to its first 8 characters, and a shorter one SHALL be used as typed. Names containing a space are outside this requirement.

#### Scenario: Default name
- **WHEN** the user types `W` and then presses ENTER alone at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING MUSICCAT`

#### Scenario: Name typed
- **WHEN** the user types `W` and then `ROCK` at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING ROCK`

#### Scenario: Long name is cut
- **WHEN** the user types `W` and then `COLLECTION` at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING COLLECTI`

### Requirement: Save to tape
The `W` command SHALL save every album to tape under the chosen name, then show `SAVED n ALBUMS`, where n is the album count. The save SHALL hold only the part of the text pool in use. Saving SHALL leave the albums in memory unchanged.

#### Scenario: Save a catalogue
- **WHEN** 2 albums have been added, and the user types `W`, presses ENTER at the name prompt, and records when `↓ RECORD.PLAY` appears
- **THEN** the screen shows `WRITING MUSICCAT`, then `SAVED 2 ALBUMS`, then the `>` prompt, and `L` still lists the 2 albums

#### Scenario: Save an empty catalogue
- **WHEN** no albums have been added and the user saves with `W`
- **THEN** the screen shows `SAVED 0 ALBUMS`, then the `>` prompt

### Requirement: Load from tape
The `R` command SHALL load the catalogue saved under the chosen name, replacing every album in memory without asking, then show `LOADED n ALBUMS`, where n is the album count loaded. The loaded albums SHALL list, show and dump exactly as they did when saved.

#### Scenario: Load after a restart
- **WHEN** a 2-album catalogue was saved as `MUSICCAT`, the program has been run again, the user has generated 5 albums with `M` so the pool in memory no longer holds the saved albums, and then types `R`, presses ENTER at the name prompt, and plays that tape when `↓ PLAY` appears
- **THEN** the screen shows `LOADED 2 ALBUMS`, then the `>` prompt, and `L` and `S` show both albums with the same names, artists, years and tracks as before the save

#### Scenario: Load replaces the albums in memory
- **WHEN** 1 album has been added by hand, and the user loads a 2-album catalogue with `R`
- **THEN** the screen shows `LOADED 2 ALBUMS`, and `L` lists only the 2 albums from tape

#### Scenario: Full catalogue round trip
- **WHEN** the generator has filled the catalogue (`CATALOGUE FULL`), the user notes `M`'s summary and the last line of `L`, saves with `W`, quits, and runs the program again. Then, so that the pool holds different bytes, the user adds one album by hand, generates until `CATALOGUE FULL` again, and loads with `R`.
- **THEN** `M`'s summary shows the same bytes used and album count as before the save, and the last line of `L` is the same as before the save

### Requirement: Loaded data check
After a load, the album count SHALL be from 0 to 200, the pool's used count from 0 to the pool size, and the albums' start positions SHALL begin at 1 and increase, with the last one leaving room for the smallest album (5 bytes) within the used pool. With no albums, the used count SHALL be 0. If any check fails, the catalogue SHALL be emptied and `BAD TAPE - CATALOGUE EMPTIED` shown instead of `LOADED n ALBUMS`.

#### Scenario: A file that isn't a catalogue
- **WHEN** the user types `R`, enters `PROBEDAT` at the name prompt, and plays the tape probe's saved file
- **THEN** the screen shows `BAD TAPE - CATALOGUE EMPTIED`, then the `>` prompt, and `L` shows `NO ALBUMS`
