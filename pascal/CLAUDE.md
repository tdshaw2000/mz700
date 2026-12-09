# Hisoft Pascal 4T

## Reference manual

`docs/Hisoft_Pascal_4T_Manual_(English).pdf` is the **Amstrad CPC464 edition**. No MZ-700 edition is available, so we work from this one. It is a scanned PDF with no text layer, so read it as page images.

- **Applies as written:** language syntax and semantics, predefined identifiers, compiler options, and error codes (Sections 1–3, Appendices 1–3). Write to 4T's dialect as described there, not standard Pascal.
- **Unverified on the MZ-700:** anything machine-specific. That covers key names (e.g. [ESC]), what the loader's defaults actually are, memory addresses, CPC firmware routines (Appendix 6), turtle graphics (Appendix 5), and event handling (`AFTER`, `EVERY`). Don't rely on these until they've been confirmed in the emulator, and record each finding here.

Editor command reference: `docs/editor-commands.md`. Mark each command *Confirmed* there once it has been seen working on the MZ-700.

## Workflow

4T is a native compiler that runs on the MZ-700 itself. There is no host-side compile.

The user loads the 4T `.mzf` (kept outside the repo) in mz800emu, then gets the program in by one of these routes.

### Primary: load from a tape file *(Confirmed)*

1. `python3 -m tools.pas2mzf pascal/<name>.pas --copy-to <emulator folder>` writes `pascal/build/<NAME>.mzf` and copies it across.
2. In 4T: `D1,32767`, then `G,,<NAME>` with the `.mzf` mounted as the tape. `G` appends to existing text, so clear first. It renumbers from 1 in steps of 1.
3. `L` to check, then `C` + ENTER to compile. At `Run?`, `Y` runs; any other key returns to the editor.

The converter rejects tabs, `{ }`, non-ASCII characters and lines over 80 characters, giving the file and line for each. Its token table and record layout are tested byte for byte against reference saves in `tools/tests/fixtures/`.

### Fallback: paste *(Confirmed)*

1. `D1,32767` clears any existing text. Pasting into a non-empty buffer in `I` mode bumps clashing lines instead of replacing them.
2. `I10,10` + ENTER, paste the unnumbered `.pas` file, then PC SHIFT+ESC to return to `>`. The editor numbers lines 10, 20, …
3. `C` + ENTER compiles, as above.

### Catalogue tapes from an album list

To build a catalogue tape from albums the owner names, follow the session procedure in `catalogue/albums.md`. It covers the albums file, `python3 -m tools.albums2mzf`, and the gather, confirm and build stages.

## Confirmed MZ-700 behaviour

Version: **Hisoft Pascal 4T 1.5, MZ-700 build** (from the compile banner).

- **The loader asks three questions:** RAM top, RAM top for `T`, and the symbol table size. We press ENTER at the first two to accept the defaults, and every measurement here assumes that. The default RAM top is `FFFF` (see the memory map). The default for `T` is very probably `FFFF` too: the standalone catalogue's `M` shows its pool and index at the same addresses as inside 4T (see "Standalone" in the memory map). That's inferred, not read from the loader.
- **The symbol table size is in bytes, and the default is 2682** (*Confirmed*). The text starts at `5836` + the table size: `X` showed `62B0` at the default, `61FA` with 2500 and `63EE` with 3000 (*Confirmed*). That the table itself fills `5836` up to the text start is inferred from the text start moving by exactly the change in size; `X` doesn't show the table's bounds. A bigger table therefore moves the text start, the code and the End Address up by the same amount, and that comes out of the stack headroom.
  - **The catalogue needs 4800** since the album popup (`689b2d6`, 820 lines). 3600, 3900 and 4500 all gave `No Table Space`. The text then starts at `6AF6` (`5836` + 4800, worked out, not read with `X`). The other programs still use ENTER at all three prompts.
  - **About 14 bytes per declared name.** Counting declared names on the host (constants, types, variables, procedures, functions and parameters): 207 names at `5041a76` stopped at 2682 on the 206th, 252 at `a01e127` needed more than 3300, and 323 at `689b2d6` needed more than 4500. That's about 13 to 14.3 bytes each. Every new name moves the End Address up and comes out of the development build's pool. Inferred from those runs, not read from 4T.
  - **It needed 3600** from the list screen (`a01e127`, 674 lines). 3000 and 3300 both gave `No Table Space`.
  - **It needed 3000** from the tape commands (`5041a76`). With the default, the compile stopped with `No Table Space` at line 555, `PROCEDURE RUNCOMMAND`. The owner chose to answer a bigger size at the loader rather than trim identifiers. 3000 cost 318 bytes, 3600 cost 918, and 4800 costs 2118.
  - **`A` doesn't alter the table size on this build.** The CPC manual's Alter command (4.2.5) just gives another `>` prompt. Only the loader's question sets the size.
