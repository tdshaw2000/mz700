# hello

Classic hello world. Prints `HELLO, WORLD!` once.

Everything is uppercase: 4T only tokenises uppercase reserved words.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode) and get to the editor's `>` prompt. Then use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/hello.pas --copy-to <emulator folder>
   ```
   This writes `pascal/build/HELLO.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `HELLO.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,HELLO`.
4. `L`.
   - **Expect:** 4 lines, numbered 1, 2, 3, 4.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L` should then list nothing.
2. `I10,10` + ENTER, paste `hello.pas`, then PC SHIFT+ESC to return to `>`.
3. `L`.
   - **Expect:** 4 lines, numbered 10, 20, 30, 40.

## Manual test

1. `C` + ENTER to compile.
   - **Expect:** a 4-line compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
2. Press `Y`.
   - **Expect:** `HELLO, WORLD!` on its own line, then `Run?` again.
3. Press any key other than `Y`.
   - **Expect:** back at the editor `>` prompt.
