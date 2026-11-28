# Hisoft Pascal 4T

Reference: `docs/Hisoft_Pascal_4T_Manual_(English).pdf`. Write to 4T's dialect as that manual describes it, not standard Pascal. Check the manual before using any feature you're not sure of.

## Workflow

4T is a native compiler that runs on the MZ-700 itself. There is no host-side compile.

1. The user loads the 4T `.mzf` (kept outside the repo) in mz800emu.
2. The user pastes the program source into 4T's editor with the emulator's paste tool.
3. Compile and run inside 4T.

Give the user the exact 4T commands for each step.

## Layout

- Programs are single files, flat in this directory: `<name>.pas`.
- Each has a sibling `<name>.md` with its description and manual test steps.
- Keep source comments minimal. Pasted comments use up the machine's limited memory, so explanation belongs in `<name>.md`.

## Testing

Standing TDD waiver (see root `CLAUDE.md`). The manual test script in `<name>.md` must pass, confirmed by the user's eyes in the emulator, before committing.
