# Design

## Context

- The list screen (`tui-list-screen`, `a01e127`) gives us the pieces this change builds on:
  - `MOVETO` (home, then down and right codes)
  - `DRAWLIST` and `DRAWCOUNTER`
  - `WAITFORKEY` and `WAITRELEASE`
  - the key loop in `LISTSCREEN`
  - `WRITEFIELD`, which writes one pool field, cut or padded to a width
- `S` currently runs through the line-mode wrapper into `SHOWALBUM` and `SHOWTRACKS`, which page with `STARTLINE`.
- **Confirmed** facts this design relies on (all in `pascal/CLAUDE.md`):
  - **Key codes under `(*$C-*)`:** cursor left 20, right 19, up 18, down 17. ENTER gives 102 and SHIFT+BREAK 100.
  - **The cursor wraps:** after a character in column 39, the next one goes to column 0 of the next row.
  - **Writing row 24, column 39 scrolls the screen.**
  - **Speed:** about 0.75 ms per character sent, cursor codes included.
- **Memory:** inside 4T, the development build has 1797 bytes of stack headroom, with `POOLSIZE=10000` and a 3600-byte symbol table. The release build is the standalone `T` program, with about 29 KB spare.

## Goals / Non-Goals

**Goals:**
- Open, browse and scroll quickly enough to feel interactive: each well under a second.
- Change no global, so the tape format, `memprobe` and `tapeprobe` stay as they are.

**Non-Goals:**
- A general window layer that saves and restores what's under a popup. Closing redraws the list.
- Sharing code with the tape and add popups to come. They'll take what fits from here.

## Decisions

**1. The popup's rows are written whole, in sequence, from column 0.**
- Each row inside the frame is written as 40 characters: `!`, a space, 36 characters of content padded with spaces, a space, `!`. The cursor wraps to the next row's column 0, so a run of rows needs one `MOVETO` at its start and no cursor codes after that.
- **Costs, at 0.75 ms a character** (estimates, to be checked by eye):
  - **Opening** writes rows 1 to 23 (920 characters) and the row-24 bar (38): about 0.7 s.
  - **Browsing** rewrites rows 2 to 22 (840): about 0.65 s.
  - **Scrolling** rewrites rows 5 to 22 (720): about 0.55 s.
- **Why:** a `MOVETO` to column 39 costs up to 39 cursor-right codes, more than the row itself. Writing whole rows also means no cell keeps stale text from a longer name, artist or title.
- **Alternatives:**
  - Writing only each field's characters would be faster for short text, but it has to blank what the previous album left behind, which means tracking old lengths per row.
  - Drawing the `!` edges once and rewriting only the interiors costs a `MOVETO` per row.
  - Either can replace this later, inside the row writers, without changing the spec.
- **Row 23's last `+` is in column 39,** so the cursor wraps to row 24, column 0. That isn't the bottom-right cell, so it shouldn't scroll. That's inferred, and the Show an album scenario's "doesn't scroll" checks it.

**2. Layout `CONST`s.**
- `POPUPTOP=1`, `NAMEROW=2`, `TRACKINFOROW=5`: the rows a redraw starts from. The rows below each follow in sequence (decision 1), so they need no constants of their own.
- `SHOWNTRACKS=17`
- `POPUPWIDTH=36` for the content width
- The texts the padding has to count are constants, each with its length: `NOTRACKSTEXT` (9), `TRACKSTEXT` (7, `TRACKS `) and `OFTEXT` (4, ` OF `), plus `RANGESEPARATOR` (`-`).
- The scroll position is the local `FIRST`. The constants are named `TRACKINFOROW` and `SHOWNTRACKS` rather than `FIRSTTRACKROW`, which would clash in its first 10 characters with a name like `FIRSTTRACK`.
- the frame characters `FRAMECORNER='+'`, `FRAMEEDGE='-'`, `FRAMESIDE='!'`
  - `+` (43), `-` (45) and `!` (33) are in the confirmed range 32–95. The plan was `|` (124), but it shows as a checkerboard graphic on the MZ-700, not a pipe (seen by the owner at `689b2d6`).
- The row-24 text is the constant `POPUPBAR`, 38 characters long, so it never writes column 39 and exactly covers the list's 38-character bar.
- The edge is `+`, `-`, `POPUPWIDTH` × `-`, `-`, `+`: the same shape as a content row, so the width needs no extra literal.
- **Why:** a graphics frame later only needs these three characters changed. Every limit lives in one place.

**3. Row writers.**
- **One procedure each** writes the content of a row:
  - a pool field, padded with `WRITEFIELD(...,POPUPWIDTH,TRUE)`
  - the year
  - the `TRACKS f-l OF n` or `NO TRACKS` line
  - a track: number, space, title padded to 33
  - a blank row
