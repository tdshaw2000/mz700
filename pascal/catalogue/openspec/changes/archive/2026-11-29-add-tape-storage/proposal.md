# Proposal

## Why

Every album is lost when the program ends, so a catalogue has to be typed in again each session. The tape probe (#33, #36, #37) showed that 4T's `TOUT` and `TIN` can save and reload the catalogue's whole data block intact, including the part in the `D000`–`FFFF` bank. So saving to tape can now be built on confirmed behaviour.

## What Changes

- **`W` (save to tape):**
  - asks `FILE NAME (MUSICCAT)?`
  - saves the catalogue under that name with one `TOUT`, then shows `SAVED n ALBUMS`
  - ENTER on its own uses `MUSICCAT` (owner's choice)
  - a name longer than 8 characters is cut to 8, because 4T's tape names are 8 characters on this build
  - only the part of the pool in use is saved, so a small catalogue makes a short tape
- **`R` (load from tape):** asks for the name in the same way, loads that file with `TIN`, then shows `LOADED n ALBUMS`. It replaces whatever is in memory without asking (owner's choice).
- **Loaded data is checked.** After a load, the album count, the pool's used count and the album start positions SHALL be in range and in order. If they aren't, for example because the file isn't a catalogue, the catalogue is emptied, with `BAD TAPE - CATALOGUE EMPTIED`.
- **Help** gains `W  SAVE TO TAPE` and `R  LOAD FROM TAPE`. The `Q` line becomes `QUIT (UNSAVED ALBUMS ARE LOST)`.
- The data stays in the existing variables (owner's choice). Their declaration order already makes them one contiguous block, from `ALBUMCOUNT` up to the end of the used pool. `catalogue.md` explains the layout, because the save depends on it.

**Out of scope:**
- **A host-side tool that generates catalogue tapes.** That comes later, with a reference save as its fixture.
- **Tapes with more data than the block can hold.** `TIN` takes the size from the tape and doesn't check it, so a big enough file of another kind could load past `FFFF`. The check above runs after the load and can't prevent that. Nor does the check reliably catch a foreign file shorter than 804 bytes: it overwrites only part of the index, so the mix of tape and memory can pass.
- What happens when `TIN` can't find the name, or the user aborts with SHIFT+BREAK. Both are **unverified**, and the manual test records them instead.
- **Tape names containing a space.** 4T's header routine turns spaces into `0D`, so a space probably ends the name. That's **unverified**, and the manual test doesn't use such names.
- **Tapes saved by a build with different limits.** A `POOLSIZE` change alone keeps the layout from `ALBUMCOUNT` up, so an old tape that still fits loads correctly, and one that doesn't overruns as above. A `MAXALBUMS` change is usually rejected by the check, but not always (see design.md).
- Saving the random generator's state: a load leaves it where it was.
- Moving the catalogue's other messages into constants (a separate refactor in the backlog).
- The standalone (`T`) build.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`:
  - **Modified:** Command prompt, Help, Quit.
  - **Added:** Tape file name, Save to tape, Load from tape, Loaded data check.

## Impact

- `pascal/catalogue/catalogue.pas`: two new commands, a name prompt, the check after a load and the help text. The code grows by an amount to be measured. The data layout doesn't change, so the globals stay where they are.
- `pascal/catalogue/catalogue.md`: the manual test steps for saving and loading, and the data layout the save relies on.
- `pascal/CLAUDE.md`: the new End Address and the stack headroom that's left. The headroom is about 1406 bytes today. If the larger code causes `Out of RAM`, `POOLSIZE` is lowered, and `memprobe.pas` and `tapeprobe.pas` must then be updated to match.
