## MODIFIED Requirements

### Requirement: Line-mode commands
The keys `A`, `M` and `H` SHALL each clear the screen, run their command from the top of the screen as their own requirements describe, then show `PRESS A KEY`. One key press, even held for a moment, SHALL then show the list again, with no further command run.

#### Scenario: Help and back
- **WHEN** the list is showing, the user presses `H`, and then presses SPACE at `PRESS A KEY`
- **THEN** the screen clears and shows the help, then `PRESS A KEY`, and after SPACE the list is shown again with the same album selected

#### Scenario: Held key at the end of a command
- **WHEN** the user holds `H` at `PRESS A KEY` after the help
- **THEN** the list is shown once, and the help doesn't run again

### Requirement: Selection after a command
After `A` adds an album, that album SHALL be selected. After `R` loads a catalogue with albums, album 1 SHALL be selected. After any other command, including `W`, the selection SHALL stay the same album. Closing the album popup SHALL select the album last shown, as the Closing the popup requirement describes. When albums exist and none was selected, album 1 SHALL be selected. The list SHALL show the page holding the selected album.

#### Scenario: New album is selected
- **WHEN** 30 albums exist, album 1 is selected, and the user adds an album with `A`
- **THEN** after `PRESS A KEY` the list shows albums 24 to 31, with album 31 selected and the counter showing 31 OF 31

#### Scenario: First album after the first add
- **WHEN** the catalogue is empty and the user adds an album with `A`
- **THEN** after `PRESS A KEY` the list shows the album on row 1 with the `>`, and the counter shows 1 OF 1

#### Scenario: Save keeps the selection
- **WHEN** 2 albums exist, album 2 is selected, and the user saves with `W` and presses a key at `PRESS A KEY`
- **THEN** the list shows both albums with album 2 still selected, and the counter shows 2 OF 2

### Requirement: Tape file name
`W` and `R` SHALL ask `FILE NAME (MUSICCAT)?` on row 4 of the tape popup, from column 2. An empty line SHALL use the name `MUSICCAT`. A longer name SHALL be cut to its first 8 characters, and a shorter one SHALL be used as typed. After the transfer, row 4 SHALL show `FILE NAME ` and the name used. Names containing a space are outside this requirement.

#### Scenario: Default name
- **WHEN** the user presses `W` and then presses ENTER alone at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING MUSICCAT`, and afterwards row 4 shows `FILE NAME MUSICCAT`

#### Scenario: Name typed
- **WHEN** the user presses `W` and then types `ROCK` at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING ROCK`, and afterwards row 4 shows `FILE NAME ROCK`

#### Scenario: Long name is cut
- **WHEN** the user presses `W` and then types `COLLECTION` at `FILE NAME (MUSICCAT)?`
- **THEN** the save shows `WRITING COLLECTI`, and afterwards row 4 shows `FILE NAME COLLECTI`

### Requirement: Save to tape
The `W` command SHALL save every album to tape under the chosen name, then show `SAVED n ALBUMS` on row 6 of the tape popup, where n is the album count. The save SHALL hold only the part of the text pool in use. Saving SHALL leave the albums in memory unchanged.

#### Scenario: Save a catalogue
- **WHEN** 2 albums have been added, and the user presses `W`, presses ENTER at the name prompt, and records when `↓ RECORD.PLAY` appears
- **THEN** the popup shows `WRITING MUSICCAT` during the save, then row 6 shows `SAVED 2 ALBUMS` and row 24 `PRESS A KEY`, and the list then still shows the 2 albums

#### Scenario: Save an empty catalogue
- **WHEN** no albums have been added and the user saves with `W`
- **THEN** row 6 shows `SAVED 0 ALBUMS` and row 24 `PRESS A KEY`, and the list then shows `NO ALBUMS`

### Requirement: Load from tape
The `R` command SHALL load the catalogue saved under the chosen name, replacing every album in memory without asking, then show `LOADED n ALBUMS` on row 6 of the tape popup, where n is the album count loaded. The loaded albums SHALL list, show and dump exactly as they did when saved.

