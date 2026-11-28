# Proposal

## Why

When the user types `Q`, the catalogue ends without printing anything. On the MZ-700, 4T then shows one empty line and its editor `>`, with no `Run?`. That looks almost exactly like the catalogue's own `> ` prompt, so the owner found it easy to think the program was still running. The spec's "Quit returns to 4T" scenario also says 4T shows `Run?`, which the emulator contradicts.

## What Changes

- `Q` prints `GOODBYE` (the owner's choice) before the program ends.
- The Quit requirement's scenario expects `GOODBYE`, and no longer depends on whether 4T shows `Run?` afterwards. Why 4T sometimes skips `Run?` is unknown (`hello` shows it), so it stays out of the spec.
- `catalogue.md` step 28 expects `GOODBYE` and drops its known-deviation note.
- Two labelling fixes carried over from #16's review, in `pascal/CLAUDE.md`'s memory map.

**Out of scope:** a confirmation prompt on `Q` (the owner chose none), saving albums before quitting, and investigating why `Run?` is skipped.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`: the Quit requirement now prints `GOODBYE`, and its scenario no longer expects `Run?`.

## Impact

- `pascal/catalogue/catalogue.pas`: one `WRITELN` and a constant for the message.
- `pascal/catalogue/catalogue.md`: step 28.
- `pascal/CLAUDE.md`: two labels in the memory map.
