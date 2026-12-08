# Proposal

## Why

`S` still runs in line mode: it clears the list, prints the album as plain lines, pages long track lists with `-- SPACE FOR MORE --`, and ends at `PRESS A KEY`. To look at the next album you go back to the list, move, and press `S` again. This is change 2 of the TUI's stage 2. It turns showing an album into a popup over the list, where you can step through albums and scroll a long track list without leaving it.

## What Changes

- **BREAKING: `S` opens a popup instead of a line-mode screen.** ENTER opens it too. With no albums, both do nothing.
  - **A plain frame** of `+`, `-` and `|` covers rows 1 to 23, the whole width. Row 0's top bar stays, with its counter.
  - **`|` (code 124) is unverified on the MZ-700's screen:** codes `7B`–`7F` weren't identified by the screen probe. The first manual test step records what it shows. If it isn't a vertical bar, a follow-up PR changes the side character to `!` (code 33, inside the confirmed range 32–95) in the program and the spec.
  - **Inside:** the name, artist and year, each on its own row and in full. A row shows `TRACKS f-l OF n`, or `NO TRACKS`. Then up to 17 tracks, numbered as now.
  - **Row 24** shows the popup's keys, `</> ALBUM  UP/DOWN TRACKS  ENTER CLOSE`, in place of the list's bottom bar.
- **Cursor left and right show the previous and next album** in the popup. The selection and the top bar's counter follow, and the track list starts again at track 1. They stop at the first and last album.
- **Cursor up and down scroll the track list** one track per press, when the album has more than 17 tracks. They stop at the first and last track.
- **ENTER or SHIFT+BREAK closes the popup.** The list is redrawn with the album last shown selected, on its page.
- **Held keys act once,** as on the list. A held ENTER that opened the popup doesn't close it.
- **Other keys are ignored in the popup,** including the command letters and `Q`.
- **BREAKING: `S` no longer pages.** Paging (`-- SPACE FOR MORE --`) is now used only by `M`.
- **Help** shows `S/ENTER  SHOW THE SELECTED ALBUM`.

**Out of scope:**
- **Graphics-character frames, colour and inverse.** The owner chose a plain frame. A graphics frame needs a probe of codes `80`–`FF` first, and would then change only the frame's characters.
- **Popups for the tape commands and for adding,** and the program's own field editor. Those are changes 3 and 4.
- **Faster redraws,** such as rewriting only the characters that change. Whether the popup feels slow is measured by eye first.
- **Restoring only the rows the popup covered** when it closes. Closing redraws the list in full, as a page change does.
- **Keys beyond those listed:** HOME, CLR, lowercase letters, and jumping by a page of tracks.
- **Moving the catalogue's other messages into constants** (backlog refactor).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`:
  - **Modified:** Show an album (now the popup), Line-mode commands (`S` leaves the list), Help (`S/ENTER`), Paging (now only within `M`; its `S` examples move to `M`).
  - **Added:** Browsing albums in the popup, Scrolling the track list, Closing the popup.

## Impact

- **`pascal/catalogue/catalogue.pas`:**
  - New: the frame, the popup's rows, its key loop, browsing and scrolling.
  - Removed: the line-mode `SHOWALBUM` and `SHOWTRACKS`, and `S`'s route through the line-mode wrapper.
  - The popup's state (the album shown, the first track shown) lives in locals. So the globals, the tape layout, `memprobe` and `tapeprobe` don't change, and existing tapes load as before.
  - The code grows, by an amount to be measured. Inside 4T that comes out of the development build's stack headroom (1797 bytes at `a01e127`), so its `POOLSIZE` may need lowering. The symbol table (3600 bytes now) may need to grow.
- **`pascal/catalogue/catalogue.md`:** the command table, the showing steps and the paging steps change. New steps cover the popup.
- **`pascal/CLAUDE.md`:** the new End Address, the symbol table size, the development `POOLSIZE`, and how fast the popup draws, browses and scrolls.
- **Unchanged:** `tools/albums2mzf` and its tapes, and the `album-tape-builder` spec, whose scenarios still hold: `S` shows the tracks, now in the popup.
