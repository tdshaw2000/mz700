# hello

Classic hello world. Prints `HELLO, WORLD!` once.

Everything is uppercase so the first test doesn't depend on how the paste tool maps lowercase to the Sharp character set.

## Manual test

1. In mz800emu (MZ-700 mode), load the Hisoft Pascal 4T `.mzf` and get to the editor's `>` prompt.
2. `D1,32767` clears any existing text. `L` should then list nothing.
3. `I10,10` + ENTER, paste `hello.pas`, then PC SHIFT+ESC to return to `>`.
4. `L`.
   - **Expect:** 4 lines, numbered 10, 20, 30, 40.
5. `C` + ENTER to compile.
   - **Expect:** a 4-line compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
6. Press `Y`.
   - **Expect:** `HELLO, WORLD!` on its own line, then `Run?` again.
7. Press any key other than `Y`.
   - **Expect:** back at the editor `>` prompt.
