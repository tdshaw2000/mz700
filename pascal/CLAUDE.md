# Hisoft Pascal 4T

## Reference manual

`docs/Hisoft_Pascal_4T_Manual_(English).pdf` is the **Amstrad CPC464 edition**. No MZ-700 edition is available, so we work from this one. It is a scanned PDF with no text layer, so read it as page images.

- **Applies as written:** language syntax and semantics, predefined identifiers, compiler options, and error codes (Sections 1–3, Appendices 1–3). Write to 4T's dialect as described there, not standard Pascal.
- **Unverified on the MZ-700:** anything machine-specific. That covers key names (e.g. [ESC]), the loader and `RAM top` prompt, memory addresses, CPC firmware routines (Appendix 6), turtle graphics (Appendix 5), and event handling (`AFTER`, `EVERY`). Don't rely on these until they've been confirmed in the emulator, and record each finding here.

## Workflow

4T is a native compiler that runs on the MZ-700 itself. There is no host-side compile.

1. The user loads the 4T `.mzf` (kept outside the repo) in mz800emu.
2. The user pastes the `.pas` file at the editor's `>` prompt. **Don't use `I` (insert) mode.** Each line is entered as `<line number> <text>`, so the paste is self-contained and re-pasting overwrites lines cleanly. *(Confirmed.)*
3. `C` + ENTER compiles. At `Run?`, `Y` runs; any other key returns to the editor. *(Confirmed.)*

## Confirmed MZ-700 behaviour

Version: **Hisoft Pascal 4T 1.5, MZ-700 build** (from the compile banner).

- **PC SHIFT+ESC** in mz800emu leaves `I` mode and returns to `>`. Its other ESC uses (aborting an `L` listing or a run) are **unverified**, as is which MZ-700 key it maps to.
- `D1,32767` deletes every line, giving an empty buffer (`L` then lists nothing).
- `I n,m` auto-numbers from `n` in steps of `m`, as the manual describes.
- The compile listing matches the manual's format, `addr line text`, and ends with `End Address: xxxx`.

## Layout

- Programs are single files, flat in this directory: `<name>.pas`.
- **`.pas` files include 4T line numbers** (`10`, `20`, …), because they're pasted straight into the editor.
- Each has a sibling `<name>.md` with its description and manual test steps.
- Keep source comments minimal. Pasted comments use up the machine's limited memory, so explanation belongs in `<name>.md`.
- Keep source uppercase until the paste tool's lowercase mapping is verified.

## Testing

Standing TDD waiver (see root `CLAUDE.md`). The manual test script in `<name>.md` must pass, confirmed by the user's eyes in the emulator, before committing.
