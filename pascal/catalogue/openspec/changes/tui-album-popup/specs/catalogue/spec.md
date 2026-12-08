## MODIFIED Requirements

### Requirement: Selection after a command
After `A` adds an album, that album SHALL be selected. After `R` loads a catalogue with albums, album 1 SHALL be selected. After any other line-mode command the selection SHALL stay the same album. Closing the album popup SHALL select the album last shown, as the Closing the popup requirement describes. When albums exist and none was selected, album 1 SHALL be selected. The list SHALL show the page holding the selected album.

#### Scenario: New album is selected
- **WHEN** 30 albums exist, album 1 is selected, and the user adds an album with `A`
- **THEN** after `PRESS A KEY` the list shows albums 24 to 31, with album 31 selected and the counter showing 31 OF 31

#### Scenario: First album after the first add
- **WHEN** the catalogue is empty and the user adds an album with `A`
- **THEN** after `PRESS A KEY` the list shows the album on row 1 with the `>`, and the counter shows 1 OF 1

### Requirement: Line-mode commands
The keys `A`, `M`, `W`, `R` and `H` SHALL each clear the screen, run their command from the top of the screen as their own requirements describe, then show `PRESS A KEY`. One key press, even held for a moment, SHALL then show the list again, with no further command run.

#### Scenario: Help and back
- **WHEN** the list is showing, the user presses `H`, and then presses SPACE at `PRESS A KEY`
- **THEN** the screen clears and shows the help, then `PRESS A KEY`, and after SPACE the list is shown again with the same album selected

#### Scenario: Held key at the end of a command
- **WHEN** the user holds `H` at `PRESS A KEY` after the help
- **THEN** the list is shown once, and the help doesn't run again

### Requirement: Help
The `H` command SHALL list each key with a short description, one per line, within 40 columns.

#### Scenario: Help lists the commands
- **WHEN** the user presses `H` on the list
- **THEN** eight lines appear, one each for `UP/DOWN`, `A`, `S/ENTER`, `M`, `W`, `R`, `H` and `Q`, with `UP/DOWN` shown as `UP/DOWN  SELECT AN ALBUM`, `S/ENTER` as `S/ENTER  SHOW THE SELECTED ALBUM`, `M` as `M  MEMORY DUMP`, `W` as `W  SAVE TO TAPE`, `R` as `R  LOAD FROM TAPE` and `Q` as `Q  QUIT (UNSAVED ALBUMS ARE LOST)`, then `PRESS A KEY`

### Requirement: Show an album
`S` or ENTER on the list SHALL open a popup showing the selected album, without clearing row 0. Rows 1 and 23 SHALL show a frame edge (`+`, 38 `-`, `+`) and rows 2 to 22 SHALL show `|` in columns 0 and 39. From column 2, row 2 SHALL show the name, row 3 the artist and row 4 the year, each in full. Row 5 SHALL show `TRACKS f-l OF n` (the first and last track shown, and the track count), or `NO TRACKS`. Rows 6 to 22 SHALL show up to 17 tracks, each as its number right-justified in 2 columns, a space and its title. Unused rows inside the frame SHALL be blank. Row 24 SHALL show `</> ALBUM  UP/DOWN TRACKS  ENTER CLOSE` and SHALL leave column 39 empty. A press held for a moment SHALL open the popup once and leave it open. With no albums, `S` and ENTER SHALL do nothing.

#### Scenario: Show an album's tracks
- **WHEN** album 1 is `ABBEY ROAD` by `THE BEATLES` (1969) with tracks `COME TOGETHER` and `SOMETHING`, it is selected, and the user presses `S`
- **THEN** row 0 is unchanged and the counter still shows album 1. Row 1 is the frame's top edge. The `|` at each side is code 124, which is **unverified** on the MZ-700's screen: record what it shows. From column 2, row 2 shows `ABBEY ROAD`, row 3 `THE BEATLES`, row 4 `1969`, row 5 `TRACKS 1-2 OF 2`, row 6 ` 1 COME TOGETHER` and row 7 ` 2 SOMETHING`. Rows 8 to 22 are blank between the `|` in columns 0 and 39. Row 23 is the frame's bottom edge, and row 24 shows `</> ALBUM  UP/DOWN TRACKS  ENTER CLOSE`. The screen doesn't scroll.

#### Scenario: ENTER opens the popup
- **WHEN** album 1 is selected and the user presses ENTER on the list
- **THEN** the same popup appears as for `S`

#### Scenario: Show an album with no tracks
- **WHEN** the user shows an album that has no tracks
- **THEN** rows 2 to 4 show its name, artist and year, row 5 shows `NO TRACKS`, and rows 6 to 22 are blank inside the frame

#### Scenario: Long track list pages
- **WHEN** the user shows an album with more than 17 tracks, such as a generated one with 40
- **THEN** row 5 shows `TRACKS 1-17 OF 40` and rows 6 to 22 show tracks 1 to 17, with no `-- SPACE FOR MORE --`. The rest are reached by scrolling, as the Scrolling the track list requirement describes.

#### Scenario: Full-length text
- **WHEN** the user shows an album whose name, artist and first track title are each 32 characters long
- **THEN** each shows in full: the name and artist end in column 33, the first track's title in column 36, and each `|` in column 39 is still in place

#### Scenario: Held key opens once
- **WHEN** the list is showing and the user holds ENTER for about a second
- **THEN** the popup opens and stays open

#### Scenario: Show with no albums
- **WHEN** the catalogue is empty and the user presses `S` or ENTER
- **THEN** nothing changes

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

## ADDED Requirements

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
