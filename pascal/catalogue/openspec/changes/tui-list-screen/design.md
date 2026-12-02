# Design

## Context

See proposal.md for the motivation. The screen facts this relies on are in `pascal/CLAUDE.md`, under "Screen output (`WRITE`)" and "Single-key input". All are *Confirmed* by `screenprobe` and the `keyprobe` rerun:

- `WRITE(CHR(22))` clears the screen and homes the cursor. 21 homes it, 17 moves it down and 19 right. Moving over text leaves the text alone.
- Writing row 24, column 39 scrolls the screen two rows. A 40-character row followed by `WRITELN` takes two rows.
- A full redraw of 23 positioned 40-character rows takes about 0.94 s, or about 0.75 ms per character.
- `INCH` gives cursor down 17 and up 18. A held key reads on every call, so even a quick press gives two or more readings.
- Under the default `C+`, SHIFT+BREAK pauses the run. Under `C-` it reaches `INCH` as 100.

The current program, at `5041a76` plus the probe PRs:
- It is 581 lines, with End Address `BE10` and a 3000-byte symbol table.
- Its lowest global is `C411`, leaving 1537 bytes of stack headroom.
- The main program loops on `READTEXT` and `RUNCOMMAND`.
- `LISTLINE` prints one album in 39 columns, followed by `WRITELN`.
- `SHOWALBUM` asks for a number.

## Goals / Non-Goals

**Goals:**
- Moving the selection within a page must feel instant, so it may write only a few characters.
- No new globals. The tape block and the `VAR` blocks that `memprobe` and `tapeprobe` mirror stay exactly as they are.
- The commands keep their bodies. Only how they are started and finished changes.
- Keep the code small. Every line costs about 43 bytes inside 4T.

**Non-Goals:**
- A general windowing layer. There's just enough here for the list. The popups will add what they need.
- Faster redraws, for example by skipping rows that haven't changed. Moving to another page is rare enough that about a second is acceptable.

## Decisions

**1. Cursor positioning: home, then cursor moves.**
- A `MOVETO(ROW, COLUMN)` procedure writes code 21, then `ROW` × 17, then `COLUMN` × 19.
- The codes are named `CONST`s. Rows and columns count from 0, as in `screenprobe`.
- **Why:** this is the only positioning `WRITE` offers, and it's confirmed.
- **Alternative: poking video RAM after `OUT (E3)`.** Faster, but most of the pool is hidden while video RAM is switched in. The owner ruled out anything fancy for now.

**2. Layout constants.**
- `TOPBARROW=0`, `FIRSTLISTROW=1`, `LISTROWS=23`, `BOTTOMBARROW=24`, `MARKERCOLUMN=0`, and `COUNTERCOLUMN=30`.
- The counter is written as `n:3, ' OF ', m:3`, so 2 of 3 prints as `  2 OF   3`. That's 10 characters, in columns 30 to 39 of row 0. It isn't written when there are no albums.
  - Its width is fixed, so rewriting it always covers the old digits.
  - Column 39 of row **0** is safe. Only row 24, column 39 scrolls the screen.
