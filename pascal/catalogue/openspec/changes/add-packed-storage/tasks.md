# Tasks

4T has a standing TDD waiver. Each task's host-side check is that `pas2mzf` accepts the source and that no identifiers clash in their first 10 characters. A Python model also checks any new output layout. The owner runs `catalogue.md` in the emulator after each PR merges.

## 1. Packed storage with add, list and show

- [ ] 1.1 In `catalogue.pas`, replace the fixed `ALBUMS` record array with the pool, its counter, the index arrays and the album count, declared in that order, with the new constants (design.md). Rewrite `A` to append with roll-back, and `L` and `S` to read from the pool. `L` uses the 3-digit number and the 13-character artist. Verify: a model of `L` and `S` reproduces every spec example, all lines are ≤ 39 columns, and the 48-byte layout of the Abbey Road example matches.
- [ ] 1.2 Update `catalogue.md`:
  - the intro and limits
  - the new cut text (32 characters)
  - the `L` line format
  - the 40-track step
  - the pool-full steps, set up with the generator (group 3): generate until `CATALOGUE FULL`, then add an album by hand with long track titles until `CATALOGUE FULL - ALBUM NOT ADDED`. Repeat the generator until less than 5 bytes are free, then `A` gives `CATALOGUE FULL`.

  Verify: one step per modified scenario.

## 2. Paging

- [ ] 2.1 Add the line counter, the stop flag and the page-wait procedure (`INCH`, then wait for release). Use them in `L` and `S`. Verify: a model shows the page break after line 22.
- [ ] 2.2 Add `catalogue.md` steps for the Paging scenarios, with 30 albums from the generator, a SPACE held for a moment, and a stop with `Q`. Verify: one step per scenario.

## 3. Memory dump and generator

- [ ] 3.1 Add `M`: the summary, the paged index, `DUMP FROM BYTE?` with the paged hex dump, and `GENERATE HOW MANY?` with the generator. Add `M  MEMORY DUMP` to help. Verify: the summary, index and dump lines are ≤ 39 columns, and a model of the dump reproduces the spec's `0A 41 42 42 45 59 20 52  .ABBEY R` line.
- [ ] 3.2 Add `catalogue.md` steps for the Memory summary, Pool dump and Test data generator scenarios, including the bad-answer and skip-a-long-index scenarios, and for the updated Help and Command prompt. Note for the tester that a length or count byte from 32 to 95 shows as a character in the dump. Verify: one step per scenario.

## 4. Memory probe

- [ ] 4.1 Make `memprobe.pas` mirror the new limit `CONST`s, `TYPE` and `VAR` blocks, and update `memprobe.md`'s expected sizes and addresses. Verify: the blocks match `catalogue.pas` exactly.

## 5. Record the results

- [ ] 5.1 After the owner's runs, update `pascal/CLAUDE.md`'s memory map with the new End Address and probe figures, and record any findings: `:2:H`, the held-key repeat, `RANDOM`, the symbol table. Fold in the carry-overs from #23 round 3:
  - narrow the `C-` finding to what was tested
  - give `INCH` its own "From the key probe" subsection
  - add the missing full stop after *Confirmed*
  - in `keyprobe.md`, say "may look the same"

  Verify: every figure names its commit.

## Workflow follow-up

- Implementation can be split into PRs by group, so each can be reviewed and tested on its own.
- After the last group merges and the owner has run the tests and the probe, do task 5.1, then archive.
