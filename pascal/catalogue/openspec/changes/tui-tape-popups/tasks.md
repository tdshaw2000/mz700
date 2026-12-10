# Tasks

4T has a standing TDD waiver. Each code task's host-side check is:
- `python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas` accepts the source
- no two identifiers clash in their first 10 characters
- every string the program prints is 39 characters or fewer, and each popup row is exactly 40
- the `VAR` block is unchanged (`git diff` shows no change between `VAR` and the first `PROCEDURE`)

The owner runs `catalogue.md` in the emulator after the PR merges.

## 1. The tape popup

- [ ] 1.1 In `catalogue.pas`, add the constants from design decisions 2 and 3:
  - the rows, `TAPENAMEROW` and `RESULTROW`
  - the text column, `TEXTCOLUMN`, and the list bar's width, `BARWIDTH`
  - the titles, `SAVETITLE` and `LOADTITLE`
  - `FILENAMETEXT` and `PRESSAKEY`

  Use the titles in `SHOWHELP`, `FILENAMETEXT` in `READTAPENAME`'s prompt and `PRESSAKEY` in `RUNLINEMODE`. Verify: the host-side checks pass.
- [ ] 1.2 Split the transfer from the result (decision 3):
  - `SAVETAPE(NAME)` only saves.
  - `LOADTAPE(NAME,VALID)` loads, checks, and empties the catalogue on failure.
  - Neither prints anything.

  Verify: the host-side checks pass.
- [ ] 1.3 Add `TAPEBODY`, `OPENTAPE` and `TAPERESULT` (decision 1) and `TAPEPOPUP` (decision 4):
  1. release
  2. draw
  3. prompt and read the name
  4. `MOVETO(RESULTROW-1,0)` and the transfer
  5. redraw the body with the result
  6. `PRESS A KEY` on row 24
  7. key and release
  8. `NEWSELECTION`, then `DRAWLIST`

  Verify: the host-side checks pass. A throwaway Python model of the screen writes gives exactly 40 characters for rows 1 to 23, leaves column 39 of row 24 untouched, and shows:
  - `SAVE TO TAPE` and `LOAD FROM TAPE` from column 2 of row 2
  - `FILE NAME COLLECTI` on row 4
  - `SAVED 2 ALBUMS`, `LOADED 37 ALBUMS` and `BAD TAPE - CATALOGUE EMPTIED` on row 6
- [ ] 1.4 Route `W` and `R` from `LISTSCREEN` to `TAPEPOPUP`, and remove them from `ISLINECOMMAND` and `RUNCOMMAND`. Verify: the host-side checks pass, and `grep` finds `SAVETAPE` and `LOADTAPE` called only from `TAPEPOPUP`.

## 2. Manual test

- [ ] 2.1 In `catalogue.md`:
  - **The intro:** `W` and `R` open the tape popup, and the line-mode keys are `A`, `M` and `H`.
  - **"The development build":** the floor is 500 (design decision 5).
  - **Move the generate steps** (53 to 57) to the release build, with their figures unchanged. Step 58 keeps its load but drops the Load after a restart tag (design decision 5).
  - **Rewrite the save and load steps** (7, 35, 36 and 58 to 62, R4, R6 to R8, R20 and R21) for the popup. Add a step for each scenario of the Tape popup requirement and for Save keeps the selection.
  - **Record:** the rows 4T's messages land on, whether anything scrolled, and how long opening and the redraw take.
  - **"Loading a built tape"** uses the popup.

  Verify: there's one step per scenario in the delta spec, each naming its scenario, and no step still expects `W` or `R` to clear the screen.

## 3. Record the results

- [ ] 3.1 After the owner's run, record in `pascal/CLAUDE.md`:
  - the End Address and the symbol table size needed
  - the development `POOLSIZE`, with its lowest global and headroom
  - the rows 4T's tape messages used inside the popup
  - the popup's timings

  Update `catalogue.md`'s figures to match. Verify: every figure names its commit.

## Workflow follow-up

- After task 3.1, sync the delta into the main spec and archive the change.
