# Hisoft Pascal 4T

## Reference manual

`docs/Hisoft_Pascal_4T_Manual_(English).pdf` is the **Amstrad CPC464 edition**. No MZ-700 edition is available, so we work from this one. It is a scanned PDF with no text layer, so read it as page images.

- **Applies as written:** language syntax and semantics, predefined identifiers, compiler options, and error codes (Sections 1–3, Appendices 1–3). Write to 4T's dialect as described there, not standard Pascal.
- **Unverified on the MZ-700:** anything machine-specific. That covers key names (e.g. [ESC]), what the loader's defaults actually are, memory addresses, CPC firmware routines (Appendix 6), turtle graphics (Appendix 5), and event handling (`AFTER`, `EVERY`). Don't rely on these until they've been confirmed in the emulator, and record each finding here.

Editor command reference: `docs/editor-commands.md`. Mark each command *Confirmed* there once it has been seen working on the MZ-700.

## Workflow

4T is a native compiler that runs on the MZ-700 itself. There is no host-side compile.

The user loads the 4T `.mzf` (kept outside the repo) in mz800emu, then gets the program in by one of these routes.

### Primary: load from a tape file *(Confirmed)*

1. `python3 -m tools.pas2mzf pascal/<name>.pas --copy-to <emulator folder>` writes `pascal/build/<NAME>.mzf` and copies it across.
2. In 4T: `D1,32767`, then `G,,<NAME>` with the `.mzf` mounted as the tape. `G` appends to existing text, so clear first. It renumbers from 1 in steps of 1.
3. `L` to check, then `C` + ENTER to compile. At `Run?`, `Y` runs; any other key returns to the editor.

The converter rejects tabs, `{ }`, non-ASCII characters and lines over 80 characters, giving the file and line for each. Its token table and record layout are tested byte for byte against reference saves in `tools/tests/fixtures/`.

### Fallback: paste *(Confirmed)*

1. `D1,32767` clears any existing text. Pasting into a non-empty buffer in `I` mode bumps clashing lines instead of replacing them.
2. `I10,10` + ENTER, paste the unnumbered `.pas` file, then PC SHIFT+ESC to return to `>`. The editor numbers lines 10, 20, …
3. `C` + ENTER compiles, as above.

## Confirmed MZ-700 behaviour

Version: **Hisoft Pascal 4T 1.5, MZ-700 build** (from the compile banner).

- **The loader asks three questions:** RAM top, RAM top for `T`, and the symbol table size. We press ENTER at all three to accept the defaults, and every measurement here assumes that. The default values themselves are **unverified**.
- **PC SHIFT+ESC** in mz800emu leaves `I` mode and returns to `>`. Its other ESC uses (aborting an `L` listing or a run) are **unverified**, as is which MZ-700 key it maps to.
- `D1,32767` deletes every line, giving an empty buffer (`L` then lists nothing).
- `I n,m` auto-numbers from `n` in steps of `m`, as the manual describes.
- **Commands reuse the last arguments given to any command** (manual section 4.1). Always write arguments out in full. For example, bare `I` after `D1,32767` starts at line 1 with step 32767, then leaves insert mode after one line. Bare `P` silently does nothing. *(Confirmed.)*
- `P1,32767,NAME` saves the whole text to tape as an MZF record. The type byte is `B0` and the load address is the text-buffer start (`62B0` here). The body is one record per line: line number (2 bytes, little-endian), leading-space count, text with reserved words as single-byte tokens, `0D`. The text ends with `00 00`. *(Confirmed from three reference saves. All 35 reserved-word tokens are known; see `tools/hisoft_text.py`.)*
- The compile listing matches the manual's format, `addr line text`, and ends with `End Address: xxxx`.

### From the catalogue program (`catalogue/`)

*Confirmed* unless marked otherwise.

- **Input:** `READLN` then `READ` into an `ARRAY OF CHAR` reads one line, cut at the array's length and padded with `CHR(0)` (manual 2.3.1.4). Checking `EOLN` straight after `READLN` detects an empty line.
- **Output:** `WRITE(I:n)` right-justifies an integer in `n` columns.
- **Reserved words inside string literals print exactly as written,** even though the editor stores them as tokens. This was confirmed with the catalogue strings `'H FOR HELP'` and `'UNKNOWN COMMAND - H FOR HELP'`, which contain `FOR`. The source now builds these as `HELPCOMMAND` followed by `' FOR HELP'`, and the `FOR` is still tokenised.
- **Integers:** hand-parsing digits with a length check keeps input such as `99999` from triggering 4T's overflow check.
- **Keys pressed while the program is printing are dropped.** They aren't shown, don't pause the run, and aren't kept for the next `READ`. Seen during a 4-line and then a 10-line `L` listing. This differs from the CPC manual, which says a key pauses the run (0.5), checked at the start of every loop, procedure and function under the default compiler option `C+` (3.2). So you can't type ahead: wait for the prompt before typing. Whether ESC can still abort a running program is **unverified**.
- **Memory:** see the memory map below.