- **PC SHIFT+ESC** in mz800emu leaves `I` mode and returns to `>`. It maps to the MZ-700's SHIFT+BREAK: a running program sees the same code, 100 (see "Single-key input"). Its other ESC uses (aborting an `L` listing or a run) are **unverified**.
- `D1,32767` deletes every line, giving an empty buffer (`L` then lists nothing). Once, it left lines it couldn't reach: see "Lines that `L` and `D` can't reach" below.
- `I n,m` auto-numbers from `n` in steps of `m`, as the manual describes.
- **Commands reuse the last arguments given to any command** (manual section 4.1). Always write arguments out in full. For example, bare `I` after `D1,32767` starts at line 1 with step 32767, then leaves insert mode after one line. Bare `P` silently does nothing. *(Confirmed.)*
- `P1,32767,NAME` saves the whole text to tape as an MZF record. The type byte is `B0` and the load address is the text-buffer start (`62B0` here). The body is one record per line: line number (2 bytes, little-endian), leading-space count, text with reserved words as single-byte tokens, `0D`. The text ends with `00 00`. *(Confirmed from three reference saves. All 35 reserved-word tokens are known; see `tools/hisoft_text.py`.)*
- The compile listing matches the manual's format, `addr line text`, and ends with `End Address: xxxx`.

### Single-key input (`INCH`)

From `keyprobe.pas`, and from the catalogue's paging where marked. *Confirmed* unless marked otherwise.

- **Single-key input with `INCH` works:** it returns each key's code as soon as the key is pressed, without waiting for ENTER.
  - **The codes:** SPACE 32, `A` 65, `1` 49, `Q` 81, which is standard ASCII. **ENTER gives 102**, not 13 (why isn't known). Through `READLN`/`READ`, ENTER still ends the line and sets `EOLN`.
  - **No key gives `CHR(0)`, and a held key reads continuously.** This was seen in the catalogue's paging at `d289583`. The page wait reads a key, then waits for `INCH` to return `CHR(0)`. With SPACE held down, nothing happened until it was released, then exactly one page turned. So `INCH` returns `CHR(0)` once no key is down (manual 2.3.2.2). It returns the key on every call while the key is held, with no `CHR(0)` gaps, so waiting for `CHR(0)` reliably detects the release. The key probe alone couldn't show this, because it prints nothing for `CHR(0)`.
  - **`C-` made no difference in the key probe.** In its tight `REPEAT` loop of `INCH` calls, no presses were missed with or without `(*$C-*)`. The manual pairs `INCH` with `C-` (3.2). Whether the default `C+` takes keypresses away in other kinds of program, such as one doing long computation between `INCH` calls, is **unverified**. The catalogue's paging uses `INCH` under `C+` and works.
- **Special key codes,** from a `keyprobe` rerun (under `C-`) on 2026-12-01:

  | Key | Code | Key | Code |
  |---|---|---|---|
  | cursor down | 17 | DEL | 96 |
  | cursor up | 18 | INST | 97 |
  | cursor right | 19 | ALPHA | 98 |
  | cursor left | 20 | SHIFT+BREAK | 100 |
  | HOME (SHIFT+DEL) | 21 | ENTER | 102 |
  | CLR (SHIFT+INST) | 22 | | |

  - These match the monitor's `GETKY` table (owner's manual), which also gives CR as 102. So `INCH` is very probably `GETKY`. That's inferred, not traced in the binary.
  - In mz800emu, PC SHIFT+ESC gives 100 and PC SHIFT+Del gives 21. PC Home, PC ESC and BREAK alone give nothing. Clicking SHIFT then DEL on the emulator's virtual keyboard gave 96, so use the PC keyboard for SHIFT combinations.
  - Even a quick press gives two or more readings, because the key is still down on the next call. Code that acts once per press must wait for the release.
- **SHIFT+BREAK depends on the `C` option.**
  - **Under `C-`** it reaches `INCH` as 100, and the program carries on (`keyprobe`).
  - **Under the default `C+`** 4T takes it itself and pauses the run, showing a flashing underscore cursor at column 0 of the next free row. Pressing `Q` resumed the run, and `INCH` then read the `Q` (`screenprobe`, 2026-12-02). Whether another key, such as a second SHIFT+BREAK, aborts instead is **unverified**.
  - So a program that wants SHIFT+BREAK as a key needs `(*$C-*)`.

