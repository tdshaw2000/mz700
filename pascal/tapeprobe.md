# tapeprobe

Checks whether Hisoft Pascal 4T's `TOUT` and `TIN` (manual 2.3.5.8–9) can save and reload the catalogue's whole data block on the MZ-700. It:
- fills the block from `ALBUMCOUNT` up to the end of `TEXTPOOL` at `FFFF` with a known pattern
- saves it to tape with `TOUT` as `PROBEDAT`
- overwrites the block with the pattern's complement
- loads it back with `TIN`
- checks every byte against the pattern

**On the MZ-700 build, `TOUT` and `TIN` take an 8-character name** (`ARRAY[1..8] OF CHAR`), not the CPC manual's 12. Longer names give error 10, "Wrong type". *Confirmed*: see `pascal/CLAUDE.md`.

**Its limit `CONST`s, `TYPE` block and `VAR` block must match `catalogue/catalogue.pas` exactly,** as in `memprobe`, so the block sits where the catalogue's does.

## Why

The block ran from `B68C` to `FFFF` in the first runs, with an 18000-byte pool. With the 14500-byte pool of `add-tape-storage` it runs from `C438`, so most of it, about 80%, is in `D000`–`FFFF`. That range is either plain RAM or video RAM plus the I/O ports, depending on the bank selected (owner's manual 4.2.1, 4.2.5). The cassette is driven through the 8255 at `E000`–`E003` (owner's manual 4.3.1), so the I/O bank has to be selected while the monitor's tape routines run. The question was whether 4T's `TOUT` and `TIN` still read and write the RAM underneath, and whether loading into `FF00`–`FFFF`, which the owner's manual calls the monitor's work area (2.8.1), is safe. The first run answered both: yes. The results are in `pascal/CLAUDE.md`.

The catalogue can only save to tape the simple way if both work.

## The pattern

Each byte holds the low byte of its own address: `C438` holds `38`, `C439` holds `39`, and so on. Before the load, every byte is set to 255 minus that value. So a `TIN` that loads nothing gives 15304 bad bytes. A range that went wrong shows up as its first and last bad addresses. A first bad address of `D000` or `FF00` points at the bank or the monitor work area.

The saved `.tmz` can also be checked against the same pattern on the host. That separates a bad save from a bad load. There's no committed tool for this: it's a one-off script that unwraps the `.tmz` the way `tools/tests/tape_fixture.py` does. A host-side tool would come later, test first, if the catalogue needs one.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode), pressing ENTER at all three loader prompts (see `pascal/CLAUDE.md`), and get to the editor's `>` prompt. Then use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/tapeprobe.pas --copy-to <emulator folder>
   ```
   This writes `pascal/build/TAPEPROBE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `TAPEPROBE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,TAPEPROBE`.
4. `L1,32767`.
   - **Expect:** 104 lines, numbered 1 to 104.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `tapeprobe.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 104 lines, numbered 10 to 1040.

## Manual test

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
   - **Record** any `*ERROR*`. The first run compiled with the literal `'PROBEDAT'` typed into both calls. This version passes the named constant `TAPENAME` instead, which compiles and works (*Confirmed*, see `pascal/CLAUDE.md`).
2. Press `Y`.
   - **Expect:** `TAPE PROBE: ADDR (HEX) SIZE`, then `BLOCK C438 15304`. There's a pause while the block is filled, a byte at a time. Then `READY TO SAVE PROBEDAT` and `PRESS A KEY`.
   - **Record** the `BLOCK` line if it differs.
3. Get the emulator's tape (CMT) ready to record to a **new** file, then press a key. mz800emu adds a save to the end of a `.tmz` that's already mounted, and `TIN` loads the first `PROBEDAT` it finds, so an old copy in the same file would be loaded instead. The catalogue's bad-tape step needs a file holding only this save.
   - **Expect:** `↓ RECORD.PLAY`, which the CMT answers, then `WRITING PROBEDAT`. Then `SAVED`, another pause while the block is overwritten, `MOUNT THE SAVED TAPE` and `PRESS A KEY`.
   - **Record** the name of the `.tmz` the save created.
4. Mount that `.tmz` for playback, then press a key.
   - **Expect:** `LOADING`, `↓ PLAY`, `Found PROBEDAT` and `Loading`, the last two in lowercase. Then `LOADED`, then a pause while every byte is checked.
5. Read the result.
   - **Expect:** `TAPE OK`, then one empty line and the editor's `>`, or `Run?`. If `Run?` appears, press any key other than `Y`.
   - Otherwise, **record** the three lines exactly: `FIRST BAD xxxx`, `LAST BAD xxxx` and `BAD BYTES n`.
6. Tell Claude the `.tmz` file name, so the saved bytes can be checked against the pattern on the host. The file stays in the emulator folder, not the repo.

### If it goes wrong

Any of these is a result in itself. Record what you saw, reset the emulator, and report it:

- **A hang or crash during the save or load.** Note whether `SAVED` or `LOADED` appeared. A crash during the load would suggest it overwrote the monitor's work area at `FF00`–`FFFF`.
- **Garbage on screen during the load.** That suggests `TIN` wrote into video RAM at `D000`+.
- **The load never finds the file.** Note what is on screen. How `TIN` behaves when the name doesn't match is **unverified**. The owner's manual gives SHIFT+BREAK for stopping a save (5.2.5). That it also stops a load is assumed, and **unverified**. Try it before resetting, and record whether the program carries on, ends, or hangs.
