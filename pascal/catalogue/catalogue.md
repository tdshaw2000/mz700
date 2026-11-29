# catalogue

A small music catalogue held in memory. Each album has a name, an artist, a year and up to 40 tracks, and the catalogue holds up to 200 albums. The text is packed into one 20000-byte pool, each field stored as a length byte followed by only the characters typed, so how many albums fit depends on how much text they hold. You drive it with single-letter commands at a `>` prompt:

| Cmd | Does |
|---|---|
| `A` | Add an album: asks `NAME?`, `ARTIST?`, `YEAR?`, then `TRACK 1?`, `TRACK 2?` … until an empty line |
| `L` | List albums: number, year, name and artist, one line each |
| `S` | Show one album: asks `ALBUM NUMBER?`, then shows its name, year, artist and tracks |
| `H` | Help |
| `Q` | Quit. The albums are lost. |

Type commands and text in **uppercase**. Names, artists and track titles hold up to 32 characters, and longer text is cut. `L` cuts them further to fit one line, a 16-character name and a 13-character artist; `S` shows all 32. An empty line at `NAME?`, `ARTIST?` or `YEAR?` cancels the add.

The behaviour is specified in `openspec/specs/catalogue/spec.md`. Until the `add-packed-storage` change is archived, its new and changed scenarios are in `openspec/changes/add-packed-storage/specs/catalogue/spec.md`, which takes precedence. Each step in the manual test below checks one of its scenarios.

