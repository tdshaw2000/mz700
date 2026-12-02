# Tasks

4T has a standing TDD waiver. Each code task's host-side check is:
- `python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas` accepts the source
- no two identifiers clash in their first 10 characters
- every string the program prints is 39 characters or fewer, and the bottom bar is 38
- the `VAR` block is unchanged (`git diff` shows no change between `VAR` and the first `PROCEDURE`)

The owner runs `catalogue.md` in the emulator after the PR merges.

## 1. Check the standalone build first

- [x] 1.1 Before any code changes, ask the owner to `T`-build today's catalogue (as `catalogue.md`'s "Standalone version" describes) and, in the standalone program, save 2 albums with `W` to a new file, quit, reload the standalone program, and load them with `R`. Then load a host-built tape (`CAT002`) with `R`. Record the outcome in `pascal/CLAUDE.md`'s memory map, under "Standalone". Verify: the entry says *Confirmed* with the date, or, if a step failed, stop and take the result back to the owner before task 2.1, because design decision 10 depends on it.

## 2. The list screen

- [ ] 2.1 In `catalogue.pas`, add:
  - `(*$C-*)` as line 2
  - the screen `CONST`s: the control codes 17, 18, 19, 21 and 22, and the layout constants (design decision 2)
  - `MOVETO`
  - the bars, the counter, the row writer, the full redraw and the move within a page (decisions 1, 2 and 5)

  Remove `WRITELN` from `LISTLINE` (decision 3).

  Verify: the host-side checks pass, and a throwaway Python model of the row writer gives `>  1 1969 ABBEY ROAD       THE BEATLES` for the spec's example.
- [ ] 2.2 Replace the main program's prompt loop with `LISTSCREEN` (decision 4).
  - Cursor up and down move the selection, with page changes (decision 5).
  - Each key is followed by a wait for its release (decision 6).
  - `Q` sets `QUITTING`. Other keys are ignored.
  - The main program clears the screen before `GOODBYE`.
  - Remove `LISTALBUMS`, `LISTCOMMAND`, the `UNKNOWN COMMAND` branch and the start-up title.

  Verify: the host-side checks pass, and no identifier that was removed is still referenced (`grep`).
- [ ] 2.3 In `catalogue.md`, rewrite the intro's command table and the manual test's start-up section for the list screen. Add one step for each scenario of Album list screen and Moving the selection. Next page and Previous page use `M`'s generator to get past 23 albums. Verify: there's one step per scenario, and each names its scenario.

## 3. Line-mode commands and selection

- [ ] 3.1 Add the line-mode wrapper (decision 7), which waits for the command key's release before clearing the screen, and route `A`, `S`, `M`, `W`, `R` and `H` through it. Make `SHOWALBUM` take the album number as a parameter, and drop its prompt and `NO SUCH ALBUM`. With no albums, `S` does nothing. Verify: the host-side checks pass, and the strings `ALBUM NUMBER?` and `NO SUCH ALBUM` are gone from the source.
- [ ] 3.2 Add the selection rule after each command (decision 8), and rewrite `SHOWHELP` to the eight lines the Help scenario gives. Verify: the host-side checks pass, and every help line is 39 characters or fewer.
- [ ] 3.3 In `catalogue.md`, update the steps for every MODIFIED scenario. That means `PRESS A KEY` instead of `> `, `S` on the selected album, and the list instead of `L`. Add steps for Line-mode commands and Selection after a command. Remove the steps for the REMOVED requirements and the "Typing ahead" section. Warn that the cursor keys mustn't be used at a line-mode prompt. Verify: there's one step per scenario in the delta spec, and no step still types `L` or answers `ALBUM NUMBER?`.

## 4. The two builds

- [ ] 4.1 In `catalogue.md`:
  - **"Getting it into 4T":** add the development build: after `G`, replace line 7 with `7   POOLSIZE=10000;` and check it with `L7,7`. If the run stops with `Out of RAM`, lower it by 1000 and try again. Record the value used.
  - **Bold warning:** never load a tape from one build into the other. Development tapes are saved as `DEVCAT`.
  - **"Standalone version":** make it the release build.
  - **Release section of the manual test,** run on the standalone build:
    - start-up
    - a 2-album `W`/`R` round trip
    - loading `CAT002` (from `albums2mzf`)
    - the Full catalogue round trip
    - Memory summary's Summary and index step, whose `14452 free` holds only for `POOLSIZE=14500` (in the development build, M shows `POOLSIZE` minus 48 free)
    - `Q`, which resets to the monitor

  Verify: the line number of `POOLSIZE` in the committed source is 7 after the change (line 2 is `(*$C-*)`), and the Full catalogue round trip and Load from tape steps say which build they need.

## 5. Record the results

- [ ] 5.1 After the owner's run, record in `pascal/CLAUDE.md`:
  - the End Address, the symbol table size needed, and the development `POOLSIZE` that worked, with its lowest global and headroom
  - whether tapes still worked in the standalone build with the list screen
  - how long a page change takes, as the owner saw it

  Update `catalogue.md`'s development `POOLSIZE` to the value that worked. Verify: every figure names its commit.

## Workflow follow-up

- Groups 2–4 are one PR, since none of them can be run alone. Group 1's result goes in first, in its own docs PR. Group 5 is a docs PR after the owner's run.
- After task 5.1, sync the delta into the main spec and archive the change.
