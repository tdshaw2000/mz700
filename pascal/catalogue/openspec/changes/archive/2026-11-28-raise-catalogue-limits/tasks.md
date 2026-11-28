# Tasks

4T has a standing TDD waiver. Host-side verification is `pas2mzf` accepting the source. The owner runs the `.md` steps in the emulator after merge. Group 1 must be run and answered before group 2 is merged.

## 1. Check the new data area is RAM

- [x] 1.1 In `pascal/memprobe.pas`, set `TITLELENGTH` 30, `MAXTRACKS` 20 and `MAXALBUMS` **40** (deliberately more than the catalogue's 20, so the check covers `983E`–`FFFF`), and add a RAM check, as design.md describes. It runs two passes, the address's low byte then its complement. Each pass writes every byte of `COLLECTION` one byte at a time with `POKE(A, CHR(...))`, prints and scrolls at least 25 lines, reads back with `PEEK(A, CHAR)` (manual 2.3.5.7 and 2.3.6.7), and prints `RAM OK` or the first bad address in hex. An `INTEGER` `POKE` would write two bytes, and at `FFFF` would wrap to `0000`. The low byte of a negative address needs care, since `MOD` of a negative may be negative. All of the check's variables are locals in a procedure. Verify:
  - `pas2mzf` succeeds.
  - The probe's `TYPE` and `VAR` blocks are unchanged, and its `TITLELENGTH` and `MAXTRACKS` match the values task 2.1 will set.
  - Address arithmetic can't overflow (`ADDR` is negative above `7FFF`).
- [x] 1.2 Update `pascal/memprobe.md`:
  - expected sizes (`COLLECTION` 26562 at 40 albums), the `RAM OK` line, and "then `Run?` again" at the end of step 2
  - the copy instruction, naming the limit `CONST`s as well as `TYPE` and `VAR`
  - a note that, until task 2.3, the probe deliberately differs from the catalogue (40 albums), so its addresses aren't the catalogue's

  Verify: every printed line has an expected value.

## 2. Raise the catalogue's limits

- [x] 2.1 In `pascal/catalogue/catalogue.pas`, set `TITLELENGTH` 30, `MAXTRACKS` 20 and `MAXALBUMS` 20, and nothing else. Verify: `pas2mzf` succeeds, and a model of the `S` and `L` output gives 37, 30, 33 and 39 columns at most.
- [x] 2.2 Update `pascal/catalogue/catalogue.md`:
  - **intro:** the new limits
  - **copy instruction:** names the limit `CONST`s
  - **step 14:** `THE DARK SIDE OF THE MOON (1973)` is no longer cut
  - **step 18:** 20 tracks, with the album renamed from `TWELVE` to `TWENTY`
  - **a new step 19:** `S` then `3`. `> S` is the top line, then `ALBUM NUMBER? 3`, the header, the artist and `T1` to `T20`, all on screen with nothing scrolled off. This checks the design's screen-fit claim.
  - **step 21 (was 20):** the 30-character cuts
  - **step 24 (was 23):** fill to `ADDED ALBUM 20`

  Verify: one step per scenario of the modified and added requirements.
- [x] 2.3 Set `memprobe.pas`'s `MAXALBUMS` back to 20, and its expected `COLLECTION` size in `memprobe.md` to 13282, so the probe mirrors the catalogue again. Verify: the probe's limit `CONST`s, `TYPE` and `VAR` blocks match `catalogue.pas` exactly.

## 3. Record the results

- [x] 3.1 After the owner's runs, including a probe run at 20 albums after task 2.3 (`COLLECTION` expected at `CC1E`), update `pascal/CLAUDE.md`'s memory map: the probe's measured 20-album addresses, the RAM check result for `D000`–`EFFF`, the new End Address, and when RAM top must be lowered. Replace "stores and reads back data up to `FFFF`" with what the full test showed. Verify: every figure names the commit it was measured at.

## Workflow follow-up

- Group 1 goes in its own PR first. The owner runs the probe, and the result decides whether group 2 uses the default RAM top or `CFFF`. If it's `CFFF`, revise the design and the load steps before group 2.
- Group 2 is a second PR, then the owner runs the full manual test, then task 3.1 and the archive.
