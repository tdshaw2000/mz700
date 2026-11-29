# Spec Delta

## MODIFIED Requirements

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

### Requirement: Quit
The `Q` command SHALL print `GOODBYE` on its own line and then end the program. Albums not saved with `W` are lost. What 4T shows after the program ends is outside this requirement.

#### Scenario: Quit returns to 4T
- **WHEN** the user types `Q` and ENTER
- **THEN** the screen shows `GOODBYE`, then 4T returns to its editor `>`, possibly via `Run?`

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

## ADDED Requirements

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