### From the catalogue program (`catalogue/`)

*Confirmed* unless marked otherwise.

- **Input:** `READLN` then `READ` into an `ARRAY OF CHAR` reads one line, cut at the array's length and padded with `CHR(0)` (manual 2.3.1.4). Checking `EOLN` straight after `READLN` detects an empty line.
- **Output:** `WRITE(I:n)` right-justifies an integer in `n` columns.
- **Reserved words inside string literals print exactly as written,** even though the editor stores them as tokens. This was confirmed with the catalogue strings `'H FOR HELP'` and `'UNKNOWN COMMAND - H FOR HELP'`, which contain `FOR`. The source now builds these as `HELPCOMMAND` followed by `' FOR HELP'`, and the `FOR` is still tokenised.
- **Integers:** hand-parsing digits with a length check keeps input such as `99999` from triggering 4T's overflow check.
- **Keys pressed while the program is printing are dropped.** They aren't shown, don't pause the run, and aren't kept for the next `READ`. Seen during a 4-line and then a 10-line `L` listing. This differs from the CPC manual, which says a key pauses the run (0.5), checked at the start of every loop, procedure and function under the default compiler option `C+` (3.2). So you can't type ahead: wait for the prompt before typing. SHIFT+BREAK does pause a `C+` program (see "Single-key input"); whether any key aborts one is **unverified**.
- **4T checks for room when a program starts.** With the globals reaching below the End Address, the run stops at once with `Out of RAM at PC=90CF` and returns cleanly to the editor, with nothing overwritten. Seen with the catalogue at `8d8e90f`, End Address `B0E7`, when a 20000-byte pool put the globals down to `AE95`. What exactly 4T compares, and how much stack headroom it insists on, are **unverified**.
- **`RANDOM(0)` doesn't compile on the MZ-700 build.** It gives error 2 ("Semi-colon expected", manual Appendix 1) just after `RANDOM`. That suggests this build's `RANDOM` takes no parameter, unlike the CPC manual's `RANDOM(X)` (2.3.6.1). What it returns is **unverified**. The catalogue now uses its own seeded generator instead (#29).
- **`WRITE(I:2:H)` prints exactly 2 hex digits,** with a leading zero (`0A`), as manual 2.3.1 says. Seen in the catalogue's `M` dump at `d289583`.
- **`WRITE(I:1)` adds no trailing space** when the number is wider than 1 column: `BYTES USED 48 FREE 17952 OF 18000` at `d289583`. A literal reading of manual 2.3.1 suggests a trailing space, but this build doesn't add one.
- **Lines that `L` and `D` can't reach.** After an `I10,10` paste of the 498-line catalogue at `00b13ff`, `L1,32767` listed only the first 376 lines. The compiler still saw the rest, and reported an error at line 3830, the 383rd line. `D1,32767` didn't delete those lines either: a later `G` put the 122 leftover lines in front of the new text, renumbered from 1. Reloading 4T cleared them. The cause is **unknown**. Until it's understood, reload 4T before loading a new version, and check that `L1,32767` shows the expected line count.
- **After a run ends, 4T sometimes skips `Run?`.** The catalogue (ending at `Q`) and `memprobe` both return straight to the editor's `>` with no `Run?` on screen. In both, the program's last output is followed by one empty line, then `>`. The owner's screenshots show it for both programs, and again for the catalogue after it gained its `GOODBYE` exit message. `hello` does show `Run?` again, as the CPC manual says (0.0.2). *Confirmed* when `hello.md`'s manual test was run, before the catalogue. The cause is **unknown**. Until it's understood, write manual tests to accept a bare `>` after a program ends.
- **The default symbol table (2682 bytes) was enough for the 512-line catalogue** at `d289583`, but not for the 581-line one with the tape commands at `5041a76`, which needed 3000, nor the 674-line list screen at `a01e127`, which needed 3600, nor the 820-line album popup at `689b2d6`, which needs 4800. See the loader entry above.
- **Memory:** see the memory map below.

### Tape data (`TOUT`/`TIN`)

From `tapeprobe`: a first run of #33 with the name fixed in the editor, a rerun of #36's version, and a run with the 14500-byte pool. Also from the catalogue's `W` and `R` at `5041a76`. *Confirmed* unless marked otherwise.

