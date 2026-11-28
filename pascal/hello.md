# hello

Classic hello world. Prints `HELLO, WORLD!` once.

Everything is uppercase so the first test doesn't depend on how the paste tool maps lowercase to the Sharp character set.

## Manual test

1. In mz800emu (MZ-700 mode), load the Hisoft Pascal 4T `.mzf` and get to the editor's `>` prompt.
2. Paste `hello.pas` (it includes line numbers) at the `>` prompt. Don't use `I` mode first.
3. Type `C` then ENTER to compile.
   - **Expect:** a compile listing of 4 lines, no `*ERROR*`, then `Run?`
4. Press `Y`.
   - **Expect:** `HELLO, WORLD!` on its own line, then `Run?` again.
5. Press any key other than `Y`.
   - **Expect:** back at the editor `>` prompt.
