# memprobe

Measures where Hisoft Pascal 4T puts a program's data on the MZ-700. It prints the address and size of each of the catalogue's global variables, and the address of a local variable, which shows roughly where the stack is. Comparing these with the catalogue's compile `End Address` gives the free memory, which is what decides how far the catalogue's limits can be raised.

**Its `TYPE` and `VAR` blocks must match `catalogue/catalogue.pas` exactly.** If you change the catalogue's types, variables or limits, copy them here too and re-run the probe. The manual says global variables are allocated from the top of memory downwards (Appendix A3.2). So their addresses should depend on RAM top and the variables' sizes, not on how much code a program has, and the probe should report the same addresses the catalogue gets. That the code size doesn't matter is **unverified** on the MZ-700: the catalogue's own addresses haven't been measured.

Load 4T as usual, pressing ENTER at all three loader prompts (see `pascal/CLAUDE.md`). The figures are only valid for those defaults.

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
   - **Expect:** 42 lines, numbered 1 to 42.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `memprobe.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 42 lines, numbered 10 to 420.

## Manual test

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
2. Press `Y`.
   - **Expect:** six lines: a heading, one line each for `COLLECTION`, `ENTRY`, `EMPTY` and `QUITTING` (a 4-digit hex address and a size), then a `STACK` line with a hex address.
   - **Expect** these sizes: `COLLECTION` 2842, `ENTRY` 20, `EMPTY` 1, `QUITTING` 1.
   - **Record** all five addresses exactly as shown.
3. Press any key other than `Y` at `Run?`.
   - **Expect:** back at the editor `>` prompt.

`:4:H` prints a 4-digit hex number on the MZ-700 build (manual 2.3.1.1). This was confirmed by the first run, which printed `COLLECTION F4E6`.