- **A wrapper** writes the `| ` before the content and the ` |` after it.
- **The year and `TRACKS` rows** are padded by counting the characters written. Each number's width comes from a small `DIGITS(N)` function, so `WRITE(N:1)` and the padding agree.
- **Why:** row content is the only part that differs, and it keeps each procedure doing one thing.

**4. Finding the tracks to show.**
- From `ALBUMSTART[NUMBER]`, step over the name and artist (position + length + 1 each). Read the track count, then step over `FIRST`−1 titles.
- **Why:** the pool stores fields one after another with length bytes, and nothing indexes the tracks. That's at most 39 steps, so it costs nothing next to the drawing.

**5. The popup's key loop.**
- `SHOWPOPUP(VAR SELECTED)` draws the whole popup and waits for the opening key's release. It then loops on `WAITFORKEY`, with a `WAITRELEASE` after each key, as `LISTSCREEN` does.
  - **Left and right** change `SELECTED` within 1 to `ALBUMCOUNT`. They reset `FIRST` to 1, redraw rows 2 to 22 and call `DRAWCOUNTER`.
  - **Up and down** change `FIRST` within 1 to the track count − 16, when the count is over 17, and redraw rows 5 to 22.
  - **ENTER or SHIFT+BREAK** ends the loop, and `DRAWLIST(SELECTED)` shows the list again.
  - **Any other key** does nothing.
- `FIRST` is a local. `SELECTED` is `LISTSCREEN`'s local, passed by reference.
- **Why:** the same held-key handling the list already uses, which is *Confirmed* to act once per press. Locals keep the globals unchanged.
- The `INCH` code for cursor right is the same 19 as the `CURSORRIGHT` output code, so the `CONST` serves both, as `CURSORUP` and `CURSORDOWN` already do. A new `CURSORLEFT=CHR(20)` joins them. `ENTERKEY=CHR(102)` and `BREAKKEY=CHR(100)` are new.

**6. `S` leaves line mode.**
- In `LISTSCREEN`, `S` or ENTER with `ALBUMCOUNT>0` calls `SHOWPOPUP`.
- `ISLINECOMMAND` and `RUNCOMMAND` lose their `S` branches. `RUNCOMMAND` then no longer needs the selection, so its `SELECTED` parameter goes.
- `SHOWALBUM` and `SHOWTRACKS` are deleted.
- `SHOWHELP`'s `S` line becomes `S/ENTER  SHOW THE SELECTED ALBUM`.
- Paging (`RESETPAGE`, `STARTLINE`, `WAITFORPAGE`) stays for `M`.
- **Why:** no dead code. The deleted procedures also give back some of the code and symbol table space the popup takes.

**7. Builds and memory.**
- The development `POOLSIZE` is set again from the first compile, by `catalogue.md`'s existing rule: at most 63156 − the End Address, rounded down to a multiple of 500. What's new is setting it again from every first compile.
- The symbol table starts at 3600. If the compile gives `No Table Space`, reload 4T and answer 100 more each time, as `catalogue.md` already says.
- The release `POOLSIZE` stays at 14500, so tapes and `albums2mzf` don't change.

## Risks / Trade-offs

- **[Redraws feel slow]** About 0.55 to 0.7 s per key is estimated. The list's page change, at 1 to 1.5 s, was acceptable to the owner. → If the owner finds browsing or scrolling too slow, a follow-up writes only the changed characters (see decision 1's alternatives).
- **[The development build no longer fits]** The popup adds code, minus the two deleted procedures. If the headroom rule leaves a pool too small for the manual test, which needs about 25 generated albums to reach the second page and a 40-track album, → the development `POOLSIZE` drops in 500s. Any step that can't fit moves to the release section.
- **[`|` doesn't show as a vertical bar]** It didn't: code 124 shows as a checkerboard graphic on the MZ-700, not a pipe (seen by the owner at `689b2d6`). → `FRAMESIDE` is now `!` (33, confirmed), in the program and the spec. Nothing else changed.
- **[Keys pressed during a redraw are lost]** → Accepted, as on the list. Each key waits for its release, so the next press after a redraw is read.
- **[The wrap from row 23 to row 24 scrolls]** That's inferred not to happen, see decision 1. → The first open in the manual test checks it. If it scrolls, row 23 is written without its last `+`, and that cell is written last with a `MOVETO`.
- **[A tape's track title holds codes outside 32–95]** → `WRITEFIELD` writes them as stored, as the old `S` did. `albums2mzf` already limits its tapes to safe characters.

## Migration Plan

- Tapes, the globals and the release `POOLSIZE` don't change, so every existing tape loads as before.
- `git checkout a01e127 -- pascal/catalogue/catalogue.pas` brings back the line-mode `S` if needed.
