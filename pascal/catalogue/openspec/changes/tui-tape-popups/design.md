# Design

## Context

- **Today, `W` and `R` go through the line-mode wrapper.**
  - `RUNLINEMODE` waits for the key to be released, clears the screen, calls `RUNCOMMAND`, then shows `PRESS A KEY`, waits for it, and redraws the list with `NEWSELECTION`.
  - `SAVETAPE` and `LOADTAPE` each call `READTAPENAME`, which prompts `FILE NAME (MUSICCAT)?` and reads with `READTEXT` (`READLN`, then `READ`). Then they call `TOUT` or `TIN`, and `WRITELN` the result.
- **The album popup (`tui-album-popup`)** gives us the frame and the row writers:
  - `EDGEROW`, `BLANKROW`, `STARTROW`, `ENDROW`, `PADTO` and `DIGITS`
  - `MOVETO`, `WAITFORKEY` and `WAITRELEASE`
  - the constants `POPUPTOP`, `POPUPWIDTH`, `FRAMESIDE` and the rest
  - Rows are written whole and in sequence, so a run of rows needs one `MOVETO` at its start (album popup, decision 1).
- ***Confirmed* facts this design relies on** (in `pascal/CLAUDE.md`):
  - **4T's tape messages ignore the cursor's column, not its row.** Each starts at column 0 of the row after the cursor's row, and the cursor ends at column 0 of the row after the last one.
    - A save shows `WRITING name`, sometimes after `↓ RECORD.PLAY`.
    - A load uses five rows: `↓ PLAY`, `Found name`, a blank row, `Loading`, then the cursor.
  - **`READLN` inside a box reads only what was typed,** not the prompt. But the cursor keys move the cursor freely during input.
  - **Writing the last cell of row 23 doesn't scroll.** Writing row 24's last cell does.
  - **About 0.75 ms per character.** The album popup opened in 0.69 s.
- **Memory at `689b2d6`:**
  - The development build has 3416 bytes for its pool, so `POOLSIZE=3000`. The rule is at least 1537 bytes of stack headroom.
  - The development steps need 2000 bytes, because steps 53 to 57 generate 5 albums (1761 bytes).
  - The symbol table is 4800 bytes, and grows by about 14 bytes per new name.

## Goals / Non-Goals

**Goals:**
- Reuse the album popup's frame and row writers, so that few new names are added.
- Leave the globals unchanged, so tapes, `memprobe` and `tapeprobe` are unaffected.

**Non-Goals:**
- A name field that keeps the cursor inside it. That's change 4.
- Sharing more than the row writers with the album popup. For example, no general popup procedure that takes a title.

## Decisions

**1. Blank rows first, then the text written over them.**
- `TAPEBODY(COMMAND)` moves to row 2, writes 21 `BLANKROW`s down to row 22, then moves to row 2, column `TEXTCOLUMN` (2), and writes the title.
- Every other text in the popup is written the same way, over a blank row with a `MOVETO`: the prompt on row 4, then after the transfer `FILE NAME ` and the name on row 4 and the result on row 6.
- **Why:** each row is exactly 40 characters because `BLANKROW` writes it, so no text needs a length constant for `PADTO`. That keeps new names, and so symbol table bytes, down. Each extra `MOVETO` costs about 10 characters, under 10 ms.
- **Opening the popup** (`OPENTAPE`) draws the bottom edge first: `MOVETO` to row 23, `EDGEROW`, which leaves the cursor at row 24, column 0, then `BARWIDTH` (38) spaces over the list's bar, without touching column 39. Then the top edge on row 1 and `TAPEBODY`.
- **After the transfer** (`TAPERESULT`), `TAPEBODY` again, then the name, the result and `PRESS A KEY` on row 24.
- **Costs, at 0.75 ms a character:** opening writes about 960 characters, about 0.7 s, the same as the album popup. The redraw after the transfer writes about 900, about 0.7 s.
- **Why redraw the whole inside:** it repairs everything 4T's messages or a long typed name may have overwritten, with no need to track which rows were touched. The owner chose a clean frame over keeping the messages.
- **Alternatives:**
  - Padded rows written in one pass, as the album popup does, would need a length constant for every text: about 8 more names.
  - Redrawing only rows 6 to 11 would be cheaper, but a typed name longer than 14 characters also overwrites row 4's right side and wraps onto row 5.
  - Rewriting `!` in column 0 alone would overwrite each message's first letter.

**2. The cursor is placed on row 5 before `TOUT` or `TIN`.**
- After `READLN`, the cursor's position is **unverified**: probably column 0 of the row after the one typed on, but a long name wraps. So a `MOVETO(5,0)` comes first.
- The messages then start on row 6.
  - **A load** uses rows 6 to 9, with the cursor ending on row 10.
  - **A save** uses one or two rows from row 6.