- **`TOUT` and `TIN` take an 8-character name, not 12.**
  - **12 or 16 characters:** error 10, "Wrong type", with the `↑` just after the name. That happened with `'PROBEDATA   '` and `'PROBEDATA       '`.
  - **8 characters:** compiled, with the literal `'PROBEDAT'`.
  - **The binary agrees.** 4T builds every tape header, for `P` and for the runtime alike, in one routine at `1212`→`1412`, which copies exactly 8 name characters (`LD B,08`). It turns spaces into `0D` and adds a `0D` terminator. Our `P` saves have the same name field.
  - **A named 8-character string `CONST` works as the name** (`TAPENAME='PROBEDAT'`, at `381b0b3`). It compiled, and the round trip gave `TAPE OK` again.
  - **So does a variable of type `ARRAY[1..8] OF CHAR`,** filled at run time. That's how the catalogue's `W` and `R` pass the typed name.
  - **A shorter name padded with spaces works.** `ROCK` saved with the name field `ROCK` followed by `0D` bytes, showed as `WRITING ROCK`, and `TIN` found it again as `Found ROCK`.
  - **The save holds only the used pool.** `FULLCAT`, saved with 37 albums and `BYTES USED 14257`, had a header size of 15061 (804 + 14257) and load address `C438`, checked on the host (`5041a76`).
  - **`TIN` skips records whose name doesn't match.** Loading `COLLECTI` from a `.tmz` holding `MUSICCAT` and then `COLLECTI` loaded the second record.
- **`TOUT`/`TIN` work across `D000`–`FFFF`.** All 18804 bytes from `B68C` to `FFFF` came back intact after a save and a load, `TAPE OK`. On the host, the saved `.tmz` body matched byte for byte too. So both the save and the load reach the RAM under the video/I/O bank. Loading into the monitor's work area at `FF00`–`FFFF` did no visible harm. **How 4T does this isn't understood.** What the binary shows seems to contradict the result. Its tape calls go through a trampoline: stubs at `1320`–`134F` lead to a shared body at `1354`, which sets `SP=10F0`, selects the video/I/O bank (`OUT (E3)`), calls the monitor's `WRDAT`/`RDDAT`, and switches back (`OUT (E1)`) afterwards. That should hide the RAM at `D000`–`FFFF` during the transfer. Don't build on a model of the mechanism until it's traced. The result itself is solid, and was seen again with the 15304-byte block from `C438`.
- **The header `TOUT` writes:**
  - type `B0`, the same as a `P` text save, so only the name tells data and program text apart
  - the name, then `0D`
  - size = `SIZE`
  - load address = `START`
  - exec `1200`
  - a zeroed comment area

  What `G` does with a data file, or `TIN` with a text file, is **unverified**.
- **On screen** (save): `↓ RECORD.PLAY`, then `WRITING PROBEDAT`.
- **On screen** (load): `↓ PLAY`, then `Found PROBEDAT`, then `Loading`, the last two in lowercase.
- mz800emu's CMT answers both prompts.
- **A tape built on the host loads with `TIN`.** At `1dd375e`, the catalogue's `R` loaded `MUSICCAT.mzf` and `CHARSET.mzf`, both written by `tools.albums2mzf` (see `catalogue/albums.md`), with the expected albums.
  - **mz800emu serves a plain `.mzf` to a running program's `TIN`,** not only to the editor's `G`.
  - **`TIN` matches a name padded only with `0D` bytes.** 4T's own saves hold one or two stray `00` bytes in the padding, so `TIN` doesn't need them.
- **Characters 32–95 on screen,** from the character set album at `1dd375e`: everything shows as the host's ASCII, except `^` (94) as `↑`, `_` (95) as `←`, and the apostrophe (39), which shows slanted. The slanted form is what the MZ-700 uses for its apostrophe; the owner has used it in program listings with no issue.
- **mz800emu adds each save to the end of the mounted `.tmz`** rather than replacing what's there. A tape probe save made with the old `tabeprobe_data.tmz` mounted left it with three `PROBEDAT` records, the old ones first. If `TIN` loads the first matching name it reaches (inferred, not seen with duplicate names), the next load would pick up an older copy, so record each save to a new file. Whether rewinding the CMT first makes it overwrite, as a real tape would, is **unverified**.
- **Unverified:**
  - what `TIN` does when no record on the tape has the name
  - what SHIFT+BREAK does during a `TOUT` or `TIN`

### Screen output (`WRITE`)

From `screenprobe` on 2026-12-02 (see `screenprobe.md`). *Confirmed* unless marked otherwise.