**If you change the limits, types or global variables,** copy the new limit `CONST`s (`MAXALBUMS`, `MAXTRACKS`, `TITLELENGTH`, `POOLSIZE`), `TYPE` block and `VAR` block into `../memprobe.pas` and re-run it (see `../memprobe.md`), so the memory figures stay current.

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
   - **Expect:** 318 lines, numbered 1 to 318, starting `PROGRAM MUSIC;` and ending `END.`. The listing pauses every 24 lines; press a key to continue.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `catalogue.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 318 lines, numbered 10 to 3180.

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
    - **Expect:** `THE DARK SIDE OF THE MOON (1973)`, then `PINK FLOYD`, then `NO TRACKS`, then `> `. The 25-character name fits within 32, so nothing is cut.
15. Type `S`, then `3`. *(Number out of range)*
    - **Expect:** `NO SUCH ALBUM`, then `> `.
16. Type `S`, then `A`. *(Not a number)*
    - **Expect:** `NO SUCH ALBUM`, then `> `.
17. Type `S`, then `99999`. *(Number too large for the machine)*
    - **Expect:** `NO SUCH ALBUM`, then `> `. The program keeps running, with no `Overflow` error.

### Track limit

18. Type `A`, `FORTY` at `NAME?`, `TEST` at `ARTIST?`, `2000` at `YEAR?`, then `T1`, `T2` … `T40` at `TRACK 1?` to `TRACK 40?`. *(Last track ends entry)*
    - **Expect:** after `T40`, `ALBUM FULL`, then `ADDED ALBUM 3`, then `> `, with no `TRACK 41?`.
19. Type `S`, then `3`. *(Long track list pages)*
    - **Expect:** `FORTY (2000)`, `TEST`, then ` 1 T1` to `20 T20`, then `-- SPACE FOR MORE --`. That's 22 lines before the pause.
    - Press SPACE once. **Expect:** `21 T21` to `40 T40`, then `> `.

### Long text

20. Type `A`, `THE RISE AND FALL OF ZIGGY STARDUST` at `NAME?`, `ORCHESTRAL MANOEUVRES IN THE DARK` at `ARTIST?`, `1972` at `YEAR?`, then ENTER alone at `TRACK 1?`. Text longer than the screen line wraps as you type; that's expected.
    - **Expect:** `ADDED ALBUM 4`, then `> `.
21. Type `S`, then `4`. *(Long name is shortened; Long artist is shortened)*
    - **Expect:** `THE RISE AND FALL OF ZIGGY STARD (1972)`, then `ORCHESTRAL MANOEUVRES IN THE DAR`, then `NO TRACKS`, then `> `.
22. Type `L`. *(Long artist is cut in the list)*
    - **Expect:** four lines, the last being `  4 1972 THE RISE AND FAL ORCHESTRAL MA`, then `> `.

### Typing ahead

23. Type `L` + ENTER, and straight away, before the listing finishes, type `H` + ENTER. *(extra check: confirmed MZ-700 behaviour)*
    - **Expect:** the listing, then `> ` with no help: the `H` is dropped (confirmed MZ-700 behaviour, see `pascal/CLAUDE.md`).

### Using `M` to add test albums

**Until `M` is added** (group 3 of `add-packed-storage`), skip steps 24 to 34 and go on to step 35. This note goes when `M` lands.

The paging and pool-full steps add albums with the test-data generator under `M`. `M` shows its summary and the index, then asks `DUMP FROM BYTE?` and `GENERATE HOW MANY?`. Once the catalogue holds more than a page of albums, the index pauses with `-- SPACE FOR MORE --`: press `Q` to skip the rest of it. Press ENTER alone at `DUMP FROM BYTE?` to skip the dump, and at `GENERATE HOW MANY?` to skip generating. Generated names are random letters and aren't meant to be readable.

### Paging

In these steps and step 19, if a listing stops at its first `-- SPACE FOR MORE --` without a key being pressed, record it as a finding. It would mean the ENTER that started the command was still held when the pause came, and was read as "stop". The fix is for the pause to wait for every key to be released before reading one.

24. *(Setup for Exactly one page has no pause)* Type `M`, skip the dump, and answer `18` at `GENERATE HOW MANY?`.
    - **Expect:** `GENERATED 18`, then `> `. There are now 22 albums.
25. Type `L`. *(Exactly one page has no pause)*
    - **Expect:** 22 lines, `  1` to ` 22`, then `> `, with no `-- SPACE FOR MORE --`.
26. *(Setup for Next page on SPACE)* Type `M`, press `Q` at the index's pause, skip the dump, and answer `8`.
    - **Expect:** `GENERATED 8`, then `> `. There are now 30 albums.
27. Type `L`. *(Next page on SPACE)*
    - **Expect:** 22 lines, `  1` to ` 22`, then `-- SPACE FOR MORE --`.
    - Press SPACE once. **Expect:** ` 23` to ` 30`, then `> `.
28. *(Setup for Held SPACE turns one page)* Type `M`, press `Q` at the index's pause, skip the dump, and answer `15`.
    - **Expect:** `GENERATED 15`, then `> `. There are now 45 albums.
    - About 3% of runs don't fit 45 albums, and show `CATALOGUE FULL` with a smaller count instead. Then steps 29 and 30 can't run this time: skip to step 31, and check them on another attempt. Quit, compile and run again (`C`, then `Y`), use `M` to generate `45` into the empty catalogue, check for `GENERATED 45`, then run steps 29 and 30.
29. Type `L`. At the first `-- SPACE FOR MORE --`, hold SPACE down for about a second, then let go. *(Held SPACE turns one page)*
    - **Expect:** only the next page, ` 23` to ` 44`, then `-- SPACE FOR MORE --` again.
    - If more than one page goes by, the held key repeats with `CHR(0)` gaps between repeats, which is **unverified** (see the Paging decision in the change's `design.md`). Record it as a finding.
30. At that second pause, press `Q`. *(Stop on another key)*
    - **Expect:** the listing stops and `> ` appears, with no ` 45` line.

### Catalogue limit

An album takes name length + artist length + 3 bytes (two length bytes and the track-count byte), plus each track's length + 1.

31. *(Setup for Pool fills during an add)* Type `M`, press `Q` at the index's pause, skip the dump, then answer `200` at `GENERATE HOW MANY?`.
    - **Expect:** `CATALOGUE FULL`, then `GENERATED n`, then `> `. `n` is however many more fit, often only a few: the pool holds around 50 generated albums.
    - Type `M` again and read the free byte count from the summary. If it's **fewer than 5**, `A` will answer `CATALOGUE FULL` straight away, so step 32 can't run this time. Carry on from step 34 for now. Afterwards, make another attempt: quit, compile and run again (`C`, then `Y`), add album 1 as in step 7, then run steps 31 to 35. The generated albums are random, so the room left over will almost certainly differ. Whether `RANDOM` repeats the same sequence each run is **unverified**. If the free count is again fewer than 5, answer step 31 with a number smaller than `200`, such as the album count `M` showed minus 5.
32. Type `A`, a 32-character name, a 32-character artist, `2000` at `YEAR?`, then 32-character track titles until the add stops. Text longer than the screen line wraps as you type; that's expected. At 40 tracks this album would take 1387 bytes, the largest possible album. The generator stopped because an album no bigger than that didn't fit, so this one is certain to run out of room before `ALBUM FULL`. *(Pool fills during an add)*
    - **Expect:** `CATALOGUE FULL - ALBUM NOT ADDED`, then `> `, straight after the first field that doesn't fit. That's usually a track, but if `F` is small it can come after `NAME?` (`F` below 33), `ARTIST?` (`F` from 33 to 65) or `YEAR?` (`F` = 66, no room for the track-count byte).
    - Type `M`. **Expect:** the same album count and free byte count as before this step: the dropped album left nothing behind.
    - Type `L`, pressing SPACE at each `-- SPACE FOR MORE --`. **Expect:** the last line's number is `M`'s album count, and the dropped album isn't listed.
33. *(Setup for Adding to a full catalogue)* Using the free byte count `F` from `M`'s summary, add one album that uses between `F` − 4 and `F` bytes, so fewer than 5 are left:
    - Tracks: `k` = (`F` − 5) `DIV` 33, but at most 40, each a 32-character title.
    - The name and artist lengths add up to `F` − 3 − 33 × `k`. Split that between them, each from 1 to 32 characters.
    - Any `F` from 5 to 1387 can be filled exactly this way.
    - **Worked example:** `F` = 1000 gives `k` = 995 `DIV` 33 = 30 tracks (990 bytes), and 1000 − 3 − 990 = 7 characters for the name and artist, say `ABCD` and `XYZ`. The album takes 4 + 3 + 3 + 990 = 1000 bytes, leaving 0.
    - **Expect:** `ADDED ALBUM n`, then `> `. `M`'s summary then shows fewer than 5 bytes free.
34. Type `A`. *(Adding to a full catalogue)*
    - **Expect:** `CATALOGUE FULL`, then `> `, with no `NAME?` prompt.
35. Type `S`, then `1`. *(extra check: album 1 unchanged after the generator filled the pool)*
    - **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `> `.

### Quit

36. Type `Q`. *(Quit returns to 4T)*
    - **Expect:** `GOODBYE` at the start of the line below `> Q`, then 4T's editor `>`. On the MZ-700 there's one empty line between them, and no `Run?` (*Confirmed*). If `Run?` appears first, press any key other than `Y` to get to the editor.
    - `GOODBYE` is how you tell the program has ended. The editor's `>` and the catalogue's `> ` look almost the same: they differ only by a trailing space.