- The bottom bar text is 38 characters, written once at column 0 with no `WRITELN`.
- The rows of a page are written with `MOVETO`, then the marker, then the old list line.
  - A row is then up to 40 characters wide (the artist isn't padded), so it never has a `WRITELN` after it.
  - Writing column 39 of rows 1–23 wraps the cursor onto the next row, which is harmless.
- **Why `>` and not inverse:** `WRITE` can't do inverse or colour. The owner chose a plain look for now.

**3. `LISTLINE` loses its `WRITELN`.**
- The list's row writer writes the marker, then calls `LISTLINE`.
- `LISTALBUMS` and its paging loop go, because they were `LISTLINE`'s only other caller.
- **Why:** reuses the existing formatting, which the old `L` scenarios pinned down.

**4. The list's state is held in locals of one procedure, `LISTSCREEN`.**
- The main program becomes initialise → `LISTSCREEN` → `GOODBYE`.
- `LISTSCREEN` holds `SELECTED` (0 when there are no albums) and loops until `QUITTING`.
- The first album on the page is worked out from `SELECTED` when needed: `((SELECTED-1) DIV LISTROWS)*LISTROWS+1`.
- **Why:** new globals would sit below `QUITTING`. That wouldn't change the tape block, which runs from `ALBUMCOUNT` up. But it would put `memprobe` and `tapeprobe` out of step with the catalogue's `VAR` block, and `catalogue.md` requires them to match. Locals avoid that churn.
- `QUITTING` stays global, because it already is.

**5. Three kinds of redraw:**
- **Full:** clear (22), top bar, counter (only when there are albums), the page's rows (or `NO ALBUMS`), bottom bar. Used on entry, after every line-mode command, and when the page changes.
  - The screen is cleared first, so rows need no padding.
  - The worst case is 23 rows: about 1 s, plus the bars.
- **Move within a page:** `MOVETO(old row, 0)` and a space, then `MOVETO(new row, 0)` and `>`, then the counter. That's about 60 characters, including the cursor moves: under 0.05 s.
- **Page change:** a full redraw.
- **Alternative: scroll one row at a time.** Each step would cost a full redraw, because the monitor can only scroll the whole screen, bars and all.

**6. Reading keys:**
- `LISTSCREEN` waits for a key, acts on it, then waits for `INCH` to return `CHR(0)` before reading the next one. Line-mode commands wait for the release before acting instead (decision 7). So one press does one thing, however long the key is held (the same pattern as the page wait).
- Keys other than 17, 18 and the command letters are ignored.
- **Why release after acting rather than before:** moving within a page is cheap, so the redraw is done before the key is let go.

**7. Line-mode commands:**
- Each of `A`, `S`, `M`, `W`, `R` and `H` runs through one procedure:
  1. wait for the command key's release, so the key can't satisfy `PRESS A KEY` or reach a `READLN`
  2. clear the screen
  3. `RESETPAGE`
  4. run the existing command procedure
  5. `WRITELN('PRESS A KEY')`
  6. wait for a press, then for the release
  7. full redraw
- `S` with no albums does nothing: the wrapper isn't entered, so the screen isn't cleared and `PRESS A KEY` isn't shown. `H` runs as usual.
- **`SHOWALBUM` takes the album number as a parameter** instead of asking for it. Its number prompt and the `NO SUCH ALBUM` branch go. `READNUMBER` and `TEXTLENGTH` stay, because `M` and the tape name still use them.

**8. The selection after a command:**
- `A`: if `ALBUMCOUNT` went up, select `ALBUMCOUNT`.
- `R`: select 1 if there are albums, else 0.
- Otherwise: keep the selection, limited to `ALBUMCOUNT`. Then, if it's 0 and there are albums, select 1.
- `M`'s generator can add albums. Under this rule the selection stays where it was, or becomes 1 if the catalogue was empty.

**9. `(*$C-*)` on the program's first line after `PROGRAM`.**
- **Why:** so SHIFT+BREAK reaches `INCH` for the popups to come, and 4T doesn't pause the run.
- **The cost:** nothing can pause or abort a run except a reset. That was already effectively true, because the paging and the list wait in `INCH` loops.
- The existing paging uses `INCH` too, and `keyprobe` showed `INCH` behaves the same under `C-`.

**10. Two builds from one source.**
- **The committed source stays the release build:** `POOLSIZE=14500`, compiled to the standalone program with `T`, as `catalogue.md`'s "Standalone version" describes. It can be compiled inside 4T, but running it there will stop with `Out of RAM`, because the code will reach past the lowest global.
- **The development build** is the same source with line 7 replaced in the 4T editor, as `7   POOLSIZE=nnnn;`, before compiling.
  - `nnnn` is the largest multiple of 500 that leaves at least the current 1537 bytes between the new End Address and the lowest global, which sits at `10000H - POOLSIZE - 843`.
  - It is set from the first compile in the emulator (tasks 4.1 and 5.1). The estimate is about 10000, which holds about 25 generated albums: enough to reach the list's second page.
- **Tapes:** the tape block starts at `ADDR(ALBUMCOUNT)`, which moves with `POOLSIZE`. A release tape loaded into the development build would run past `FFFF`. So the development build's tapes use their own names (`catalogue.md` suggests `DEVCAT`), and only release tapes go to the release build. That includes `albums2mzf`'s tapes, which are built for 14500.
- **Alternative: lower `POOLSIZE` for good.** That would break every existing tape, `albums2mzf` and its spec. The owner chose the standalone build for the release.

## Risks / Trade-offs

- **[The code grows more than estimated]** → The release build's limit is whether the source text plus code still fits under 4T's RAM top for compiling. That's about `BE10` + 4 KB ≈ `CE00`, far below `FFFF`. Only the development build's pool shrinks, and it's sized after measuring.
- **[The 3000-byte symbol table is too small: `No Table Space`]** → Answer more at the loader, in steps of 100, and record the size in `pascal/CLAUDE.md`. It costs code space in the development build only.
- **[Tapes don't work in the standalone build]** → Settled before this change: `W`/`R` round trips and a host-built tape worked in the standalone catalogue (*Confirmed*, `pascal/CLAUDE.md` "Standalone", #54). That a tape saved by one runs in the other, given the same `POOLSIZE`, is inferred. The release steps still cover tapes.
- **[Keys pressed during a full redraw are lost]** → Accepted. A full redraw only follows a page change or a command, and the line-mode wrapper waits for the command key's release before running, and `PRESS A KEY` then waits for a fresh press.
- **[The cursor keys wander during a line-mode `READLN`]** (*Confirmed* by `screenprobe` 6B) → Not fixed here. `catalogue.md` warns not to use them at prompts. The popups will bring the program's own field editor.
- **[The `>` is the only cue to the selection]** → Accepted for now. Colour or frames are a later enhancement.
- **[Development tapes loaded into the release build, or the other way round]** → The names differ by convention only. Nothing stops it. `catalogue.md` says so in bold. Changing the development build's default tape name, or checking a tape's size on load, would guard it, at the cost of a second editor edit or new code. Revisit if the development build outlives the TUI work.

## Migration Plan

- The release build's tapes are unchanged. Existing `MUSICCAT`, `CAT001`, `CAT002` and `FULLCAT` tapes, and `albums2mzf`'s output, load as before.
- The old prompt-driven version stays in git history. `git checkout 5ff3d3d -- pascal/catalogue/catalogue.pas` brings it back if needed.