- All of that is inside the frame, so nothing scrolls.
- **The constants:**
  - `TAPENAMEROW=4` and `RESULTROW=6` are the rows the body puts the name and the result on.
  - The cursor's parking row is `RESULTROW-1`, so 4T's first message lands on `RESULTROW`, the row the result later replaces it on.

**3. The transfer and the result are separate.**
- `SAVETAPE(NAME)` only calls `TOUT`.
- `LOADTAPE(NAME,VALID)` calls `TIN`, runs `LOADEDVALID`, and empties the catalogue on failure, as today.
- `TAPERESULT` prints the result from the command and `VALID`:
  - `SAVED n ALBUMS`
  - `LOADED n ALBUMS`
  - `BAD TAPE - CATALOGUE EMPTIED`
- These texts stay the literals they are today. Each is printed once, and a constant would add a name without saving source text.
- `PRESS A KEY` becomes the constant `PRESSAKEY`, because both line mode and the tape popup print it.
- `READTAPENAME` keeps cutting and padding the name. Its prompt becomes `FILENAMETEXT` (`FILE NAME`), followed by ` (`, `DEFAULTTAPENAME` and `)? `. The name row after the transfer reuses `FILENAMETEXT`.
- **The titles** `SAVE TO TAPE` and `LOAD FROM TAPE` become constants, `SAVETITLE` and `LOADTITLE`. `SHOWHELP`'s `W` and `R` lines use them in place of their literals, which saves source text.

**4. The popup opens on release, and closes like line mode.**
- `TAPEPOPUP(COMMAND,SELECTED)` does these steps in order:
  1. waits for the release (`WAITRELEASE`)
  2. draws the popup
  3. reads the name
  4. moves the cursor to row 5 and runs the transfer
  5. redraws the body with the result
  6. writes `PRESS A KEY` on row 24
  7. waits for a key and its release
  8. sets the selection with `NEWSELECTION`
  9. calls `DRAWLIST`
- `LISTSCREEN` routes `W` and `R` to it.
- `ISLINECOMMAND` and `RUNCOMMAND` drop `W` and `R`.
- **Why release first:**
  - A held `W` would otherwise type `W`s into the name.
  - Drawing with a key held is the suspected cause of #63.
  - Line-mode commands already do it this way, and their held-key steps pass.

**5. Memory: the development steps get a lower floor.**
- **The estimate:** this change adds about 1.5 KB of source text, about 1 KB of code, and around 10 names (about 140 bytes of table), less the deleted `RUNCOMMAND` branches. That would leave about 1000 to 1500 bytes for the development pool, below today's 2000 floor.
- **So the plan is:**
  - The steps that generate 5 albums (53 to 57) move to the release build.
  - The development build then only needs the hand-added albums. Steps 8, 21, 37 and 47 add 48 + 38 + 163 + 100 = 349 bytes.
  - The new floor is **500**.
  - The tape save and load steps need only two albums, so they stay in the development build.
  - Step 58 (load after a restart) loses its setup, the 5 generated albums that only a working load could replace. In the development build it keeps the load, without the Load after a restart scenario's tag; R6 covers that scenario in the release build.
- If the first compile leaves less than 500, the manual test runs entirely in the release build.

## Risks / Trade-offs

- **[Where `READLN` leaves the cursor]** **Unverified** inside a popup. → The explicit `MOVETO(5,0)` before the transfer makes it not matter.
- **[4T's messages use more rows than expected]** For example, `↓ RECORD.PLAY` and `WRITING` on separate rows, or a load needing a sixth row. → Rows 6 to 22 are free, so even twice as many rows fit. The manual test records the rows they land on.
- **[The cursor keys or a long name during `READLN`]** Text typed after a cursor key lands wherever the cursor is, and `READLN` then read the previous entry in `screenprobe` (**unexplained**). → Accepted until change 4. The redraw after the transfer repairs the screen. A name long enough to reach row 24, column 39 would scroll the screen; names are 8 characters, so this is accepted.
- **[No cancel]** A wrong `R` replaces the albums in memory, as today. → Unchanged behaviour. Cancelling is out of scope.
- **[`TIN` with no matching record]** **Unverified**: it probably waits for the tape, and only a reset gets out. → Unchanged from line mode.
- **[The development pool falls below 500]** → The manual test runs in the release build only. Fewer or shorter names would be the next lever, and that's the owner's call.
- **[A held key at `PRESS A KEY`]** → `WAITRELEASE` after the key, as line mode does. The Close the tape popup scenario checks it.

## Migration Plan

- No data change: tapes saved before this change load as before. To roll back, revert the code PR.
