# Proposal

## Why

The catalogue is driven by typing a letter and ENTER at a `>` prompt, and you need `L` to see what's there and a number to look at one album. The owner wants a full-screen text UI instead. This is the first step: the album list becomes the main screen, and you choose an album with the cursor keys.

The screen probe (#49, #50) has confirmed what this needs: cursor positioning through `WRITE`, the cursor keys through `INCH`, and how fast a redraw is. It also showed what isn't possible (colour, inverse) and what to avoid (the bottom-right cell, code 16).

## What Changes

- **BREAKING: the command prompt goes.** The program starts on a full-screen album list. Commands are single keys, with no ENTER.
  - **Top bar (row 0):** `A ADD  S SHOW  M MEMORY`, with the counter `n OF m` at the right.
  - **List (rows 1–23):** one album per row, in the format `L` used, with the selected row marked by `>` in column 0. The list holds 23 albums per page.
  - **Bottom bar (row 24):** `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`. The bar never writes column 39, because that cell scrolls the screen.
  - With no albums, the list shows `NO ALBUMS`.
- **Cursor up and down move the selection** one album per press.
  - Moving within a page changes only the two `>` markers and the counter.
  - Moving past the bottom or top of the page shows the next or previous page.
  - The selection stops at the first and last album, with no wrap.
- **BREAKING: `L` goes,** because the list is always on screen.
- **BREAKING: `S` shows the selected album.** The `ALBUM NUMBER?` prompt goes, and with it `NO SUCH ALBUM`.
- **`A`, `S`, `M`, `W`, `R` and `H` run as they do now ("line mode"),** on a cleared screen. Each then shows `PRESS A KEY`, and a key brings back the list.
  - `A` that adds an album selects it.
  - `R` selects album 1.
- **`Q` clears the screen and shows `GOODBYE`.**
- **Other keys are ignored.** `UNKNOWN COMMAND` goes.
- **Help** lists the keys of the new screen, including UP/DOWN.
- **The program is compiled with `(*$C-*)`,** so that SHIFT+BREAK reaches the program as a key for the popups to come. As a result, 4T can no longer pause the run.
- **Two builds:**
  - **Release:** the standalone `T` build, with the 14500-byte pool. The tape format doesn't change.
  - **Development:** the same source with a smaller `POOLSIZE`, typed into the 4T editor before compiling. It's used for most of the manual test. **Its tapes must never be loaded into the release build, or the other way round.**

**Out of scope:**
- **Popups:** for showing an album, for the tape commands and for adding. Those come in later changes, along with the album browsing with left and right.
- **Colour, inverse and graphics-character frames** (owner: a future enhancement).
- **The program's own field editor.** The line-mode commands still use `READLN`.
- **A new `M` screen.** `M` runs in line mode, unchanged.
- **Keys beyond up, down and the command letters:** HOME, CLR, left, right, ENTER, and lowercase letters.
- **Moving the catalogue's other messages into constants.** That's a separate refactor in the backlog.
- **The two screen probe oddities still unexplained:** the grid's one-row shift, and `READLN` rereading an old entry. Neither affects this change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`:
  - **Added:** Album list screen, Moving the selection, Line-mode commands.
  - **Removed:** Command prompt, List albums, Album number validation.
  - **Modified:**
    - Help, Quit, Show an album
    - Paging, where the `L` examples move to `S` and `M`
    - scenarios that mention the `>` prompt or `L`: Add an album, Year validation, Catalogue limit, Test data generator, Save to tape, Load from tape, Loaded data check

## Impact

- **`pascal/catalogue/catalogue.pas`:**
  - The screen code is new: cursor positioning, the bars, the list, the selection and the key loop.
  - The prompt loop, `LISTALBUMS` and the album number prompt go.
  - The selection state lives in locals, not globals, so the tape layout and the globals that `memprobe` and `tapeprobe` mirror don't change.
  - Estimated growth: about 3–4 KB of source text and code combined, to be measured. That takes the End Address (`BE10` now) past the lowest global (`C411`), so the release build can't run inside 4T. That's why there's a development build.
- **`pascal/catalogue/catalogue.md`:** the manual test is rewritten.
  - Most steps use the development build.
  - A release section covers the standalone build, the tape round trip, a host-built tape, and filling the 14500-byte pool.
  - The development build's `POOLSIZE` line goes into "Getting it into 4T".
- **`pascal/CLAUDE.md`:** the new End Address, and whether the 3000-byte symbol table is still enough. Tapes already work in the standalone build (*Confirmed* before this change, #54). The release steps check they still do.
- **Unchanged:** `tools/albums2mzf` and its tapes, because the release `POOLSIZE` stays at 14500.
