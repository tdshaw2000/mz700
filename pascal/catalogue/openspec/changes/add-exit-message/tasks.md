# Tasks

4T has a standing TDD waiver. Host-side verification is `pas2mzf` accepting the source. The owner runs the manual test in the emulator after merge.

## 1. Print GOODBYE on quit

- [x] 1.1 In `pascal/catalogue/catalogue.pas`, add a constant `GOODBYEMESSAGE='GOODBYE'` and print it with `WRITELN` straight after the main `REPEAT … UNTIL QUITTING` loop, so the program has a single exit point. Verify:
  - `pas2mzf` succeeds.
  - No identifiers clash in their first 10 characters.
  - The source is still free of blank lines.
- [ ] 1.2 In `pascal/catalogue/catalogue.md`, update step 28 (*Quit returns to 4T*) to expect `GOODBYE`, then the program ending. Remove the known-deviation note, and say that 4T then shows its editor `>`, possibly after an empty line, with or without `Run?`. Tell the tester that `GOODBYE` shows the program has ended: the editor's `>` and the catalogue's `> ` differ only by a trailing space. Update the load steps' line count if it changes. Verify: the step matches the modified scenario.

## 2. Carried-over labelling fixes

- [ ] 2.1 In `pascal/CLAUDE.md`'s memory map, label "more than about 23 albums would need a paged `L`" as inferred from the 25-row screen, and reword the probe-runs caption: every run's addresses matched, and the later two also passed both RAM checks. These are #16 review suggestions. Verify: no unlabelled inference remains in the memory map.

## Workflow follow-up

- Open the PR and run the review loop. After merge, the owner runs step 28 (and steps 2–5 as a regression check). Then archive.