#### Scenario: Load after a restart
- **WHEN** a 2-album catalogue was saved as `MUSICCAT`, the program has been run again, the user has generated 5 albums with `M` so the pool in memory no longer holds the saved albums, and then presses `R`, presses ENTER at the name prompt, and plays that tape when `↓ PLAY` appears
- **THEN** row 6 shows `LOADED 2 ALBUMS` and row 24 `PRESS A KEY`, and the list and `S` then show both albums with the same names, artists, years and tracks as before the save, with album 1 selected

#### Scenario: Load replaces the albums in memory
- **WHEN** 1 album has been added by hand, and the user loads a 2-album catalogue with `R`
- **THEN** row 6 shows `LOADED 2 ALBUMS`, and the list then shows only the 2 albums from tape

#### Scenario: Full catalogue round trip
- **WHEN** the generator has filled the catalogue (`CATALOGUE FULL`), the user notes `M`'s summary and the last album's row on the list, saves with `W`, quits, and runs the program again. Then, so that the pool holds different bytes, the user adds one album by hand, generates until `CATALOGUE FULL` again, and loads with `R`.
- **THEN** `M`'s summary shows the same bytes used and album count as before the save, and the last album's row is the same as before the save

### Requirement: Loaded data check
After a load, the album count SHALL be from 0 to 200, the pool's used count from 0 to the pool size, and the albums' start positions SHALL begin at 1 and increase, with the last one leaving room for the smallest album (5 bytes) within the used pool. With no albums, the used count SHALL be 0. If any check fails, the catalogue SHALL be emptied and row 6 of the tape popup SHALL show `BAD TAPE - CATALOGUE EMPTIED` instead of `LOADED n ALBUMS`.

#### Scenario: A file that isn't a catalogue
- **WHEN** the user presses `R`, enters `PROBEDAT` at the name prompt, and plays the tape probe's saved file
- **THEN** row 6 shows `BAD TAPE - CATALOGUE EMPTIED` and row 24 `PRESS A KEY`, and the list then shows `NO ALBUMS`

## ADDED Requirements

### Requirement: Tape popup
`W` and `R` on the list SHALL open a tape popup once the key is released, with or without albums. It SHALL keep row 0 and draw the album popup's frame on rows 1 to 23. Row 2 SHALL show `SAVE TO TAPE` or `LOAD FROM TAPE` from column 2, and row 24 SHALL be blank. 4T's tape messages SHALL appear from row 6 during the transfer. Afterwards the inside SHALL be redrawn without them, and row 24 SHALL show `PRESS A KEY`. One press, even held for a moment, SHALL close the popup.

#### Scenario: Save popup
- **WHEN** the list is showing and the user presses and releases `W`
- **THEN** row 0 is unchanged, rows 1 and 23 are the frame's edges, rows 2 to 22 have `!` in columns 0 and 39, row 2 shows `SAVE TO TAPE`, row 4 shows `FILE NAME (MUSICCAT)?` with the cursor after it, and row 24 is blank

#### Scenario: Load popup
- **WHEN** the list is showing and the user presses and releases `R`
- **THEN** the same popup appears, with row 2 showing `LOAD FROM TAPE`

#### Scenario: Held key opens once
- **WHEN** the user holds `W` for a moment, then lets go
- **THEN** the popup opens once, and no `W` appears after `FILE NAME (MUSICCAT)?`

#### Scenario: Tape messages inside the popup
- **WHEN** the user loads with `R` and plays the tape
- **THEN** during the load, `↓ PLAY`, `Found name`, a blank row and `Loading` appear on rows 6 to 9 from column 0, and the screen doesn't scroll

#### Scenario: Frame repaired after the transfer
- **WHEN** a save or load has finished
- **THEN** 4T's messages are gone, rows 2 to 22 have `!` in columns 0 and 39 again, row 2 still shows the title, and rows 3, 5 and 7 to 22 are blank inside the frame

#### Scenario: Close the tape popup
- **WHEN** the popup shows `PRESS A KEY` and the user holds SPACE for a moment
- **THEN** the list is shown once, with the selection as the Selection after a command requirement describes, and no command runs
