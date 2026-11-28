# memprobe

Measures where Hisoft Pascal 4T puts a program's data on the MZ-700, and whether that memory really holds data. It:
- runs a two-pass RAM check over the whole of `COLLECTION`
- prints the address and size of each of the catalogue's global variables
- prints the address of a local variable, which shows roughly where the stack is

Comparing these with the catalogue's compile `End Address` gives the free memory, which decides how far the catalogue's limits can be raised.

**Its limit `CONST`s (`MAXALBUMS`, `MAXTRACKS`, `TITLELENGTH`), `TYPE` block and `VAR` block must match `catalogue/catalogue.pas` exactly.** If you change the catalogue's limits, types or variables, copy them here too and re-run the probe. The manual says global variables are allocated from the top of memory downwards (Appendix A3.2). So their addresses should depend on RAM top and the variables' sizes, not on how much code a program has, and the probe should report the same addresses the catalogue gets. That the code size doesn't matter is **unverified** on the MZ-700: the catalogue's own addresses haven't been measured.

For `raise-catalogue-limits`, the probe was first run with `MAXALBUMS` 40, so the RAM check covered `983E`–`FFFF`. Both passes were `RAM OK`, as recorded in the memory map in `pascal/CLAUDE.md`. It now mirrors the catalogue again.

Load 4T as usual, pressing ENTER at all three loader prompts (see `pascal/CLAUDE.md`). The figures are only valid for those defaults.

## How the RAM check works

It runs two passes over every byte of `COLLECTION`. The first writes the low byte of each byte's own address, and the second writes the complement (255 minus that). After writing, each pass prints 25 `SCROLLING` lines before reading back. Video RAM reads back whatever was written, so an immediate read could pass even if the area were still screen memory. Printing in between also shows whether 4T's own output disturbs the area.

The results are printed after both passes, so they're still on screen at the end.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode) and get to the editor's `>` prompt. Then use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/memprobe.pas --copy-to <emulator folder>
   ```
   This writes `pascal/build/MEMPROBE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `MEMPROBE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,MEMPROBE`.
4. `L1,32767`.
   - **Expect:** 92 lines, numbered 1 to 92.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `memprobe.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 92 lines, numbered 10 to 920.

## Manual test

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
2. Press `Y`.
   - **Expect:** `SCROLLING 1` to `SCROLLING 25` twice, one block per pass. Writing the data area a byte at a time takes a while, so there may be a pause before each block.
   - **Expect** then: the heading `MEMORY PROBE: ADDR (HEX) SIZE`, then one line each for `COLLECTION`, `ENTRY`, `EMPTY` and `QUITTING`, then `PASS 1 …`, `PASS 2 …` and a `STACK` line, then one empty line and the editor's `>`. There's no `Run?`: 4T skips it after this program (see `pascal/CLAUDE.md`).
   - **Expect** these sizes: `COLLECTION` 13282, `ENTRY` 30, `EMPTY` 1, `QUITTING` 1.
   - **Expect** these addresses: `COLLECTION` `CC1E`, `ENTRY` `CC00`, `EMPTY` `CBFF`, `QUITTING` `CBFE`, and `STACK` `CBF6`. Each run so far has put the stack local 8 bytes below the lowest global.
   - **Expect** `PASS 1 RAM OK` and `PASS 2 RAM OK`. The 40-album run already showed `983E`–`FFFF` holds data.
   - **Record** both `PASS` lines exactly. A `BAD AT xxxx` line gives the first address that didn't hold its value. Also record all five addresses, and anything odd on screen during the run: garbage characters, a hang, or noise.
3. If a `Run?` does appear instead, press any key other than `Y`.
   - **Expect:** back at the editor `>` prompt.

If the screen fills with garbage or the program hangs, writing to `D000`–`EFFF` probably reached video RAM or I/O. That's a result in itself: reset the emulator and report what you saw.

`:4:H` prints a 4-digit hex number on the MZ-700 build (manual 2.3.1.1). This was confirmed by the first run, which printed `COLLECTION F4E6`.
