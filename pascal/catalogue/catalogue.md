# catalogue

A small music catalogue held in memory. Each album has a name, an artist, a year and up to 12 tracks, and the catalogue holds up to 10 albums. You drive it with single-letter commands at a `>` prompt:

| Cmd | Does |
|---|---|
| `A` | Add an album: asks `NAME?`, `ARTIST?`, `YEAR?`, then `TRACK 1?`, `TRACK 2?` … until an empty line |
| `L` | List albums: number, year, name and artist, one line each |
| `S` | Show one album: asks `ALBUM NUMBER?`, then shows its name, year, artist and tracks |
| `H` | Help |
| `Q` | Quit. The albums are lost. |

Type commands and text in **uppercase**. Names, artists and track titles hold up to 20 characters, and longer text is cut. An empty line at `NAME?`, `ARTIST?` or `YEAR?` cancels the add.

The behaviour is specified in `openspec/changes/add-music-catalogue/specs/catalogue/spec.md`. Each step in the manual test below checks one of its scenarios.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode) and get to the editor's `>` prompt. Then use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas --copy-to <emulator folder>
   ```
   This writes `pascal/catalogue/build/CATALOGUE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `CATALOGUE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,CATALOGUE`.
4. `L1,32767`.
   - **Expect:** 70 lines, numbered 1 to 70. The listing pauses every 24 lines; press a key to continue.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `catalogue.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 70 lines, numbered 10 to 700.

## Manual test

Each step names the spec scenario it checks. After `Run?`, the program's own prompt is `> ` (with a space), unlike the editor's `>`.

### Compile and start

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
2. Press `Y`. *(Start-up)*
   - **Expect:** `MUSIC CATALOGUE`, then `H FOR HELP`, then `> `.

### Command prompt

3. Type `X` + ENTER. *(Unknown command)*
   - **Expect:** `UNKNOWN COMMAND - H FOR HELP`, then `> `.
4. Press ENTER alone. *(Empty line)*
   - **Expect:** `> ` again, with no message.
5. Type `H` + ENTER. *(Help lists the commands)*
   - **Expect:** five lines, `A  ADD AN ALBUM`, `L  LIST ALBUMS`, `S  SHOW ONE ALBUM`, `H  HELP`, `Q  QUIT (ALBUMS ARE LOST)`, then `> `.

### Adding albums

6. Type `A` + ENTER, then answer each prompt and press ENTER: `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then ENTER alone at `TRACK 3?`. *(Add an album with tracks)*
   - **Expect:** `ADDED ALBUM 1`, then `> `.
7. Type `A` + ENTER, then ENTER alone at `NAME?`. *(Empty name cancels)*
   - **Expect:** `CANCELLED`, then `> `.
8. Type `A` + ENTER, `LET IT BE` at `NAME?`, then ENTER alone at `ARTIST?`. *(Empty artist cancels)*
   - **Expect:** `CANCELLED`, then `> `.
9. Type `A` + ENTER, `TEST` at `NAME?`, `TEST` at `ARTIST?`, then at each `YEAR?`:
   1. `19X9` *(Letters in the year)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
   2. `69` *(Too few digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
   3. `99999` *(Too many digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again. The program keeps running, with no `Overflow` error.
   4. ENTER alone *(Empty year cancels)*. **Expect:** `CANCELLED`, then `> `.
10. Type `A` + ENTER, `THE DARK SIDE OF THE MOON` at `NAME?`, `PINK FLOYD` at `ARTIST?`, `1973` at `YEAR?`, then ENTER alone at `TRACK 1?`. *(Add an album with no tracks)*
    - **Expect:** `ADDED ALBUM 2`, then `> `.
11. Type `A` + ENTER, `TWELVE` at `NAME?`, `TEST` at `ARTIST?`, `2000` at `YEAR?`, then `T1`, `T2` … `T12` at `TRACK 1?` to `TRACK 12?`. *(Twelfth track ends entry)*
    - **Expect:** after `T12`, `ALBUM FULL`, then `ADDED ALBUM 3`, then `> `, with no `TRACK 13?`.

### Catalogue limit

12. Add albums until the catalogue is full. Each time, type `A` + ENTER, any name, any artist, `2000` at `YEAR?`, and ENTER alone at `TRACK 1?`. Stop when you see `ADDED ALBUM 10`.
13. Type `A` + ENTER. *(Adding to a full catalogue)*
    - **Expect:** `CATALOGUE FULL`, then `> `, with no `NAME?` prompt.

### Quit

14. Type `Q` + ENTER. *(Quit returns to 4T)*
   - **Expect:** the program ends and 4T shows `Run?`. Press any key other than `Y` to return to the editor.
