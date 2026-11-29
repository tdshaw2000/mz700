# Tasks

4T has a standing TDD waiver. Each task's host-side check is:
- `pas2mzf` accepts the source
- no identifiers clash in their first 10 characters
- every new output line fits in 39 columns

The owner runs `catalogue.md` in the emulator after the PR merges.

## 1. Tape name and save

- [x] 1.1 In `catalogue.pas`, add:
  - the `CONST`s: `SAVECOMMAND='W'`, `LOADCOMMAND='R'`, `TAPENAMELENGTH=8`, `DEFAULTTAPENAME='MUSICCAT'`
  - a `TYPE` for the name, `ARRAY[1..TAPENAMELENGTH] OF CHAR`
  - a procedure that asks `FILE NAME (MUSICCAT)?`, with the prompt built from `DEFAULTTAPENAME`, and builds the name, defaulting, cutting or padding it (design decision 2)
  - the two functions for the block start and size (decision 1)
  - `W`, which saves with one `TOUT` and shows `SAVED n ALBUMS`

  Don't reorder or add to the persistent `VAR`s. Verify: the host-side checks pass, and `ALBUMCOUNT`, `ALBUMYEAR`, `ALBUMSTART`, `POOLUSED` and `TEXTPOOL` are still declared in the same order, with nothing declared between them.
- [x] 1.2 In `SHOWHELP` and `RUNCOMMAND`, add the `W` and `R` lines and change the `Q` line to `QUIT (UNSAVED ALBUMS ARE LOST)`. Verify: help gives eight lines, each 39 columns or fewer.
- [x] 1.3 In `catalogue.md`:
  - add a "Tape layout" note: the save depends on the five persistent variables being declared first and in this order, and only files saved by `W` should be loaded with `R`
  - update the Help and Command prompt steps
  - add steps for the Tape file name scenarios (default, typed, cut) and the Save to tape scenarios, including the save of an empty catalogue, with what to do at `↓ RECORD.PLAY`

  Verify: there's one step per scenario.

## 2. Load and check

- [x] 2.1 Add `R`, which loads with one `TIN` at the block start, then runs the check (design decision 3). The per-album checks are nested inside the count check, not combined with `AND`. It shows `LOADED n ALBUMS`, or empties the catalogue and shows `BAD TAPE - CATALOGUE EMPTIED`. Verify: the host-side checks pass, and a throwaway Python model of the check accepts the Abbey Road example's index and rejects `PROBEDAT`'s first 804 bytes. The model is a scratch script, not committed under `tools/`. Take those bytes from the owner's saved `.tmz` in the emulator folder, which is never copied into the repo here.
- [x] 2.2 In `catalogue.md`, add steps for the Load from tape scenarios (after a restart, replacing albums, a full catalogue round trip) and for the Loaded data check scenario, which uses the tape probe's `PROBEDAT` file. Add an "If it goes wrong" note: if `TIN` can't find the name, try SHIFT+BREAK and record what happens, because both are **unverified**. Add a final step: the owner sends the full catalogue's `.tmz` name, and a one-off host check confirms that the header size equals 804 + `M`'s bytes used, and that the load address is `C438` (`B68C` before design decision 6). Verify: there's one step per scenario.

## 3. Record the results

- [x] 3.1 After the owner's run, record in `pascal/CLAUDE.md`:
  - the new End Address and the stack headroom left below the lowest global (`C411` since design decision 6)
  - whether any `Out of RAM` appeared
  - anything seen for a wrong name or SHIFT+BREAK

  Fold in the two carry-overs from the #37 review:
  - `tapeprobe.md` step 1 should say the named constant is confirmed
  - the trampoline detail in `pascal/CLAUDE.md` should say: stubs at `1320`–`134F`, a shared body at `1354`, which sets `SP=10F0` before `OUT (E3)`

  Verify: every figure names its commit.
- [x] 3.2 Do this only if `POOLSIZE` had to be lowered: make `memprobe.pas` and `tapeprobe.pas` mirror the new `CONST`, and update their `.md` files' expected addresses and sizes. Verify: the declaration blocks match `catalogue.pas` exactly.

## Workflow follow-up

- Groups 1 and 2 can be one PR. The owner runs the full manual test after it merges, because the save steps need a load to prove the tape is right.
- After task 3.1, sync the spec delta into the main spec and archive the change.