- **`WRITE` passes the monitor's screen control codes through.**
  - 22 clears the screen and homes the cursor. `PAGE` does the same, and so does 12, which `PAGE` probably sends.
  - 17 moves the cursor down, 18 up, 19 right, 20 left, and 21 homes it.
  - Moving the cursor leaves the text it passes over alone. A character written after a move replaces just that cell.
  - So text can be put at any row and column: home, then down and right moves.
- **Writing the bottom-right cell (row 24, column 39) scrolls the screen two rows.** Never write it.
- **A full 40-character row followed by `WRITELN` takes two rows,** because the cursor has already wrapped after the 40th character. 39 characters plus `WRITELN` take one.
- **A full redraw takes about 0.94 s:** ten redraws of 23 rows of 40 characters, each row positioned with home and cursor moves, took 9.39 s, with no flicker. That's about 0.75 ms per character sent.
  - **The catalogue's list screen** (`a01e127`, development build): moving the selection past the page edge by 3 rows took about 0.25 s, and a full page change about 1 to 1.5 s, timed by eye. The owner finds both acceptable.
  - **The catalogue's album popup** (`689b2d6`, development build), timed by eye: opening took 0.69 s, the design's estimate being 0.7 s. Moving to the next album was too quick to time: noticeable, but very quick. Scrolling the tracks by one took about 0.7 s, against an estimate of 0.55 s.
- **Writing the last cell of row 23 doesn't scroll the screen.** The cursor wraps to row 24's column 0, and nothing moves. Seen when the catalogue's popup drew its bottom edge at `689b2d6`. Only row 24's last cell scrolls (see above).
- **`WRITE` can't colour anything.** None of the codes tested from 0 to 31 changes colour or turns on inverse (13 wasn't sent, and 16 hung the program first). That fits the monitor listing, which writes every character as white on blue (`71H`) into colour video RAM (*documented*).
- **Other control codes:**
  - **16 hangs the program.** SHIFT+BREAK doesn't get out of it, only a reset does. Never send it. The cause is unknown. A guess is a printer-echo toggle (CTRL+P) waiting for a printer: **unverified**.
  - 8 is backspace.
  - 3, 5, 9, 11 and 24 print a graphic glyph (read from a small screenshot).
  - 0–2, 4, 6, 7, 10, 14, 15, 23 and 25–31 show nothing.
- **Codes 32–255:** `20`–`5F` hex are the usual ASCII (see also "Characters 32–95" above). `60`–`7A` showed lowercase letters, read from a small screenshot; `7B`–`7F` weren't identified, except `7C` (124, `|` on the host), which shows as a checkerboard graphic: the catalogue's popup used it for its frame's sides at `689b2d6`, and now uses `!`. So there's no vertical bar among the codes `WRITE` shows as ASCII. `80`–`FF` are graphics: lines, corners, blocks, card suits, arrows and more. Printing `20`–`7F` once left the screen one row out: the lines above `8X` sat one row higher, with a blank row below them. Which code does that is **unexplained**.
- **`READLN` inside a box reads only what was typed,** not the prompt or other text on the same row (`[HELLO]`, length 5).
  - But the arrow keys move the cursor freely during input, and typing lands wherever the cursor is.
  - After moving away and typing `HI`, the program read the previous entry, `HELLO`. Why is **unexplained**.
- **The tape messages ignore the cursor's column, not its row.** Each one starts at column 0 of the row after the cursor's row, and the cursor ends at column 0 of the row after the last message.
  - **A save** shows `WRITING name` on one row, and then the cursor. `RECORD.PLAY` came first in the tape probe's save but not in this one, where the CMT was already recording. That the CMT state decides it is inferred, not seen in one controlled run. From row 24 it scrolled the screen two rows.
  - **A load** uses five rows: `↓ PLAY`, `Found name`, a blank row, `Loading`, then the cursor.

### Memory map

