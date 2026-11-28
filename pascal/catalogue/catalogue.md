# catalogue

A small music catalogue held in memory. Each album has a name, an artist, a year and up to 20 tracks, and the catalogue holds up to 20 albums. You drive it with single-letter commands at a `>` prompt:

| Cmd | Does |
|---|---|
| `A` | Add an album: asks `NAME?`, `ARTIST?`, `YEAR?`, then `TRACK 1?`, `TRACK 2?` … until an empty line |
| `L` | List albums: number, year, name and artist, one line each |
| `S` | Show one album: asks `ALBUM NUMBER?`, then shows its name, year, artist and tracks |
| `H` | Help |
| `Q` | Quit. The albums are lost. |

Type commands and text in **uppercase**. Names, artists and track titles hold up to 30 characters, and longer text is cut. `L` cuts them further to fit one line, a 16-character name and a 14-character artist; `S` shows all 30. An empty line at `NAME?`, `ARTIST?` or `YEAR?` cancels the add.

The behaviour is specified in `openspec/specs/catalogue/spec.md`. Each step in the manual test below checks one of its scenarios.

**If you change the limits, types or global variables,** copy the new limit `CONST`s (`MAXALBUMS`, `MAXTRACKS`, `TITLELENGTH`), `TYPE` block and `VAR` block into `../memprobe.pas` and re-run it (see `../memprobe.md`), so the memory figures stay current.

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
   - **Expect:** 226 lines, numbered 1 to 226, starting `PROGRAM MUSIC;` and ending `END.`. The listing pauses every 24 lines; press a key to continue.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `catalogue.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 226 lines, numbered 10 to 2260.

## Standalone version (optional)

4T's `T` command compiles the catalogue into a program that runs without 4T. That frees about 20 KB, because 4T and the source text are no longer in memory (see the memory map in `pascal/CLAUDE.md`). *Confirmed* on the MZ-700.

1. With the catalogue loaded into 4T by either route above, type `L1,1,CATSA`. That sets `CATSA` as the remembered find string, which `T` uses as the file name. Only `CATSA` has been tried. The MZF name field holds 16 characters, but what 4T does with longer names is **unverified**.
2. Get the emulator's tape ready to record, then type `T1` + ENTER.
   - **Expect:** the compile listing, then `Ok?`. Answer `Y`, and the program is saved to tape.
   - The compiler is destroyed, so reload 4T before editing again.
3. Reset the emulator to the monitor's `*` prompt, mount the saved tape, and type `L` + ENTER. The program loads and runs at `1200`.
   - **Expect:** it loads, then starts by itself: `MUSIC CATALOGUE`, `H FOR HELP`, then `> `.
4. Add an album with `A`, then try `L` and `S`.
   - **Expect:** the same results as inside 4T.
5. Type `Q`.
   - **Expect:** `GOODBYE`, then the machine resets to the monitor's `*` prompt by itself, because there's no 4T to return to. *Confirmed*
   - To run it again, type `L` + ENTER at the `*` prompt with the tape still mounted.

## Manual test

Run the steps in order: later steps rely on the albums added earlier. Each step names the spec scenario it checks, or is labelled *(extra check)* when it checks a design claim or that data reads back correctly. After `Run?`, the program's own prompt is `> ` (with a space), unlike the editor's `>`. Answer each prompt by typing and pressing ENTER.

### Compile and start

1. `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
   - **Record** the `End Address`. It goes into the memory map in `pascal/CLAUDE.md`, which tracks how much room is left.
2. Press `Y`. *(Start-up)*
   - **Expect:** `MUSIC CATALOGUE`, then `H FOR HELP`, then `> `.

### Command prompt

3. Type `X`. *(Unknown command)*
   - **Expect:** `UNKNOWN COMMAND - H FOR HELP`, then `> `.
4. Press ENTER alone. *(Empty line)*
   - **Expect:** `> ` again, with no message.
5. Type `H`. *(Help lists the commands)*
   - **Expect:** five lines, `A  ADD AN ALBUM`, `L  LIST ALBUMS`, `S  SHOW ONE ALBUM`, `H  HELP`, `Q  QUIT (ALBUMS ARE LOST)`, then `> `.
6. Type `L`. *(List when empty)*
   - **Expect:** `NO ALBUMS`, then `> `.

### Adding albums

