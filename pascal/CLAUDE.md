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
- **Single-key input with `INCH` works,** from `keyprobe.pas`: it returns each key's code as soon as the key is pressed, without waiting for ENTER. *Confirmed* That it returns `CHR(0)` when no key is down comes from the manual (2.3.2.2); the probe prints nothing for `CHR(0)`, so it can't show it.
  - **The codes:** SPACE 32, `A` 65, `1` 49, `Q` 81, which is standard ASCII. **ENTER gives 102**, not 13 (why isn't known). Through `READLN`/`READ`, ENTER still ends the line and sets `EOLN`.
  - **A held key repeats:** holding a key gives repeated codes. Code that waits for one key should then wait for `CHR(0)` (key released) before going on. Whether `INCH` returns the key continuously while it's held, or repeats with `CHR(0)` gaps like typing auto-repeat, is **unverified**. With gaps, waiting for `CHR(0)` wouldn't reliably detect the release. The catalogue's paging will test it.
  - **`C-` isn't needed:** the probe behaved the same with and without `(*$C-*)`. The manual pairs `INCH` with `C-` (3.2), but on the MZ-700 the default `C+` doesn't take keypresses away from it.
- **After a run ends, 4T sometimes skips `Run?`.** The catalogue (ending at `Q`) and `memprobe` both return straight to the editor's `>` with no `Run?` on screen. In both, the program's last output is followed by one empty line, then `>`. The owner's screenshots show it for both programs, and again for the catalogue after it gained its `GOODBYE` exit message. `hello` does show `Run?` again, as the CPC manual says (0.0.2). *Confirmed* when `hello.md`'s manual test was run, before the catalogue. The cause is **unknown**. Until it's understood, write manual tests to accept a bare `>` after a program ends.
- **Memory:** see the memory map below.

### Memory map

Measured with the loader defaults. Each entry gives its source:
- **documented** (the Sharp owner's manual in `docs/`, or the Hisoft manual)
- *Confirmed* (our emulator runs)
- **unverified**

| Range | What | Source |
|---|---|---|
| below `62B0` | the monitor work area and 4T itself (editor, compiler, runtimes). The monitor ROM is at `0000`–`0FFF` and its work area at `1000`–`11FF` (owner's manual 4.2.1). | documented; 4T's own layout **unverified** |
| `62B0` up to the End Address | the program's source text, then its compiled code | *Confirmed* (`62B0` from tape saves and `X`) |
| End Address up to the stack | free | see below |
| stack | a local in a procedure called from the main program sits 8 bytes below the lowest global, in all three probe runs (`F4C8`, `9816`, `CBF6`). That it grows down from there is inferred. | *Confirmed* position; growth inferred |
| globals up to `FFFF` | allocated from `FFFF` downwards in declaration order, with no gaps (Hisoft manual A3.2) | *Confirmed* in three probe runs |

**Probe runs.** Every run's addresses matched the prediction. The later two also passed both RAM-check passes.

| At | Limits (text/tracks/albums) | `COLLECTION` | RAM check |
|---|---|---|---|
| `2111243` | 20/12/10 | `F4E6`, 2842 bytes | (none yet) |
| `8c231d1` | 30/20/40 | `983E`, 26562 bytes | both passes `RAM OK` over `983E`–`FFFF` |
| `3265686` | 30/20/20, the catalogue's | `CC1E`, 13282 bytes | both passes `RAM OK` over `CC1E`–`FFFF` |

- **`D000`–`FFFF` is ordinary RAM while a 4T program runs.** *Confirmed* (the effect), with the hardware mechanism *documented*.
  - **The mechanism, documented:** that range holds either video RAM (`D000`–`DFFF`) plus the keyboard and timer ports (`E000`–`E008`), or 12 KB of plain D-RAM underneath. `OUT ($E1)` selects the RAM and `OUT ($E3)` selects video RAM and I/O (owner's manual 4.2.1, 4.2.5). Sharp's BASIC runs with the RAM selected and switches to video RAM only to display (4.2.3).
  - **The effect, confirmed:** data written at `983E`–`FFFF` survives a full screen of scrolling and reads back intact, and the screen stays clean.
  - **Inferred, not seen:** that 4T works the way BASIC does and issues the `OUT` instructions itself.
  - So writing data at `D000`+ does *not* overwrite the screen.
  - **The owner's manual's `FF00`–`FFFF` warning:** it says that range is the monitor's work area and can't be user area. That note is about BASIC's `LIMIT` (2.8.1). Under 4T, `COLLECTION` reaches `FFFF` and both RAM-check passes found no clash. It may matter later if a program calls monitor routines with that RAM selected, for example for tape. **Unverified**
- **RAM top doesn't need lowering** for the catalogue, or for anything up to the 40-album layout: both RAM checks passed with the default answers. Answering `CFFF` at the loader would only be needed if a future layout failed the RAM check, and what that answer does on the MZ-700 is still **unverified**.
- **The default RAM top is `FFFF`.** The globals end exactly there. *Confirmed*
- **The End Address is read as the first free byte,** so source text plus code take End Address − `62B0` bytes. If it's actually the last used byte, every figure here is one byte off. **Unverified**
- **Catalogue `End Address`:** *Confirmed*
  - `8661` at `6700b1f`: 226 lines, after the `GOODBYE` exit message. That's 78 bytes more than `8613`, for two source lines, the string and a `WRITELN`.
  - `8613` at `3265686`, after the limits rose to 30/20/20. Unchanged, because only constants changed and the data lives with the globals, not the code.
  - `8613` at `be60833`: 224 lines, 9059 bytes of source text plus code.
  - `8591` at `6e67dce`, before the tidy-up. The help text built from the command constants and the `ALBUMNUMBERDIGITS` rename together added 130 bytes, of source text and code combined.
- **The catalogue's globals are assumed to sit where the probe's do,** since the two share their limit `CONST`s, `TYPE` and `VAR` blocks. Not measured directly, so **unverified**. The catalogue's full 20-album manual test, which reads every album back correctly, is consistent with it.
- **Free space inside 4T,** between the catalogue's End Address `8661` and RAM top `FFFF`, is 31135 bytes, for globals plus stack.
  - The catalogue's 13282 bytes of data leave 17813 bytes, from `8661` up to its stack at `CBF6`.
  - The 40-album layout would leave about 4.4 KB. That memory was RAM-checked. More than about 23 albums would need a paged `L`. That limit is inferred from the 25-row screen, not seen.
  - How much stack the catalogue needs hasn't been measured. **Unverified**
- **Standalone (compiled with `T`):** the catalogue at `6700b1f` translates to a tape file of 9029 bytes, runtimes plus code, loading and executing at `1200`. It ends at `3545`. *Confirmed* from the file's header. 4T and the source text are gone. Assuming the globals still start at `FFFF` (see below), that leaves 51899 bytes up to `FFFF` for globals plus stack, 20764 more than inside 4T. With the catalogue's 13282 bytes of data in place, 38577 bytes are left, from `3545` up to its stack at `CBF6`.
  - The globals are assumed to start at `FFFF` as inside 4T: the manual (4.2.5) says the Translate stack defaults to the RAM top answered at load, which on this build is probably the loader's separate "RAM top for `T`" question. Its default value is **unverified**, though the standalone catalogue added, listed and showed albums correctly. A translated `memprobe` would settle it.
  - When the standalone catalogue ends (the only translated program tried so far), the machine resets to the monitor's `*` prompt by itself. The program's final output (the catalogue's `GOODBYE`) is readable before the reset. *Confirmed*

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