Measured with the loader defaults, except the catalogue from `5041a76` on, which needs a bigger symbol table (see above): its text starts at `63EE` with 3000 bytes, at `6646` with the 3600 bytes it needed from `a01e127`, and at `6AF6` with the 4800 bytes it needs from `689b2d6`, not `62B0`. Each entry gives its source:
- **documented** (the Sharp owner's manual in `docs/`, or the Hisoft manual)
- *Confirmed* (our emulator runs)
- **unverified**

| Range | What | Source |
|---|---|---|
| below `5836` | the monitor work area and 4T itself (editor, compiler, runtimes). The monitor ROM is at `0000`–`0FFF` and its work area at `1000`–`11FF` (owner's manual 4.2.1). | documented; 4T's own layout **unverified** |
| `5836` up to the text start | the compiler's symbol table, 2682 bytes by default | inferred (the text start from `X` at three table sizes is *Confirmed*) |
| text start (`62B0` by default) up to the End Address | the program's source text, then its compiled code | *Confirmed* (`62B0` from tape saves and `X`) |
| End Address up to the stack | free | see below |
| stack | a local in a procedure called from the main program sits 8 bytes below the lowest global, in all four probe runs (`F4C8`, `9816`, `CBF6`, `B65D`). That it grows down from there is inferred. | *Confirmed* position; growth inferred |
| globals up to `FFFF` | allocated from `FFFF` downwards in declaration order, with no gaps (Hisoft manual A3.2) | *Confirmed* in four probe runs |

**Probe runs.** Every run's addresses matched the prediction. The later three also passed both RAM-check passes. Until the packed layout, the data was one `COLLECTION` record. Since then it's the pool, index and other globals, from the lowest global `QUITTING` up to `FFFF`.

| At | Limits (text/tracks/albums) | Data area | RAM check |
|---|---|---|---|
| `2111243` | 20/12/10 | `F4E6`, 2842 bytes | (none yet) |
| `8c231d1` | 30/20/40 | `983E`, 26562 bytes | both passes `RAM OK` over `983E`–`FFFF` |
| `3265686` | 30/20/20, the catalogue's | `CC1E`, 13282 bytes | both passes `RAM OK` over `CC1E`–`FFFF` |
| `d289583` | packed: 32/40/200, 18000-byte pool | `B665`, 18843 bytes (`TEXTPOOL` `B9B0`, `ALBUMSTART` `B81E`) | both passes `RAM OK` over `B665`–`FFFF`. `memprobe`'s own End Address is `767F`. |

- **`D000`–`FFFF` is ordinary RAM while a 4T program runs.** *Confirmed* (the effect), with the hardware mechanism *documented*.
  - **The mechanism, documented:** that range holds either video RAM (`D000`–`DFFF`) plus the keyboard and timer ports (`E000`–`E008`), or 12 KB of plain D-RAM underneath. `OUT ($E1)` selects the RAM and `OUT ($E3)` selects video RAM and I/O (owner's manual 4.2.1, 4.2.5). Sharp's BASIC runs with the RAM selected and switches to video RAM only to display (4.2.3).
  - **The effect, confirmed:** data written at `983E`–`FFFF` survives a full screen of scrolling and reads back intact, and the screen stays clean.
  - **Inferred, not seen:** that 4T works the way BASIC does and issues the `OUT` instructions itself.
  - So writing data at `D000`+ does *not* overwrite the screen.
  - **The owner's manual's `FF00`–`FFFF` warning:** it says that range is the monitor's work area and can't be user area. That note is about BASIC's `LIMIT` (2.8.1). Under 4T, `COLLECTION` reaches `FFFF` and both RAM-check passes found no clash. A `TIN` that loads up to `FFFF` didn't clash either (see "Tape data" above). *Confirmed*
- **RAM top doesn't need lowering** for the catalogue, or for anything up to the 40-album layout: both RAM checks passed with the default answers. Answering `CFFF` at the loader would only be needed if a future layout failed the RAM check, and what that answer does on the MZ-700 is still **unverified**.
- **The default RAM top is `FFFF`.** The globals end exactly there. *Confirmed*
- **Under `T`, the End Address is the last byte written,** not the first free one. At `a01e127` the `T` listing showed `50D6`, and the saved file's header gave load address `1200` and size 16087 (`3ED7`), so it runs from `1200` to `50D6` inclusive. *Confirmed* on the host. Whether `C` inside 4T shows the last used byte too is **unverified**. The figures below were worked out as if it were the first free byte, so if `C` matches `T`, each one is one byte off.
- **Catalogue `End Address`:** *Confirmed*
  - `E95B` at `689b2d6` (the album popup, 820 lines), in the development build (`POOLSIZE=3000`) with the 4800-byte symbol table, so the text starts at `6AF6`. That's 32357 bytes: 19243 of source text and 13114 of code. `pas2mzf` measures 19244 on the committed source, with `POOLSIZE=14500`; the `3000` line is one character shorter. Since `a01e127` the popup added 3340 bytes of text and 2303 of code.
    - **The `POOLSIZE` line changes the End Address by its length.** The first compile, with the committed `POOLSIZE=14500`, ended at `E95C`; with `3000`, one character shorter, at `E95B`. The line is part of the source text, which comes before the code. The code size doesn't change.
  - `CEA0` at `a01e127` (the list screen, 674 lines), in the development build (`POOLSIZE=10000`) with the 3600-byte symbol table, so the text starts at `6646`. That's 26714 bytes: 15903 of source text (measured with `pas2mzf`) and 10811 of code. Since `5041a76` the list screen added 2457 bytes of text and 1183 of code. `POOLSIZE` doesn't change the code size.
  - `BE10` at `5041a76` (the tape commands, 581 lines), with the 3000-byte symbol table, so the text starts at `63EE`. That's 23074 bytes: 13446 of source text (measured with `pas2mzf`) and 9628 of code. The tape commands added 1685 bytes of text and 1366 of code. With the default table, the End Address would be 318 bytes lower, about `BCD2`.
  - `B0E7` at `8d8e90f` (packed storage, paging and `M`, 512 lines): 20023 bytes of source text plus code. The design had estimated about `9900`. The same at `d289583`, where only `POOLSIZE` changed.
  - `8661` at `6700b1f`: 226 lines, after the `GOODBYE` exit message. That's 78 bytes more than `8613`, for two source lines, the string and a `WRITELN`.
  - `8613` at `3265686`, after the limits rose to 30/20/20. Unchanged, because only constants changed and the data lives with the globals, not the code.
  - `8613` at `be60833`: 224 lines, 9059 bytes of source text plus code.
  - `8591` at `6e67dce`, before the tidy-up. The help text built from the command constants and the `ALBUMNUMBERDIGITS` rename together added 130 bytes, of source text and code combined.
- **The catalogue's globals sit where the probe's do.** The two share their limit `CONST`s, `TYPE` and `VAR` blocks. At `d289583` the catalogue's own `M` showed `POOL AT B9B0  INDEX AT B81E`, the same as the probe's `TEXTPOOL` and `ALBUMSTART`, although its code ends at `B0E7` and the probe's at `767F`. So the code size doesn't move the globals. *Confirmed* At `5041a76`, with the 14500-byte pool, the catalogue's `M` showed `POOL AT C75C  INDEX AT C5CA`, exactly as predicted from the declaration order. `memprobe` hasn't been rerun at that layout.
- **Free space inside 4T at `689b2d6`,** in the development build: the End Address `E95B` (59739) is 1954 bytes below the lowest global at `F0FD` (`10000H` − 3000 − 843). So the development pool is now 3000, the largest multiple of 500 that keeps at least 1537 bytes of headroom. The part of the manual test that was run (see `catalogue/catalogue.md`) ran without `Out of RAM`, including generating 5 albums into the 3000-byte pool.
- **Free space inside 4T at `a01e127`,** in the development build: the End Address `CEA0` (52896) is 1797 bytes below the lowest global at `D5A5` (`10000H` − 10000 − 843). That's more than the 1537 bytes of stack headroom at `5041a76`. The development build's manual test, steps 1 to 58, ran without `Out of RAM`, including filling the pool and every save and load. The release pool of 14500 bytes no longer fits inside 4T: with it, the run stopped with `Out of RAM at PC=CD61`.
- **Free space inside 4T at `5041a76`:** 16880 bytes between the End Address `BE10` and RAM top `FFFF`, for globals plus stack.
  - The 15343 bytes of globals (a 14500-byte pool) start at `C411`, leaving **1537 bytes** of stack headroom above `BE10`. The full manual test ran without `Out of RAM`, including filling the pool, every `M` section and every save and load.
  - The pool was cut from 18000 to 14500 in #39, because the tape code would otherwise have pushed the End Address past the lowest global at `B665`. A bigger pool needs smaller code, or the standalone build.
- **Free space inside 4T before the tape commands,** between the End Address `B0E7` and RAM top `FFFF`, was 20249 bytes, for globals plus stack (at `d289583`).
  - The packed layout's 18843 bytes of data (an 18000-byte pool) leave 1406 bytes, from `B0E7` up to the lowest global at `B665`. The full manual test, including filling the pool and every `M` section, ran without `Out of RAM`.
  - The pool was planned at 20000 bytes and lowered to 18000 once `B0E7` was measured (#30). A bigger pool needs smaller code, or the standalone build.
  - How much stack the catalogue needs hasn't been measured. **Unverified**
  - Before packed storage, at `6700b1f`, the End Address was `8661`, leaving 31135 bytes.
- **Standalone (compiled with `T`):** 4T and the source text are gone, so the program has far more room than inside 4T. *Confirmed* unless marked otherwise.
  - **At `a01e127`** (the list screen, 14500-byte pool), the catalogue translates to a tape file of 16087 bytes, from `1200` to `50D6` inclusive (see the End Address entry above). The `T` run used the 3600-byte symbol table. Since `5041a76` the file grew by 1183 bytes, the same as the code grew inside 4T.
  - **At `5041a76`** (the tape commands, 14500-byte pool), the catalogue translates to a tape file of 14904 bytes, runtimes plus code, loading and executing at `1200`. It ends at `4C38`. That's from the file's header, checked on the host on 2026-12-02. The header's type is `B0`, as for every 4T save.
  - **The globals sit where they do inside 4T.** At `a01e127` the standalone catalogue's `M` showed `POOL AT C75C  INDEX AT C5CA`, the same as inside 4T at `5041a76`, so the lowest global is at `C411`. *Confirmed* Its `W` saves load at `C438`, as inside 4T (`FULLCAT`, see "Tape data"). This assumes ENTER was pressed at the loader's "RAM top for `T`" question. That `T` takes its stack from that answer is from the CPC manual (4.2.5), **unverified**.
  - **That leaves 29498 bytes** from `50D7` up to `C411` for the stack at `a01e127`, against 1797 inside 4T in the development build. At `5041a76` it was 30681, from `4C38`.
  - **Tapes:** in the standalone program, `W` saved 2 albums, and after a restart `R` loaded them back. `R` also loaded the host-built `CAT002`. All of this passed again at `a01e127`, with the list screen, together with rejecting the tape probe's `PROBEDAT` and a full-catalogue round trip: 36 generated albums, `BYTES USED 14112`, saved with header size 14916 (804 + 14112) and load address `C438`, checked on the host. A standalone save hasn't been loaded inside 4T, nor a 4T save standalone. That data tapes work across the two builds, given the same source and so the same `POOLSIZE`, is inferred from the matching `C438` load address.
  - **Without `L1,1,name` first, `T` names the tape after the `G` load:** the `L1,1,CATSA` step (see `catalogue/catalogue.md`) was skipped, and the tape came out as `CATALOGU`, the first 8 characters of `G,,CATALOGUE`.
  - **At `6700b1f`** (before packed storage) the tape file was 9029 bytes, ending at `3545`.
  - When the standalone catalogue ends, the machine resets to the monitor's `*` prompt by itself. The program's final output (the catalogue's `GOODBYE`) is readable before the reset.

## Layout

- Simple programs are single files, flat in this directory: `<name>.pas`.
- **Spec-driven programs** get their own folder, `<name>/`, which holds `<name>.pas`, `<name>.md`, `openspec/` and the `.claude/` that `openspec init --tools claude` creates. Add a `.claude/settings.json` symlink to the root settings and list the folder in `LAUNCH_FOLDERS` (see "Launch folders" in the root `CLAUDE.md`). Run `/opsx:*` and the `openspec` CLI from that folder. `pas2mzf` writes the tape file to `<name>/build/`. `catalogue/` is the first.
- **`.pas` files are plain Pascal with no line numbers.** 4T's `I` mode adds them on paste. (Pasting `<line number> <text>` lines at `>` also works, but we don't use it.)
- Each has a sibling `<name>.md` with its description and manual test steps. **Use `hello.md` as the template**: both loading routes (`.mzf` recommended, with the `pas2mzf` command; paste as an alternative), then the compile/run test.
- Keep source comments minimal. Pasted comments use up the machine's limited memory, so explanation belongs in `<name>.md`.
- **Use `(* *)` comments, never `{ }`.** mz800emu's virtual-keyboard paster drops curly braces. *(Confirmed.)* Whether 4T accepts braces delivered another way is **unverified**.
- **Keep identifiers distinct within their first 10 characters.** Only those are significant (manual 1.1), so `ALBUMNUMBERDIGITS` and `ALBUMNUMBERWIDTH` would be the same name.
- **Keep reserved words uppercase.** The paster passes lowercase through, but the editor only tokenises uppercase reserved words. *(Confirmed.)* Whether the compiler accepts lowercase keywords is **unverified**.
- The editor tokenises reserved words as whole words only (`ENDX` and `TOP` are left alone), including inside strings and comments. *(Confirmed.)*

## Testing

Standing TDD waiver (see root `CLAUDE.md`). The user runs the manual test script in `<name>.md` in the emulator once the PR is merged (see "Branches, PRs and review" in the root `CLAUDE.md`). A failure is fixed in a new PR.
