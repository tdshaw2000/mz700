# Tasks

4T has a standing TDD waiver. Each code task's host-side check is:
- `python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas` accepts the source
- no two identifiers clash in their first 10 characters
- every string the program prints is 39 characters or fewer, and the popup's row-24 bar is exactly 38
- the `VAR` block is unchanged (`git diff` shows no change between `VAR` and the first `PROCEDURE`)

The owner runs `catalogue.md` in the emulator after the PR merges.

## 1. Drawing the popup

- [x] 1.1 In `catalogue.pas`, add:
  - the `CONST`s from design decisions 2 and 5: the layout constants, the frame characters, `CURSORLEFT`, `ENTERKEY` and `BREAKKEY`
  - `DIGITS`
  - the row writers and the `| ` … ` |` wrapper (decision 3)
  - the track lookup (decision 4)
  - the procedures that draw the whole popup, rows 2 to 22, and rows 5 to 22, each with one `MOVETO` (decision 1)

  Verify: the host-side checks pass. A throwaway Python model of the row writers gives exactly 40 characters for every row of the Show an album scenario's popup, with `ABBEY ROAD` starting in column 2 of row 2, ` 1 COME TOGETHER` in column 2 of row 6, and a 32-character title ending in column 36.

## 2. Keys and the list

- [x] 2.1 Add `SHOWPOPUP` with its key loop: browse, scroll, close, and a wait for release after the opening key and after each key (decision 5). In `LISTSCREEN`, route `S` and ENTER to it when albums exist. Verify: the host-side checks pass, and a throwaway Python model of the scroll limits gives `FIRSTTRACK` from 1 to 24 for 40 tracks, and 1 only for 17 tracks.
- [x] 2.2 Remove `S` from `ISLINECOMMAND` and `RUNCOMMAND`, delete `SHOWALBUM` and `SHOWTRACKS`, and change `SHOWHELP`'s `S` line to `S/ENTER  SHOW THE SELECTED ALBUM` (decision 6). Verify: the host-side checks pass, and `grep` finds no remaining reference to `SHOWALBUM` or `SHOWTRACKS`.
- [x] 2.3 In `catalogue.md`:
  - **The intro's command table:** `S` and ENTER open the popup, and a short table gives the popup's keys. Drop `S` from the line-mode keys, and the note that `S` shows all 32 characters becomes "the popup".
  - **The manual test:** rewrite the showing steps (now 24 and 25) for the popup. Add a step for each scenario of Show an album, Browsing albums in the popup, Scrolling the track list and Closing the popup. Use the existing 40-track `FORTY` album and the 20-track album 12 for scrolling, and the 30-album list for Close on another page.
  - **The paging steps** (now 32, 33 and 38) move to `M`, as the modified Paging scenarios describe. Exactly one page has no pause uses 18 albums.
  - **Timing:** add a step that asks the owner to time, by eye, opening, one browse and one scroll.
  - **The frame's `|`:** the first popup step asks the owner to record what code 124 shows (*unverified*).
  - **Album counts:** Exactly one page has no pause needs exactly 18 albums. The 4 hand-added albums come first, so the generate steps change (for example, generate 14 first). If the development `POOLSIZE` changes, work out the generator counts in steps 37–46 again with the host model, as `catalogue.md` says.
  - **Selection after a command:** the steps for its scenarios stay, and the Close scenarios cover the popup's part.

  Verify: there's one step per scenario in the delta spec, each naming its scenario, and no step still expects `S` to page or to end at `PRESS A KEY`.

## 3. Record the results

- [x] 3.1 After the owner's run, record in `pascal/CLAUDE.md`:
  - the End Address and the symbol table size needed
  - the development `POOLSIZE` that worked, with its lowest global and headroom
  - the timings for opening, browsing and scrolling, as the owner saw them
  - whether the wrap from row 23 to row 24 scrolled
  - that code 124 (`|`) shows as a checkerboard graphic (seen at `689b2d6`), in "Screen output"

  Update `catalogue.md`'s development `POOLSIZE` and symbol table size to the values that worked. Verify: every figure names its commit.

## Workflow follow-up

- Groups 1 and 2 are one PR, since neither can be run alone. Group 3 is a docs PR after the owner's run.
- After task 3.1, sync the delta into the main spec and archive the change.
