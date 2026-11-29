# Tasks

4T has a standing TDD waiver. Each task's host-side check is that `pas2mzf` accepts the source and that no identifiers clash in their first 10 characters. A Python model also checks any new output layout. The owner runs `catalogue.md` in the emulator after each PR merges.

## 1. Packed storage with add, list and show

- [x] 1.1 In `catalogue.pas`, replace the fixed `ALBUMS` record array with the pool, its counter, the index arrays and the album count, declared in that order, with the new constants (design.md). Rewrite `A` to append with roll-back, and `L` and `S` to read from the pool. `L` uses the 3-digit number and the 13-character artist. Verify: a model of `L` and `S` reproduces every spec example, all lines are ≤ 39 columns, and the 48-byte layout of the Abbey Road example matches.
- [x] 1.2 Update `catalogue.md`:
  - the intro and limits
  - the new cut text (32 characters)
  - the `L` line format
  - the 40-track step
  - the pool-full steps, set up with the generator (group 3):
    1. Generate until `CATALOGUE FULL`. If `M` then shows fewer than 5 bytes free, step 2 can't run, because `A` answers `CATALOGUE FULL` straight away. In that case go straight to step 4 and run step 2 on another attempt: quit, rerun the program, and generate fewer albums so more room is left. (Superseded by #29: the generator now has a fixed seed, so every run gives the same albums, and `catalogue.md` gives the exact counts with no retry.)
    2. Add an album by hand with a 32-character name, artist and track titles until `CATALOGUE FULL - ALBUM NOT ADDED`. At 40 tracks that album would take 1387 bytes, the largest possible album. The generator stopped because an album no bigger than that didn't fit, so this one is certain to overflow before `ALBUM FULL`.
    3. Read the free byte count `F` from `M`'s summary. Add one album sized to leave fewer than 5 bytes free. An album takes name length + artist length + 3 bytes, plus 33 for each 32-character track. Any `F` from 5 to 1387 can be filled exactly, with 0–40 tracks and names of 1–32 characters. Give the formula, with a worked example.
    4. `A` then gives `CATALOGUE FULL`.

  Verify: one step per modified scenario.

## 2. Paging

- [x] 2.1 Add the line counter, the stop flag and the page-wait procedure (`INCH`, then wait for release). Use them in `L` and `S`. Verify: a model shows the page break after line 22.
- [x] 2.2 Add `catalogue.md` steps for the Paging scenarios, and for `S` paging a generated album with more than 20 tracks. Use at least 45 generated albums, so a second pause is reached for the held-SPACE step, and a stop with `Q`. The tester checks for `GENERATED 45` (or `L` showing at least 45 albums) and reruns if not, since about 3% of runs don't fit 45. Verify: one step per scenario.

## 3. Memory dump and generator

- [x] 3.1 Add `M`: the summary, the paged index, `DUMP FROM BYTE?` with the paged hex dump, and `GENERATE HOW MANY?` with the generator. Add `M  MEMORY DUMP` to help. Verify: the summary, index and dump lines are ≤ 39 columns, and a model of the dump reproduces the spec's `0A 41 42 42 45 59 20 52  .ABBEY R` line.
- [x] 3.2 Add `catalogue.md` steps for the Memory summary, Pool dump and Test data generator scenarios, including the bad-answer and skip-a-long-index scenarios, and for the updated Help and Command prompt. Note for the tester that a length or count byte from 32 to 95 shows as a character in the dump. Verify: one step per scenario.

## 4. Memory probe

- [x] 4.1 Make `memprobe.pas` mirror the new limit `CONST`s, `TYPE` and `VAR` blocks, and update `memprobe.md`'s expected sizes and addresses. Verify: the blocks match `catalogue.pas` exactly.

## 5. Record the results

- [ ] 5.1 After the owner's runs, update `pascal/CLAUDE.md`'s memory map with the new End Address and probe figures, and record any findings: `:2:H`, the held-key repeat, `RANDOM(0)` failing with error 2 on the MZ-700 build (#29), the symbol table. Fold in the carry-overs from #23 round 3:
  - narrow the `C-` finding to what was tested
  - give `INCH` its own "From the key probe" subsection
  - add the missing full stop after *Confirmed*
  - in `keyprobe.md`, say "may look the same"

  Verify: every figure names its commit.

## Workflow follow-up

- Implementation can be split into PRs by group, so each can be reviewed on its own. The manual tests for groups 1 and 2 need the generator from group 3, so the owner runs the full manual test once group 3 has merged.
- After the last group merges and the owner has run the tests and the probe, do task 5.1, then archive.
