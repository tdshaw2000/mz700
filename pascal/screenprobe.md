# screenprobe

Checks what the MZ-700's screen can do from a Hisoft Pascal 4T program, before the catalogue gets a full-screen text UI. It answers:

- whether `WRITE` passes the monitor's control codes through: clear, home and the four cursor moves
- whether text can be put at any row and column, what writing the bottom-right cell does, and how fast a full redraw is
- whether any other control code changes colour or anything else
- which character codes give box lines, corners, blocks and arrows
- what `READLN` reads when other text shares its screen row, and whether the cursor keys can move the cursor during input
- where the machine's own tape messages appear when the cursor is somewhere other than the left edge
- whether SHIFT+BREAK stops a program compiled with the default `C+`

All of this was **unverified** on the MZ-700 before the first run (see Results). Every step shows something on screen and then waits for a key, so each one can be screenshotted.

## What it builds on

From the owner's manual (`docs/Sharp_MZ-700_Owners_Manual_OCR.pdf`), *documented*:
- The monitor's `PRNT` routine treats codes 17–22 as screen controls: 17 cursor down, 18 cursor up, 19 cursor right, 20 cursor left, 21 home, 22 clear screen.
- There is no control code for colour. The monitor writes every character as white on blue (`71H`) into colour video RAM at `D800`–`DFFF`. So `WRITE` probably can't colour anything, and step 4 is there to catch a surprise.

From a `keyprobe` rerun on 2026-12-01, *Confirmed*: `INCH` gives cursor down 17, up 18, right 19, left 20, HOME (SHIFT+DEL) 21, CLR (SHIFT+INST) 22, DEL 96, INST 97, ALPHA 98 and SHIFT+BREAK 100. In mz800emu, PC SHIFT+ESC also gives 100. These match the monitor's `GETKY` table, so `INCH` is probably `GETKY` (inferred). Under `(*$C-*)`, SHIFT+BREAK didn't stop the run. These are recorded in `pascal/CLAUDE.md`.

This program has no compiler options, so it runs under the default `C+`, as the catalogue does.

## Memory

The source text is 9639 bytes, starting at `62B0` with the loader defaults. With the code after it, the End Address should be somewhere near `A000`–`A400`. The globals are only 57 bytes, at the top of memory, so there is plenty of room. The default symbol table (2682 bytes) should be enough.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode), pressing ENTER at all three loader prompts (see `pascal/CLAUDE.md`), and get to the editor's `>` prompt. Then use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/screenprobe.pas --copy-to <emulator folder>
   ```
   This writes `pascal/build/SCREENPROBE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `SCREENPROBE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,SCREENPROBE`.
4. `L1,32767`.
   - **Expect:** 420 lines, numbered 1 to 420.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `screenprobe.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 420 lines, numbered 10 to 4200.

## Manual test

Rows and columns count from 0: row 0 is the top, row 24 the bottom, column 39 the right edge. "Press a key" means any key except SHIFT+BREAK, which is saved for step 8. A screenshot at each wait is the easiest way to record a result.

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
   - **Record** the End Address.
2. Press `Y`.

### Step 1: clear screen

3. **Expect:** `STEP 1A: CLEAR WITH CODE 22`, rows of dots, then `KEY: SEND CODE 22`. Press a key.
   - **Expect:** the screen clears, and only `ONLY THESE TWO LINES SHOULD SHOW.` and `KEY: STEP 1B, CLEAR WITH PAGE` are on it, at the top.
   - **Record** whether it cleared, and where the two lines appeared.
4. Press a key.
   - **Expect:** dots again, then `KEY: CALL PAGE`.
5. Press a key.
   - **Record** whether `PAGE` cleared the screen, and where `AFTER PAGE. KEY: NEXT STEP` appeared.

### Step 2: home and cursor moves

6. Press a key.
   - **Expect:** a clear screen, with `STEP 2` notes starting at row 10.
7. Press a key.
   - **Expect:** `H` at the top left. On row 2, `L` at column 6 and `U` at column 7, so `LU` together. On row 3, `D` at column 6, under the `L`. Nothing else in rows 0–3, and no odd characters anywhere.
   - **Record** where each letter landed.

### Step 3: positioning

8. Press a key.
   - **Expect:** `STEP 3A` notes from row 10.
9. Press a key.
   - **Expect:** `1` top left, `2` top right, `3` bottom left, `4` bottom right.
   - **Record:**
     - whether all four are in their corners
     - whether the screen scrolled after `4` was written: `1` would be gone, and the notes one row higher
10. Press a key.
    - **Expect:** `STEP 3B` notes from row 10. Row 2 has 39 `B`s, with `NEXT ROW` at the start of row 3. Row 6 has 40 `A`s, then `NEXT ROW`.
    - **Record** which row each `NEXT ROW` is on. A blank row after the 40 `A`s means a full row plus `WRITELN` takes two rows.
11. Press a key.
    - **Expect:** `STEP 3C` notes.
12. Start a stopwatch as you press a key.
    - **Expect:** rows 1–23 fill with `A`s, then `B`s, alternating, ten times. `REDRAW n` on row 0 counts up. Then `DONE. KEY: NEXT` on row 24.
    - **Record:**
      - the total time
      - whether the redraw flickers, tears or shows anything other than full rows of one letter
13. Press a key.
    - **Expect:** `STEP 3D` notes. Row 2 reads `#BC*EFGHIJ`.
    - **Record** row 2 exactly. Anything else means the cursor moves overwrote text or didn't land where expected.