### Memory map

Measured with the loader defaults, `memprobe.pas` (run at `2111243`) and the catalogue's compile `End Address`. *Confirmed* unless marked otherwise.

| Range | What |
|---|---|
| below `62B0` | 4T itself: editor, compiler and runtimes |
| `62B0` – End Address | the program's source text, then its compiled code |
| End Address – stack | free |
| stack | grows down from just below the globals. A local in a procedure called from the main program sat at `F4C8`. |
| globals – `FFFF` | global variables, allocated from `FFFF` downwards in the order they're declared, with no gaps (manual A3.2). The catalogue's `COLLECTION` (2842 bytes) is at `F4E6`–`FFFF`, then `ENTRY` at `F4D2`, `EMPTY` at `F4D1` and `QUITTING` at `F4D0`. |

- **The default RAM top is effectively `FFFF`.** The globals end exactly there.
- **Catalogue `End Address`:**
  - `8613` at `be60833`: 224 lines, 9059 bytes of source text plus code.
  - `8591` at `6e67dce`, before the tidy-up. The help text built from the command constants and the `ALBUMNUMBERDIGITS` rename together added 130 bytes. The span includes source text, so this isn't a measure of code alone.
- **Free space for the catalogue:** `8614`–`F4C7`, 28341 bytes, less whatever the stack needs (a few hundred bytes at most).
- **Unverified:** whether `D000`–`EFFF`, normally video RAM and I/O on a stock MZ-700, is usable RAM while a program runs. The catalogue reads and writes data up to `FFFF` correctly, so 4T switches at least `F000`–`FFFF` to RAM. If only the RAM below `D000` counts, the free space is `8614`–`CFFF`, 18925 bytes.
- **Unverified:** that data addresses don't depend on code size. The probe's code is much smaller than the catalogue's (`End Address` `67D7`), and the manual (A3.2) implies the globals land at the same addresses, but the catalogue's own addresses haven't been measured.

## Layout

- Simple programs are single files, flat in this directory: `<name>.pas`.
- **Spec-driven programs** get their own folder, `<name>/`, which holds `<name>.pas`, `<name>.md`, `openspec/` and the `.claude/` that `openspec init --tools claude` creates. Add a `.claude/settings.json` symlink to the root settings and list the folder in `LAUNCH_FOLDERS` (see "Launch folders" in the root `CLAUDE.md`). Run `/opsx:*` and the `openspec` CLI from that folder. `pas2mzf` writes the tape file to `<name>/build/`. `catalogue/` is the first.
- **`.pas` files are plain Pascal with no line numbers.** 4T's `I` mode adds them on paste. (Pasting `<line number> <text>` lines at `>` also works, but we don't use it.)
- Each has a sibling `<name>.md` with its description and manual test steps. **Use `hello.md` as the template**: both loading routes (`.mzf` recommended, with the `pas2mzf` command; paste as an alternative), then the compile/run test.
- Keep source comments minimal. Pasted comments use up the machine's limited memory, so explanation belongs in `<name>.md`.
- **Use `(* *)` comments, never `{ }`.** mz800emu's virtual-keyboard paster drops curly braces. *(Confirmed.)* Whether 4T accepts braces delivered another way is **unverified**.
- **Keep identifiers distinct within their first 10 characters.** Only those are significant (manual 1.1), so `ALBUMNUMBERDIGITS` and `ALBUMNUMBERWIDTH` would be the same name.
- **Keep reserved words uppercase.** The paster passes lowercase through, but the editor only tokenises uppercase reserved words. *(Confirmed.)* Whether the compiler accepts lowercase keywords is **unverified**.
- The editor tokenises reserved words as whole words only (`ENDX` and `TOP` are left alone), including inside strings and comments. *(Confirmed.)*

## Testing

Standing TDD waiver (see root `CLAUDE.md`). The user runs the manual test script in `<name>.md` in the emulator once the PR is merged (see "Branches, PRs and review" in the root `CLAUDE.md`). A failure is fixed in a new PR.