7. Type `A`, then `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then ENTER alone at `TRACK 3?`. *(Add an album with tracks)*
   - **Expect:** `ADDED ALBUM 1`, then `> `.
8. Type `A`, then ENTER alone at `NAME?`. *(Empty name cancels)*
   - **Expect:** `CANCELLED`, then `> `.
9. Type `A`, `LET IT BE` at `NAME?`, then ENTER alone at `ARTIST?`. *(Empty artist cancels)*
   - **Expect:** `CANCELLED`, then `> `.
10. Type `A`, `TEST` at `NAME?`, `TEST` at `ARTIST?`, then at each `YEAR?`:
    1. `19X9` *(Letters in the year)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
    2. `69` *(Too few digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
    3. `99999` *(Too many digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again. The program keeps running, with no `Overflow` error.
    4. ENTER alone *(Empty year cancels)*. **Expect:** `CANCELLED`, then `> `.
11. Type `A`, `THE DARK SIDE OF THE MOON` at `NAME?`, `PINK FLOYD` at `ARTIST?`, `1973` at `YEAR?`, then ENTER alone at `TRACK 1?`. *(Add an album with no tracks)*
    - **Expect:** `ADDED ALBUM 2`, then `> `.

### Listing and showing

There are now exactly two albums.

12. Type `L`. *(List with albums)*
    - **Expect:** exactly these two lines, then `> `:
      ```
       1 1969 ABBEY ROAD       THE BEATLES
       2 1973 THE DARK SIDE OF PINK FLOYD
      ```
13. Type `S`, then `1` at `ALBUM NUMBER?`. *(Show an album's tracks)*
    - **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `> `.
14. Type `S`, then `2`. *(Show an album with no tracks)*
    - **Expect:** `THE DARK SIDE OF THE MOON (1973)`, then `PINK FLOYD`, then `NO TRACKS`, then `> `. The 25-character name fits within 30, so nothing is cut.
15. Type `S`, then `3`. *(Number out of range)*
    - **Expect:** `NO SUCH ALBUM`, then `> `.
16. Type `S`, then `A`. *(Not a number)*
    - **Expect:** `NO SUCH ALBUM`, then `> `.
17. Type `S`, then `99999`. *(Number too large for the machine)*
    - **Expect:** `NO SUCH ALBUM`, then `> `. The program keeps running, with no `Overflow` error.

### Track limit

18. Type `A`, `TWENTY` at `NAME?`, `TEST` at `ARTIST?`, `2000` at `YEAR?`, then `T1`, `T2` … `T20` at `TRACK 1?` to `TRACK 20?`. *(Last track ends entry)*
    - **Expect:** after `T20`, `ALBUM FULL`, then `ADDED ALBUM 3`, then `> `, with no `TRACK 21?`.
19. Type `S`, then `3`. *(extra check: the design's screen fit for a full album)*
    - **Expect:** exactly 25 lines with nothing scrolled off. `> S` is the top line, then `ALBUM NUMBER? 3`, `TWENTY (2000)`, `TEST`, ` 1 T1` to `20 T20`, then `> ` on the bottom line.

### Long text

20. Type `A`, `THE RISE AND FALL OF ZIGGY STARDUST` at `NAME?`, `ORCHESTRAL MANOEUVRES IN THE DARK` at `ARTIST?`, `1972` at `YEAR?`, then ENTER alone at `TRACK 1?`. Text longer than the screen line wraps as you type; that's expected.
    - **Expect:** `ADDED ALBUM 4`, then `> `.
21. Type `S`, then `4`. *(Long name is shortened; Long artist is shortened)*
    - **Expect:** `THE RISE AND FALL OF ZIGGY STA (1972)`, then `ORCHESTRAL MANOEUVRES IN THE D`, then `NO TRACKS`, then `> `.
22. Type `L`. *(Long artist is cut in the list)*
    - **Expect:** four lines, the last being ` 4 1972 THE RISE AND FAL ORCHESTRAL MAN`, then `> `.

### Typing ahead

23. Type `L` + ENTER, and straight away, before the listing finishes, type `H` + ENTER. *(extra check: confirmed MZ-700 behaviour)*
    - **Expect:** the listing, then `> ` with no help: the `H` is dropped (confirmed MZ-700 behaviour, see `pascal/CLAUDE.md`).

### Catalogue limit

24. *(Setup for Adding to a full catalogue)* Add albums until the catalogue is full. Each time, type `A`, any name, any artist, `2000` at `YEAR?`, and ENTER alone at `TRACK 1?`. Stop when you see `ADDED ALBUM 20`. The albums should now spread across the catalogue's whole data area, `CC1E`–`FFFF`, with album 1 lowest and album 20 just under `FFFF`. That's **unverified**: it's inferred from the memory probe's addresses, and from arrays being laid out in ascending order. The catalogue's own addresses haven't been measured. The quick adds fill only each album's name, artist and year, not its track slots.
25. Type `L`. *(extra check: data reads back across the whole area)*
    - **Expect:** 20 lines, numbered ` 1` to `20`, with the first four as before, then `> `. The screen holds 25 lines, so `> L` and the 20 lines all fit. Check that albums 1 to 4 still show the right names and years after all the later adds.
26. Type `S`, then `1`. *(extra check: album 1 unchanged after the later adds)*
    - **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `> `, unchanged by all the later adds.
27. Type `A`. *(Adding to a full catalogue)*
    - **Expect:** `CATALOGUE FULL`, then `> `, with no `NAME?` prompt.

### Quit

28. Type `Q`. *(Quit returns to 4T)*
    - **Expect:** `GOODBYE` at the start of the line below `> Q`, then 4T's editor `>`. On the MZ-700 there's one empty line between them, and no `Run?` (*Confirmed*). If `Run?` appears first, press any key other than `Y` to get to the editor.
    - `GOODBYE` is how you tell the program has ended. The editor's `>` and the catalogue's `> ` look almost the same: they differ only by a trailing space.
