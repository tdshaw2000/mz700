# MZ-700 programs

Programs in various languages for a **stock Sharp MZ-700**, run in the **mz800emu** emulator (MZ-700 mode).

## Target machine

- Stock MZ-700: Z80, 64K RAM, 40×25 text display, no extras (no QD, no plotter-printer).
- Uses the Sharp character set, not ASCII. Lowercase and some symbols differ from what the host shows.

## Repo layout

One subdirectory per language. Each has its own `CLAUDE.md` with language-specific rules.

| Dir       | Language           | Status  |
|-----------|--------------------|---------|
| `pascal/` | Hisoft Pascal 4T   | active  |
| `basic/`  | BASIC              | planned |
| `asm/`    | Z80 assembly       | planned |

Within a language dir:

- `docs/` holds reference material (manuals etc.). **Committed.**
- `build/` holds generated output such as `.mzf` images. **Gitignored, never committed.**
- Programs: single-file programs sit flat in the language dir. Multi-file programs get their own subdir. The language's `CLAUDE.md` says which applies.
- Each program has a sibling `<name>.md` with its description and manual test steps.

Third-party binaries (e.g. the Hisoft Pascal 4T `.mzf`) are kept outside the repo.

## Host-side tools (`tools/`)

- Python 3, standard library only. Run as modules from the repo root, e.g. `python3 -m tools.pas2mzf`.
- Tests use `unittest`. Run all of them with `python3 -m unittest discover -s tools/tests -t .`
- `tools/tests/fixtures/` holds **unmodified** emulator saves used as byte-exact references. Never edit them. If a new reference is needed, add another save.
- `--copy-to` options exist because many Windows programs' file dialogs can't browse the WSL filesystem.

## Getting programs into the emulator

- Where possible, build a `.mzf` on the host and load it.
- Otherwise the user pastes source in with mz800emu's paste tool.
- **The user drives the emulator.** Never launch it. Hand over exact load/compile/run steps and wait for the user to report results.

## Testing

Global TDD rules apply, with these agreed adjustments:

- **Host-side tooling** (converters, build scripts) is under full TDD.
- **Z80 assembly** is unit tested on the host against a Z80 core. The harness will be chosen when `asm/` starts.
- **Native-only languages** (Pascal 4T, BASIC) have a **standing TDD waiver**. In its place, each program's `<name>.md` contains a manual test script ("load X, type Y, expect Z on screen"). The user runs it in the emulator and confirms by eye before the program is committed.

## Unverified behaviour

Legacy behaviour is established empirically, not from secondhand docs. Mark anything not yet confirmed in the emulator as **unverified** until it has been checked. One example is how the paste tool maps lowercase and symbols to the Sharp character set.
