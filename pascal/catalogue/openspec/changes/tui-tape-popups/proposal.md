# Proposal

## Why

`W` and `R` still run in line mode. They clear the list, ask `FILE NAME (MUSICCAT)?` at the top of a blank screen, print 4T's tape messages and the result as plain lines, and end at `PRESS A KEY`. This is change 3 of the TUI's stage 2. It puts saving and loading in a popup over the list, framed like the album popup, so all of the catalogue's commands except `A`, `M` and `H` now work in full-screen form.

## What Changes

- **BREAKING: `W` and `R` open a tape popup instead of running in line mode.**
  - **The frame:** the same as the album popup's, covering rows 1 to 23 with `+`, `-` and `!`. Row 0's top bar stays, with its counter. Row 24 is blank while the popup is open.
  - **Inside:** row 2 shows the title, `SAVE TO TAPE` or `LOAD FROM TAPE`. Row 4 asks `FILE NAME (MUSICCAT)?`, and the name is typed there. The name rules don't change: ENTER alone uses `MUSICCAT`, a longer name is cut to 8 characters, and there's no way to cancel.
  - **Typing:** the name is still read with `READLN`. The cursor keys can still move the cursor around the screen while typing (*Confirmed* in `screenprobe`). Change 4's own field editor can replace this later.
- **4T's tape messages land inside the popup.** Before the transfer, the cursor is put on row 5, so the messages start at row 6, column 0. A save shows `WRITING name`, sometimes after `↓ RECORD.PLAY`. A load shows `↓ PLAY`, `Found name`, a blank row and `Loading`. During the transfer, the messages overwrite the frame's left side on those rows.
- **After the transfer, the popup's inside is redrawn whole.** That removes 4T's messages and repairs the frame, which the owner chose over leaving them on screen:
  - Row 4 shows `FILE NAME name`, with the name that was used.
  - Row 6 shows the result: `SAVED n ALBUMS`, `LOADED n ALBUMS` or `BAD TAPE - CATALOGUE EMPTIED`.
  - Row 24 shows `PRESS A KEY`. One press, even held for a moment, closes the popup.
- **The selection after closing** is unchanged from today. `W` keeps the selected album, and a load with albums selects album 1.
- **The popup opens when the key is released,** as `H` and the other line-mode commands do. A held `W` mustn't type `W`s into the name. Also, drawing while a key is held is the suspected cause of #63, where a held `S` opens the album popup and its release closes it again.
- **Line mode** is left with `A`, `M` and `H`.

**Out of scope:**
- **A field editor for the name,** with the cursor kept inside the field. That's change 4.
- **Cancelling a save or load,** at the name or during the transfer. What SHIFT+BREAK does during `TOUT` or `TIN` is **unverified**.
- **Keeping 4T's messages on screen** after the transfer, or moving them away from column 0. 4T places them, and the program can't read them back.
- **What `TIN` does when no record on the tape has the name.** It's **unverified**, and nothing in this change depends on it.
- **The held-key bug in the album popup** (#63), and scrolling the album popup by a page. Both are on the backlog.
- **Graphics frames, colour and inverse.** The owner wants plain ASCII.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`:
  - **Modified:**
    - Line-mode commands: `W` and `R` leave line mode.
    - Tape file name: the prompt sits in the popup.
    - Save to tape and Load from tape: the result shows in the popup, then `PRESS A KEY`.
    - Loaded data check: `BAD TAPE` shows in the popup.
    - Selection after a command: it covers the tape popup.
  - **Added:** Tape popup, which covers the frame, the layout, opening on release, and closing.

## Impact

- **`pascal/catalogue/catalogue.pas`:**
  - New: the tape popup, built from the album popup's row procedures. That covers the title, the name row, the result row, placing the cursor for 4T's messages, and the redraw after the transfer.
  - `SAVETAPE` and `LOADTAPE` stop printing their own results.
  - `W` and `R` leave the line-mode wrapper and `RUNCOMMAND`.
  - The globals, the tape layout and the tapes themselves don't change, so existing tapes load as before.
- **Memory:** the code and source text grow, and so does the symbol table, by about 14 bytes per new name.
  - At `689b2d6` the development build had 3416 bytes of room for its pool, giving a pool of 3000. The development steps need 2000.
  - This change could push the pool below 2000. If it does, the tape steps and the steps that generate albums move to the release build. See the design's Risks.
- **`pascal/catalogue/catalogue.md`:** the command table, the save and load steps, and the "Loading a built tape" steps change to use the popup.
- **`pascal/CLAUDE.md`:** the new End Address, the symbol table size and the development `POOLSIZE`. Also whether 4T's messages landed on the rows expected, and where the cursor is after `READLN` inside the popup.
- **Unchanged:** `tools/albums2mzf` and its tapes. The `album-tape-builder` spec's load scenarios still hold, with `R`'s prompt now in the popup.
