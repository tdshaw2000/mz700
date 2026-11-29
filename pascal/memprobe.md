# memprobe

Measures where Hisoft Pascal 4T puts a program's data on the MZ-700, and whether that memory really holds data. It:
- runs a two-pass RAM check over the catalogue's whole data area, from its lowest global, `QUITTING`, to the end of `TEXTPOOL` at `FFFF`
- prints the address and size of each of the catalogue's global variables
- prints the address of a local variable, which shows roughly where the stack is

Comparing these with the catalogue's compile `End Address` gives the free memory, which decides how far the catalogue's limits can be raised.

**Its limit `CONST`s (`MAXALBUMS`, `MAXTRACKS`, `TITLELENGTH`, `POOLSIZE`), `TYPE` block and `VAR` block must match `catalogue/catalogue.pas` exactly.** If you change the catalogue's limits, types or variables, copy them here too and re-run the probe. The manual says global variables are allocated from the top of memory downwards (Appendix A3.2). So their addresses should depend on RAM top and the variables' sizes, not on how much code a program has, and the probe should report the same addresses the catalogue gets. That the code size doesn't matter is **unverified** on the MZ-700. The catalogue's `M` now shows its own `POOL AT` and `INDEX AT` addresses (step 8 of `catalogue/catalogue.md`), and they should equal this probe's `TEXTPOOL` and `ALBUMSTART`.

For `raise-catalogue-limits`, the probe was first run with `MAXALBUMS` 40, so the RAM check covered `983E`–`FFFF`. Both passes were `RAM OK`, as recorded in the memory map in `pascal/CLAUDE.md`. For `add-packed-storage`, it mirrors the packed layout: one 18000-byte `TEXTPOOL` (first 20000, lowered in #30 to clear the code), its counter, the index arrays, the album count, and the paging globals. For `add-tape-storage`, the pool is 14500 bytes, lowered from 18000 to leave room for the tape code, which moves every global up 3500 bytes.

Load 4T as usual, pressing ENTER at all three loader prompts (see `pascal/CLAUDE.md`). The figures are only valid for those defaults.

## How the RAM check works

It runs two passes over every byte of the data area. The first writes the low byte of each byte's own address, and the second writes the complement (255 minus that). After writing, each pass prints 25 `SCROLLING` lines before reading back. Video RAM reads back whatever was written, so an immediate read could pass even if the area were still screen memory. Printing in between also shows whether 4T's own output disturbs the area.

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
   - **Expect:** 115 lines, numbered 1 to 115.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `memprobe.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 115 lines, numbered 10 to 1150.

## Manual test

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
2. Press `Y`.
   - **Expect:** `SCROLLING 1` to `SCROLLING 25` twice, one block per pass. Writing the data area a byte at a time takes a while, so there may be a pause before each block.
   - **Expect** then: the heading `MEMORY PROBE: ADDR (HEX) SIZE`, then one line each for `TEXTPOOL`, `POOLUSED`, `ALBUMSTART`, `ALBUMYEAR`, `ALBUMCOUNT`, `LINESSHOWN`, `STOPPED`, `RANDOMSTAT` (`RANDOMSTATE`), `ENTRY`, `EMPTY` and `QUITTING`, then a `CHECKED` line giving the start and size of the area checked, then `PASS 1 …`, `PASS 2 …` and a `STACK` line, then one empty line and the editor's `>`. There's no `Run?`: 4T skips it after this program (see `pascal/CLAUDE.md`).
   - **Expect** these addresses and sizes, predicted from the allocation rule above (globals from `FFFF` down, in declaration order, with no gaps):

     | Line | Address | Size |
     |---|---|---|
     | `TEXTPOOL` | `C75C` | 14500 |
     | `POOLUSED` | `C75A` | 2 |
     | `ALBUMSTART` | `C5CA` | 400 |
     | `ALBUMYEAR` | `C43A` | 400 |
     | `ALBUMCOUNT` | `C438` | 2 |
     | `LINESSHOWN` | `C436` | 2 |
     | `STOPPED` | `C435` | 1 |
     | `RANDOMSTAT` | `C433` | 2 |
     | `ENTRY` | `C413` | 32 |
     | `EMPTY` | `C412` | 1 |
     | `QUITTING` | `C411` | 1 |
     | `CHECKED` | `C411` | 15343 |
     | `STACK` | `C409` | |

     Each run so far has put the stack local 8 bytes below the lowest global.
   - **Expect** `PASS 1 RAM OK` and `PASS 2 RAM OK`. The 40-album run already showed `983E`–`FFFF` holds data, and `C411`–`FFFF` lies inside that. The catalogue's lowest global must stay above its End Address inside 4T. That was `B0E7` before the tape commands. With them it's `BE10`, compiled with a 3000-byte symbol table, which leaves 1537 bytes for the stack below `C411` (*Confirmed*, `5041a76`, see `pascal/CLAUDE.md`).
   - **Record** both `PASS` lines exactly. A `BAD AT xxxx` line gives the first address that didn't hold its value. Also record every address, and anything odd on screen during the run: garbage characters, a hang, or noise.
3. If a `Run?` does appear instead, press any key other than `Y`.
   - **Expect:** back at the editor `>` prompt.

If the screen fills with garbage or the program hangs, writing to `D000`–`EFFF` probably reached video RAM or I/O. That's a result in itself: reset the emulator and report what you saw.

`:4:H` prints a 4-digit hex number on the MZ-700 build (manual 2.3.1.1). This was confirmed by the first run, which printed `COLLECTION F4E6`.
