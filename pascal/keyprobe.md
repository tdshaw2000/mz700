# keyprobe

Checks single-key input on the MZ-700, before the catalogue's paging is built on it. Paging should continue when SPACE is pressed, without ENTER, so the program has to see one key at a time.

4T reads whole lines with `READLN`/`READ`. For single keys the manual offers `INCH` (2.3.2.2), which checks the keyboard and returns the key pressed, or `CHR(0)` if none. The manual says to use it with compiler option `C-` (3.2). With the default `C+`, 4T itself checks the keyboard at the start of every loop and procedure, which would compete with `INCH` for the same keypresses. Line 2, `(*$C-*)`, turns that off.

On the MZ-700, all of this is **unverified**:
- whether `INCH` works
- what codes SPACE and ENTER return
- whether `Q` returns 81, which the program needs in order to stop
- whether one press gives one code, or repeats while the key is held
- whether `C-` is needed

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode) and get to the editor's `>` prompt. Then use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/keyprobe.pas --copy-to <emulator folder>
   ```
   This writes `pascal/build/KEYPROBE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `KEYPROBE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,KEYPROBE`.
4. `L1,32767`.
   - **Expect:** 15 lines, numbered 1 to 15, with line 2 being `(*$C-*)`.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `keyprobe.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 15 lines, numbered 10 to 150, with line 20 being `(*$C-*)`.

## Manual test

### Run 1: with `C-`

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
2. Press `Y`.
   - **Expect:** `PRESS KEYS, Q TO QUIT`.
3. Press, one at a time: SPACE, ENTER, `A`, then `1`.
   - **Expect:** one `CODE` line per key, with nothing else echoed.
   - **Record** each code, and whether a key held down gives one line or keeps repeating.
4. Press `Q`.
   - **Expect:** `CODE  81`, then the program ends. 4T then shows its editor `>`, possibly via `Run?`.
   - **If `Q` doesn't end it** (another code, or no code at all), the program loops forever. Try PC SHIFT+ESC, though stopping a run that way is **unverified**. Failing that, reset the emulator. Either way, record what you saw: that's a result in itself.

### Run 2: without `C-`

5. Delete the option line: `D2,2` if you loaded the `.mzf`, or `D20,20` if you pasted. Then `C` + ENTER and `Y`.
6. Repeat steps 3 and 4.
   - **Record** whether anything changes: keys missed, the program pausing, or anything else.
   - Without `C-`, 4T's own keyboard check may take keypresses before `INCH` sees them (manual 3.2), so `Q` may never quit. Use the same way out as in step 4.

## Results (2026-11-28, both runs)

The five listed questions are now settled; see `pascal/CLAUDE.md` for the record. Stopping a run with PC SHIFT+ESC wasn't needed, so it's still untested.

| Key | Code |
|---|---|
| SPACE | 32 |
| ENTER | **102** (not 13) |
| `A` | 65 |
| `1` | 49 |
| `Q` | 81, and the program quits |

- Holding a key gives repeated `CODE` lines. Whether `INCH` returns the key continuously, or with `CHR(0)` gaps, is **unverified** (see `pascal/CLAUDE.md`). The probe prints nothing for `CHR(0)`, so both may look the same. The catalogue's paging later settled it: the key reads continuously while held, with no `CHR(0)` gaps (see `pascal/CLAUDE.md`).
- Runs 1 and 2 behaved the same: in this tight `REPEAT` loop of `INCH` calls, no presses were missed under the default `C+`. Whether `C+` takes keypresses away in other kinds of program is **unverified**.