### Step 4: other control codes

14. Press a key.
    - **Expect:** `STEP 4: CODES 0 TO 11`. Then one line for each code: the number, a colon, the code, then `X`. Something like `   0:X`.
    - **Record** every line that isn't a plain `n:X`, or `n:` + one character + `X`, and what it did. For example: a colour change, a beep, a cleared or moved line, or the lines after it looking different.
15. Press a key.
    - **Expect:** the same for `STEP 4: CODES 12 TO 31`. Codes 12 (clears the screen), 13 (carriage return), 16 (hangs the program) and 17–22 are left out, so it shows 14, 15, then 23 to 31.
    - **Record** as in step 14.

### Step 5: character grid

16. Press a key.
    - **Expect:** `STEP 5: CODES 20-FF HEX, ROW+COLUMN`, a header `0 1 2 … F`, then rows `2X` to `FX`. Each row has 16 characters, separated by spaces. The code for a character is its row's digit followed by its column's digit: the character under column `3` in row `4X` is code `43` hex, `C`.
    - **Record** a screenshot. Then note which codes give box lines, corners, solid or shaded blocks, and arrows, and any row that came out garbled.

### Step 6: line input in a box

17. Press a key.
    - **Expect:** `STEP 6A` notes at the top. Then, from row 11: `ABOVE THE BOX`, the line `!NAME?                ! LIST TEXT`, and `BELOW THE BOX`. The cursor should be after `NAME? `.
18. Type `HELLO`, then CR.
    - **Expect:** `READ BETWEEN THE BRACKETS:` from row 16, then `[HELLO]` and `LENGTH 5`.
    - **Record** exactly what's between the brackets, and the length. Anything other than `HELLO` means `READLN` picked up more of the screen row: the `!`, `LIST TEXT`, or the `NAME?` prompt.
19. Press a key.
    - **Expect:** the same box, with `STEP 6B` notes.
20. Press cursor up twice, then cursor right three times. Type `HI`, then CR.
    - **Record:**
      - whether the cursor moved while you pressed the arrows
      - where `HI` appeared
      - what's between the brackets, and the length

### Step 7: tape messages

Have the emulator's CMT ready, and use a **new** file for the save. mz800emu adds saves to the end of a `.tmz` that's already mounted.

21. Press a key.
    - **Expect:** `STEP 7A` notes.
22. Set the CMT to record to a new file, then press a key.
    - **Expect:** `>` at row 12, column 20, then the machine's save message `WRITING SCRNPROB` at the left edge of the next row, then `*` at the left edge of the row after. `RECORD.PLAY` may also appear first, if the CMT isn't already recording.
    - **Record:**
      - where each message appeared: after the `>` on row 12, at the left edge of a row, or elsewhere
      - where `*` is, which is where the cursor ended up
23. Press a key.
    - **Expect:** `STEP 7B` notes.
24. Keep recording to the same file, then press a key.
    - **Expect:** `>` on row 24 at column 20, the save messages for `SCRNBOTM`, then `*`.
    - **Record** as in step 22, and whether the screen scrolled: whether the notes moved up.
