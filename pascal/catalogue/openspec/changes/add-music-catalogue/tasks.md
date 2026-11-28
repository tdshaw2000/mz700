# Tasks

4T has a standing TDD waiver. Each group's verification is that `pas2mzf` accepts the source, plus the matching steps in `catalogue.md` that the owner runs in the emulator after merge.

## 1. Program skeleton

- [x] 1.1 Write `catalogue.pas` with the constants, the `TITLE`/`ALBUM`/`CATALOGUE` types, the global catalogue, the title procedure, and a `>` prompt loop with `H`, `Q`, unknown-command and empty-line handling. Verify: `python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas` succeeds.
- [x] 1.2 Write `catalogue.md` from the `hello.md` template: description, both loading routes, and manual test steps for start-up, help, unknown command, empty line and quit. Verify: there is one step per scenario in the Command prompt, Help and Quit requirements.

## 2. Adding albums

- [ ] 2.1 Add the line reader (`READLN`, check `EOLN`, `READ` into a `TITLE`) and the four-digit year parser, then the `A` command (`NAME?`, `ARTIST?`, `YEAR?`, `TRACK n?`) with the catalogue-full, cancel (empty name, artist or year) and album-full paths. Verify: `pas2mzf` succeeds.
- [ ] 2.2 Add manual test steps for the Add an album, Year validation, Catalogue limit and Track limit scenarios to `catalogue.md`, including the empty-artist cancel. Verify: one step per scenario.

## 3. Listing and showing

- [ ] 3.1 Add the `TITLE` writer that stops at `CHR(0)` and can cut and pad to a width, then the `L` and `S` commands with the album-number parser. Verify: `pas2mzf` succeeds, the `L` line is at most 39 columns, and the `S` header and artist lines match design.md.
- [ ] 3.2 Add manual test steps for the List albums, Show an album, Album number validation and Text length limit scenarios to `catalogue.md` (the text length checks use `S`), including a step that records the compile's `End Address`. Verify: one step per scenario.

## Workflow follow-up

- Open the implementation PR and run the review loop (root `CLAUDE.md`).
- After merge, the owner runs `catalogue.md`'s manual test in the emulator. Record any MZ-700 findings in `pascal/CLAUDE.md`.
- Archive the change once the manual test has passed.