25. Press a key.
    - **Expect:** `STEP 7C` notes.
26. Mount the new file for playback (rewind it), then press a key.
    - **Expect:** `>` at row 12, column 20, then the load messages from the left edge of the next row: `↓ PLAY`, `Found SCRNPROB`, a blank row, `Loading`, then `*`.
    - **Record** as in step 22.
27. Press a key.
    - **Expect:** `TAPE OK`.
    - **Record** the result, and the `.tmz` file name.

### Step 8: SHIFT+BREAK under `C+`

28. Press a key.
    - **Expect:** `STEP 8` notes.
29. Press SHIFT+BREAK (PC SHIFT+ESC).
    - **Expect:** no `CODE` line. 4T pauses the run and shows a flashing underscore cursor at the left edge of the next free row.
30. Press `Q`.
    - **Expect:** the run carries on and reads the `Q`: `CODE  81`, `PROBE FINISHED`, then 4T's `>` or `Run?`. If `Run?` appears, press any key other than `Y`.

## If it goes wrong

Any of these is a result in itself. Record what you saw, reset the emulator if you have to, and report it:

- **A step's letters land in the wrong place, or odd characters appear** (step 2 or 3): `WRITE` probably doesn't pass that control code through. Keep going: the later steps still show something useful, though their positions may be off.
- **The screen doesn't clear** (step 1): later steps will draw over earlier ones. Keep going, and note it.
- **A hang during step 7:** note whether the `>` appeared, and which messages did. SHIFT+BREAK should stop a tape operation (owner's manual 5.2.5), but whether it does here is **unverified**.

## Results (2026-12-02)

The first run was the program as merged in #49, with two constants changed in the 4T editor after code 16 hung it: `FIRSTCURSORCODE=16` and `SWEEPSPLIT=11`. The committed version now leaves out codes 12 and 16 itself. The End Address wasn't recorded. The findings are recorded in `pascal/CLAUDE.md`. In brief, all *Confirmed*:

| Step | Result |
|---|---|
| 1 | Code 22 and `PAGE` both clear the screen and home the cursor. |
| 2 | Codes 17–21 work through `WRITE`: every letter landed where expected, with no stray glyphs. |
| 3A | Writing row 24, column 39 scrolls the screen **two** rows. |
| 3B | 39 characters plus `WRITELN` take one row. 40 characters plus `WRITELN` take two, leaving a blank row. |
| 3C | 10 full redraws (23 rows of 40, each positioned with home and cursor moves) took 9.39 s, with no flicker. |
| 3D | Cursor moves leave existing text alone: row 2 read `#BC*EFGHIJ`. |
| 4 | No code changes colour. Code 8 is backspace, and 12 clears the screen. **Code 16 hangs the program**, and SHIFT+BREAK doesn't get out of it: only a reset does. Codes 3, 5, 9, 11 and 24 print a graphic glyph (read from a small screenshot). The others show nothing. |
| 5 | Codes `20`–`5F` hex are the usual ASCII, and `80`–`FF` are graphics. The title line was missing, and the header and rows `2X`–`7X` sat one row higher, with a blank row before `8X`. Which code did that is **unexplained**. |
| 6A | `READLN` read `[HELLO]`, length 5: only what was typed, not the prompt or the text on either side. |
| 6B | The arrow keys move the cursor freely during `READLN`, and typing lands wherever it is. After moving up 2 and right 3 and typing `HI`, the program read `[HELLO]` again. Why is **unexplained**. |
| 7A | The save message `WRITING SCRNPROB` started at column 0 of the next row, and the cursor ended at column 0 of the row after. `RECORD.PLAY` didn't appear, with the CMT already recording. |
| 7B | From row 24, the same save scrolled the screen two rows. |
| 7C | The load took five rows below the cursor's row: `↓ PLAY`, `Found SCRNPROB`, a blank row, `Loading`, then the cursor at column 0. Then `TAPE OK`. |
| 8 | Under `C+`, SHIFT+BREAK didn't reach `INCH`. 4T paused the run with a flashing underscore cursor at column 0 of the next free row. `Q` resumed it, and `INCH` then read the `Q`. |

The saved `screenprobe_001.tmz` was checked on the host: it holds `SCRNPROB` and then `SCRNBOTM`, each with the 16 bytes `A` to `P`.
