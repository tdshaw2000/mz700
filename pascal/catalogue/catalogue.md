# catalogue

A small music catalogue held in memory. Each album has a name, an artist, a year and up to 40 tracks, and the catalogue holds up to 200 albums. The text is packed into one 14500-byte pool, each field stored as a length byte followed by only the characters typed, so how many albums fit depends on how much text they hold.

You drive it from a full-screen album list. Row 0 shows `A ADD  S SHOW  M MEMORY` and, at the right, the counter `n OF m`: the selected album and the album count, each right-justified in 3 columns. Rows 1 to 23 show 23 albums a page: number, year, name and artist, with `>` in column 0 on the selected album. Row 24 shows `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`. Keys act at once, with no ENTER:

| Key | Does |
|---|---|
| cursor up, cursor down | Select the previous or next album. Moving off the page's top or bottom row shows the previous or next page. |
| `A` | Add an album: asks `NAME?`, `ARTIST?`, `YEAR?`, then `TRACK 1?`, `TRACK 2?` … until an empty line. The new album is selected. |
| `S` | Show the selected album: its name, year, artist and tracks |
| `M` | Memory dump: where the pool and index sit and how full they are, the album index, a hex dump of the pool from a chosen byte, and a generator of random test albums |
| `W` | Save to tape: asks `FILE NAME (MUSICCAT)?`, then saves every album under that name |
| `R` | Load from tape: asks for the name the same way, then replaces every album in memory with the ones on tape, without asking. Album 1 is selected. |
| `H` | Help |
| `Q` | Quit. Albums not saved with `W` are lost. |

Other keys are ignored. `A`, `S`, `M`, `W`, `R` and `H` clear the screen and run "in line mode", as the whole program used to: you type each answer and press ENTER. Each ends with `PRESS A KEY`, and a key brings back the list.

- **Don't use the cursor keys at a line-mode prompt.** They move the cursor around the screen, typing lands wherever it is, and what `READLN` then reads isn't understood (`screenprobe` 6B, see `pascal/CLAUDE.md`).
- Type commands and text in **uppercase**. Lowercase letters are ignored on the list.
- Names, artists and track titles hold up to 32 characters, and longer text is cut. The list cuts them further to fit one row, a 16-character name and a 13-character artist; `S` shows all 32.
- An empty line at `NAME?`, `ARTIST?` or `YEAR?` cancels the add.
- The program is compiled with `(*$C-*)`, so SHIFT+BREAK doesn't pause it.

The behaviour is specified in `openspec/specs/catalogue/spec.md`. Each step in the manual test below checks one of its scenarios.

**If you change the limits, types or global variables,** copy the new limit `CONST`s (`MAXALBUMS`, `MAXTRACKS`, `TITLELENGTH`, `POOLSIZE`), `TYPE` block and `VAR` block into `../memprobe.pas` and re-run it (see `../memprobe.md`), so the memory figures stay current.

## Tape layout

`W` saves, and `R` loads, one contiguous block of memory with a single `TOUT` or `TIN`. That works only because 4T allocates globals downwards from `FFFF` in declaration order, with no gaps (*Confirmed*, see the memory map in `pascal/CLAUDE.md`). So **the first five variables in the `VAR` block must stay declared first, in this order:** `TEXTPOOL`, `POOLUSED`, `ALBUMSTART`, `ALBUMYEAR`, `ALBUMCOUNT`. Nothing may be declared between them.

Counted from `ALBUMCOUNT`, the lowest of the five, the block holds:

| Offset | Bytes | Variable |
|---|---|---|
| 0 | 2 | `ALBUMCOUNT` |
| 2 | 400 | `ALBUMYEAR` |
| 402 | 400 | `ALBUMSTART` |
| 802 | 2 | `POOLUSED` |
| 804 | `POOLUSED` | the used part of `TEXTPOOL` |

`BLOCKSTART` and `BLOCKSIZE` are the only code that knows this. An empty catalogue saves 804 bytes, and a full one 804 + 14500, so in the release build the block runs from `C438` to `FFFF`.

- File names are 8 characters on this build. A longer name is cut to 8, and a shorter one is padded with spaces, which 4T turns into the name's end. Names containing a space aren't supported.
- **Only load files that `W` saved.** `TIN` takes the size from the tape and doesn't check it, so a big enough file of another kind would load past `FFFF` and probably crash the machine. After a load, the album count, the pool's used count and the album starts are checked, and a file that fails is rejected with `BAD TAPE - CATALOGUE EMPTIED`. But the check can't undo an overrun, and a foreign file shorter than 804 bytes can slip through.
- **After changing `POOLSIZE` or `MAXALBUMS`,** old tapes need thought. See "Migration Plan" in `openspec/changes/archive/2026-11-29-add-tape-storage/design.md`.

## Two builds

The program's code no longer fits beside the 14500-byte pool inside 4T, so there are two builds of the same source:

- **The release build** is the committed source, with `POOLSIZE=14500`, translated with `T` into a standalone program (see "Release build" below). Its tapes are the real catalogue's, and `albums2mzf`'s tapes are built for it.
- **The development build** is the same source with a smaller `POOLSIZE`, compiled and run inside 4T. It's used for most of the manual test. Its pool is **10000** bytes, which fits with 1797 bytes of stack headroom at `a01e127` (see "The development build" below). The pool, index and `ALBUMCOUNT` then sit higher in memory (the lowest global at `D5A5` instead of `C411`, with a 10000-byte pool).

**Never load a tape from one build into the other.** The block starts at `ADDR(ALBUMCOUNT)`, which moves with `POOLSIZE`. A release tape whose pool holds more bytes than the development `POOLSIZE` would load past `FFFF`. Save development tapes as `DEVCAT`, or, in the manual test, under the names its steps give, to new `.tmz` files whose names start with `dev`. Mount only release tapes in the release build.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode). Press ENTER at the loader's first two questions, and **answer `3600` at the third, the symbol table size.** With anything smaller (3000 and 3300 were tried) the compile stops with `No Table Space`. The bigger table moves the text start from `62B0` to `6646` (see `pascal/CLAUDE.md`). If even 3600 gives `No Table Space`, reload 4T and answer 100 more, and **record** the size that worked. Then get to the editor's `>` prompt and use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas --copy-to <emulator folder>
   ```
   This writes `pascal/catalogue/build/CATALOGUE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `CATALOGUE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,CATALOGUE`.
4. `L1,32767`.
   - **Expect:** 674 lines, numbered 1 to 674, starting `PROGRAM MUSIC;` and ending `END.`. The listing pauses every 24 lines; press a key to continue.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `catalogue.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 674 lines, numbered 10 to 6740.

### The development build

The source as loaded is the release build. For the development build, replace the `POOLSIZE` line before compiling. **Do this again after every reload of 4T or `G`:** the edit lives only in 4T's text. Without it, the run stops with `Out of RAM at PC=CD61` (*Confirmed*), because the 14500-byte pool no longer fits inside 4T.

1. At the editor's `>`, type `7   POOLSIZE=10000;` + ENTER (after the paste route, `70   POOLSIZE=10000;`). Typing a line number and text replaces that line.
2. `L7,7` (or `L70,70`).
   - **Expect:** that one line, `POOLSIZE=10000;`. Line 2 is `(*$C-*)`, so `POOLSIZE` is line 7.
3. Compile as in the manual test's step 1, and check the room left for the stack. The lowest global sits at `10000H` − `POOLSIZE` − 843, and it must be at least 1537 bytes above the End Address, as inside 4T before this change. So `POOLSIZE` may be at most 63156 − the End Address, in decimal. At `a01e127` the End Address was `CEA0` (52896), which allows 10260, so 10000 fits.
   - If the End Address has grown and 10000 is too big, or the run stops with `Out of RAM at PC=…`, use the largest multiple of 500 that fits instead, and compile again.
   - **Record** the value used, and tell Claude: the figures in the manual test are for 10000, and they need working out again for any other value.

## Release build

4T's `T` command translates the catalogue into a program that runs without 4T, which leaves room for the 14500-byte pool. *Confirmed* on the MZ-700 (see "Standalone" in the memory map in `pascal/CLAUDE.md`).

1. Load the committed source into 4T by either route above, **without** the development build's edit. `L7,7` should show `POOLSIZE=14500;`.
2. Type `L1,1,CATSA`. That sets `CATSA` as the remembered find string, which `T` uses as the file name. Without it, `T` names the tape after the `G` load, cut to 8 characters (`CATALOGU`). Only `CATSA` has been tried. The MZF name field holds 16 characters, but what 4T does with longer names is **unverified**.
3. Get the emulator's tape ready to record to a **new** file, then type `T1` + ENTER.
   - **Expect:** the compile listing, then `Ok?`. Answer `Y`, and the program is saved to tape.
   - **Record** the `End Address` and the name of the `.tmz`. The End Address is the last byte of the program (`50D6` at `a01e127`, *Confirmed*).
   - The compiler is destroyed, so reload 4T before editing again.
4. To run it: reset the emulator to the monitor's `*` prompt, mount the saved tape, and type `L` + ENTER. The program loads and runs at `1200`.
5. `Q` ends it: `GOODBYE`, then the machine resets to the monitor's `*` prompt by itself, because there's no 4T to return to. *Confirmed*

## Manual test

Run the steps in order: later steps rely on the albums added earlier. Each step names the spec scenario it checks, or is labelled *(extra check)* when it checks a design claim or that data reads back correctly.

- **Steps 1 to 58 use the development build,** with a 10000-byte pool. The release steps after them use the release build.
- **Every line-mode command ends with `PRESS A KEY`.** Unless a step says otherwise, press SPACE there to get back to the list.
- **"Select album n"** means press cursor up or down until the `>` is on album n, as the counter shows.
- Answer each line-mode prompt by typing and pressing ENTER. Commands on the list are single keys, with no ENTER.

### Compile and start

1. Load the development build (see "Getting it into 4T"), then `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
   - **Record** the `End Address`. It goes into the memory map in `pascal/CLAUDE.md`, which tracks how much room is left.
   - If `Y` at `Run?` then gives `Out of RAM at PC=…`, follow "The development build" step 3.
2. Press `Y`. *(Start-up with no albums)*
   - **Expect:** the screen clears. Row 0 shows `A ADD  S SHOW  M MEMORY`, with no counter. Row 1 shows `NO ALBUMS`. Row 24 shows `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`, and the screen doesn't scroll.

### The empty list

3. Press `X`, then `L`, then cursor right, then cursor up and cursor down. *(Other keys are ignored)*
   - **Expect:** nothing changes.
4. Press `S`. *(Show with no albums)*
   - **Expect:** nothing changes: the screen isn't cleared, and no `PRESS A KEY` appears.
5. Press `H`. *(Help lists the commands; Help and back)*
   - **Expect:** the screen clears, then these eight lines, then `PRESS A KEY`, and the help stays on screen:
     ```
     UP/DOWN  SELECT AN ALBUM
     A  ADD AN ALBUM
     S  SHOW THE SELECTED ALBUM
     M  MEMORY DUMP
     W  SAVE TO TAPE
     R  LOAD FROM TAPE
     H  HELP
     Q  QUIT (UNSAVED ALBUMS ARE LOST)
     ```
   - Press SPACE. **Expect:** the list again, as in step 2.
6. Press `H`, and at `PRESS A KEY` hold `H` down for about a second, then let go. *(Held key at the end of a command)*
   - **Expect:** the list appears once, and the help doesn't come back.
7. Press `W`, then type `ROCK` at `FILE NAME (MUSICCAT)?`. Before pressing ENTER, get the emulator's tape (CMT) ready to record to a **new** file, named starting with `dev`. mz800emu adds a save to the end of a `.tmz` that's already mounted, and a later load would find any older copy first. *(Name typed; Save an empty catalogue)*
   - **Expect:** `WRITING ROCK`, then `SAVED 0 ALBUMS`, then `PRESS A KEY`. `↓ RECORD.PLAY` may come first, and the CMT answers it. It didn't appear at `a01e127`. That it depends on the CMT's state is inferred (see "Screen output" in `pascal/CLAUDE.md`).
   - **Record** the name of the `.tmz` the save created. A later step loads it.
   - A name shorter than 8 characters shows as `WRITING ROCK`, with nothing after it (*Confirmed*, `5041a76`). If anything else appears after `ROCK`, record it as a failure.

### Adding albums

8. Press `A`, then type `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then ENTER alone at `TRACK 3?`. *(Add an album with tracks; First album after the first add)*
   - **Expect:** the prompts start at the top of a cleared screen, then `ADDED ALBUM 1`, then `PRESS A KEY`.
   - Press SPACE. **Expect:** row 1 shows `>  1 1969 ABBEY ROAD       THE BEATLES`, and the counter shows `1 OF 1`, each number right-justified in 3 columns (`  1 OF   1`).

### Memory dump

`M` shows a summary and the album index, then asks `DUMP FROM BYTE?` and `GENERATE HOW MANY?`, then `PRESS A KEY`. There is now exactly one album, Abbey Road, which takes 48 bytes. Below, `pppp` stands for the pool's address from the `POOL AT` line, and `iiii` for the index's. Each dump line's address is 8 more than the line before.

9. Press `M`. *(extra check: the summary in the development build. Summary and index itself is checked in the release build, step R3.)*
    - **Expect:** these lines, then `DUMP FROM BYTE?`:
      ```
      POOL AT pppp  INDEX AT iiii
      BYTES USED 48 FREE 9952 OF 10000
      ALBUMS 1 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
      ```
    - With a 10000-byte pool, `POOL AT` should be `D8F0` and `INDEX AT` `D75E`, 4500 bytes above the release build's `C75C` and `C5CA` (worked out from the declaration order). **Record** both.
10. Answer `1` at `DUMP FROM BYTE?`. *(Dump of the pool)*
    - **Expect:** six lines, then `GENERATE HOW MANY?`:
      ```
      pppp 0A 41 42 42 45 59 20 52  .ABBEY R
      pppp 4F 41 44 0B 54 48 45 20  OAD.THE
      pppp 42 45 41 54 4C 45 53 02  BEATLES.
      pppp 0D 43 4F 4D 45 20 54 4F  .COME TO
      pppp 47 45 54 48 45 52 09 53  GETHER.S
      pppp 4F 4D 45 54 48 49 4E 47  OMETHING
      ```
    - Each field starts with its length byte: `0A` is 10 for `ABBEY ROAD`, `0B` is 11 for `THE BEATLES`, `02` is the track count, and `0D` and `09` start the two tracks. They show as `.` on the right because they're below 32. The second line ends with a space, the one in `THE BEATLES`.
    - A length or count byte from 32 to 95 *does* show as a character, because that's what's stored: a 32-character field's length byte `20` shows as a space, and a 40-track count `28` shows as `(`.
11. Press ENTER alone at `GENERATE HOW MANY?`.
    - **Expect:** `PRESS A KEY`, with nothing generated.
12. Press `M`, then answer `45` at `DUMP FROM BYTE?`. *(extra check: a dump from the middle of the pool, ending part-way through a line)*
    - **Expect:** one line, `pppp 48 49 4E 47  HING`, whose address is the `POOL AT` address plus `2C` (44). Then `GENERATE HOW MANY?`: press ENTER alone.
13. Press `M`, then ENTER alone at `DUMP FROM BYTE?`. *(Skip the dump)*
    - **Expect:** no dump, and `GENERATE HOW MANY?` straight away.
    - Answer `0`. *(Bad generate count)* **Expect:** `BAD NUMBER`, then `PRESS A KEY`.
14. Press `M`, then answer `0` at `DUMP FROM BYTE?`. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, no dump, then `GENERATE HOW MANY?`.
    - Answer `A`. *(Bad generate count)* **Expect:** `BAD NUMBER`, then `PRESS A KEY`.
15. Press `M`, then answer `49`, one past the last byte used. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, then `GENERATE HOW MANY?`.
    - Answer `99999`. *(Bad generate count)* **Expect:** `BAD NUMBER`, then `PRESS A KEY`. The program keeps running, with no `Overflow` error.
16. Press `M`, then answer `A`. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, then `GENERATE HOW MANY?`: press ENTER alone.
17. Press `M`, then answer `99999`. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, with no `Overflow` error, then `GENERATE HOW MANY?`: press ENTER alone.
    - The summary at the top of this `M` still shows `BYTES USED 48` and `ALBUMS 1 OF 200`: none of the bad answers generated anything.

### More adding

18. Press `A`, then ENTER alone at `NAME?`. *(Empty name cancels)*
    - **Expect:** `CANCELLED`, then `PRESS A KEY`. After SPACE, the counter still shows `1 OF 1`.
19. Press `A`, type `LET IT BE` at `NAME?`, then ENTER alone at `ARTIST?`. *(Empty artist cancels)*
    - **Expect:** `CANCELLED`, then `PRESS A KEY`.
20. Press `A`, type `TEST` at `NAME?` and `TEST` at `ARTIST?`, then at each `YEAR?`:
    1. `19X9` *(Letters in the year)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
    2. `69` *(Too few digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
    3. `99999` *(Too many digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again. The program keeps running, with no `Overflow` error.
    4. ENTER alone *(Empty year cancels)*. **Expect:** `CANCELLED`, then `PRESS A KEY`.
21. Press `A`, type `THE DARK SIDE OF THE MOON` at `NAME?`, `PINK FLOYD` at `ARTIST?`, `1973` at `YEAR?`, then ENTER alone at `TRACK 1?`. *(Add an album with no tracks)*
    - **Expect:** `ADDED ALBUM 2`, then `PRESS A KEY`. After SPACE, album 2 is selected and the counter shows `2 OF 2`.

### The list and showing

There are now exactly two albums.

22. Press cursor up. *(List with albums)*
    - **Expect:** exactly these rows, and the counter shows `1 OF 2`:
      ```
      >  1 1969 ABBEY ROAD       THE BEATLES
         2 1973 THE DARK SIDE OF PINK FLOYD
      ```
    - Press `H`, then SPACE at `PRESS A KEY`. *(Help and back)* **Expect:** the list comes back with album 1 still selected, `1 OF 2`.
23. Press cursor up again. *(Stop at the ends)*
    - **Expect:** nothing changes.
24. Press `S`. *(Show an album's tracks)*
    - **Expect:** the screen clears and shows `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `PRESS A KEY`. After SPACE, album 1 is still selected.
25. Press cursor down, then `S`. *(Show an album with no tracks)*
    - **Expect:** `THE DARK SIDE OF THE MOON (1973)`, then `PINK FLOYD`, then `NO TRACKS`, then `PRESS A KEY`. The 25-character name fits within 32, so nothing is cut.
26. After SPACE, with album 2, the last one, selected, press cursor down. *(Stop at the ends)*
    - **Expect:** nothing changes.

### Saving to tape

There are still exactly two albums. For each save, get the CMT ready to record before pressing ENTER at the name prompt, as in step 7, and **record** the name of the `.tmz` it creates. Steps 27 and 28 can share one file, because their names differ: `TIN` skips a record whose name doesn't match (*Confirmed*).

27. Press `W`, then ENTER alone at `FILE NAME (MUSICCAT)?`. *(Default name; Save a catalogue)*
    - **Expect:** `WRITING MUSICCAT`, perhaps after `↓ RECORD.PLAY` as in step 7, then `SAVED 2 ALBUMS`, then `PRESS A KEY`.
    - After SPACE, the list shows the same two rows as in step 22: saving left the albums unchanged.
28. Press `W`, then type `COLLECTION` at `FILE NAME (MUSICCAT)?`. *(Long name is cut)*
    - **Expect:** `WRITING COLLECTI`, perhaps after `↓ RECORD.PLAY` as in step 7, then `SAVED 2 ALBUMS`, then `PRESS A KEY`.

### Track limit and moving

29. Press `A`, type `FORTY` at `NAME?`, `TEST` at `ARTIST?`, `2000` at `YEAR?`, then `T1`, `T2` … `T40` at `TRACK 1?` to `TRACK 40?`. *(Last track ends entry)*
    - **Expect:** after `T40`, `ALBUM FULL`, then `ADDED ALBUM 3`, then `PRESS A KEY`, with no `TRACK 41?`.
30. Select album 1, then press cursor down once. *(Move down within a page)*
    - **Expect:** the `>` moves from row 1 to row 2, and the counter shows `2 OF 3`. That's two spaces, `2 OF`, three spaces and `3`: `  2 OF   3`, in columns 30 to 39. Nothing else on the screen changes, and the move looks instant.
31. Select album 1, then hold cursor down for about a second, then let go. *(Held key moves one album)*
    - **Expect:** album 2 is selected, not album 3.
32. Select album 3 and press `S`. *(Long track list pages; Paging: Next page on SPACE)*
    - **Expect:** `FORTY (2000)`, `TEST`, then ` 1 T1` to `20 T20`, then `-- SPACE FOR MORE --`. That's 22 lines before the pause.
    - Press SPACE once. **Expect:** `21 T21` to `40 T40`, then `PRESS A KEY`.
    - If the tracks stop at the first `-- SPACE FOR MORE --` without a key being pressed, record it as a finding: the `S` would have been read as "stop".
33. Press `S` again, and at the `-- SPACE FOR MORE --` press `Q`. *(Paging: Stop on another key)*
    - **Expect:** the tracks stop, with no `21 T21`, and `PRESS A KEY` appears. Press SPACE: the list is back, and the program is still running.

### Long text

34. Press `A`, type `THE RISE AND FALL OF ZIGGY STARDUST` at `NAME?`, `ORCHESTRAL MANOEUVRES IN THE DARK` at `ARTIST?`, `1972` at `YEAR?`, then ENTER alone at `TRACK 1?`. Text longer than the screen line wraps as you type; that's expected.
    - **Expect:** `ADDED ALBUM 4`, then `PRESS A KEY`.
35. Press SPACE. *(Long artist is cut in the list)*
    - **Expect:** row 4 shows `>  4 1972 THE RISE AND FAL ORCHESTRAL MA`, all 40 columns, and row 5 is empty: the full row didn't push anything down.
36. Press `S`. *(Long name is shortened; Long artist is shortened)*
    - **Expect:** `THE RISE AND FALL OF ZIGGY STARD (1972)`, then `ORCHESTRAL MANOEUVRES IN THE DAR`, then `NO TRACKS`, then `PRESS A KEY`.

### Using `M` to add test albums

The paging and pool-full steps add albums with the test-data generator under `M`. `M` shows its summary and the index, then asks `DUMP FROM BYTE?` and `GENERATE HOW MANY?`. Once the catalogue holds more than a page of albums, the index pauses with `-- SPACE FOR MORE --`: press `Q` to skip the rest of it. Press ENTER alone at `DUMP FROM BYTE?` to skip the dump, and at `GENERATE HOW MANY?` to skip generating. Generated names are random letters and aren't meant to be readable.

The generator starts from the same seed every time the program runs, so the generated albums, and the counts below, are the same on every run. They were worked out on the host with a model of the generator, for a 10000-byte pool. Any change to `NEXTRANDOM`, `RANDOMSEED`, the generator's ranges, the order it draws numbers in, or the development `POOLSIZE` means working them out again.

### Paging and pages

37. Press `M`, skip the dump, and answer `18` at `GENERATE HOW MANY?`. *(Setup for the page steps)*
    - **Expect:** `GENERATED 18`, then `PRESS A KEY`. There are now 22 albums.
    - After SPACE, album 4 is still selected, and albums 5 to 9, the first generated ones, are exactly:
      ```
         5 2008 MSN              ZWZXTGDKAFQXB
         6 1957 LXQIHYHNVYGO     CECQOIBTYZJPG
         7 2013 LWLJRJZNMQZKJ    RKZVUTWQFKHUA
         8 1970 HKOFEMILQWMIQCCZ URXYMUWUCFCOK
         9 1973 E                RYOIWMSM
      ```
38. Select album 12 and press `S`. *(Paging: Exactly one page has no pause)*
    - **Expect:** 22 lines (name, artist and 20 tracks, ` 1` to `20`), then `PRESS A KEY`, with no `-- SPACE FOR MORE --`.
39. Press `M`. The summary and the 22-album index don't fit one page, so the index pauses with `-- SPACE FOR MORE --`. Press `Q`. *(Skip a long index)*
    - **Expect:** the index stops, and `DUMP FROM BYTE?` appears straight away.
    - Skip the dump, and answer `200` at `GENERATE HOW MANY?`. *(Generate until full)* **Expect:** `CATALOGUE FULL`, then `GENERATED 4`, then `PRESS A KEY`. There are now 26 albums, and the album that didn't fit left nothing behind (checked in step 44).
40. Press SPACE. *(The screen never scrolls)*
    - **Expect:** a full page, albums 1 to 23 on rows 1 to 23. Row 0's bar is still at the top and row 24's bar at the bottom, and the counter shows `4 OF 26`.
41. Select album 23, on row 23, then press cursor down. *(Next page)*
    - **Expect:** the list is redrawn with albums 24 to 26 on rows 1 to 3, the `>` on row 1, and the counter shows `24 OF 26`. The spec's example has 30 albums; the development pool holds 26.
    - **Record** roughly how long the redraw takes.
42. Press cursor up. *(Previous page)*
    - **Expect:** the list is redrawn with albums 1 to 23, the `>` on row 23, and the counter shows `23 OF 26`.
    - **Record** roughly how long this full page takes to draw.
43. Press `M`, press `Q` at the index's pause, and answer `1` at `DUMP FROM BYTE?`. The pool now holds 9620 bytes, so the dump runs to many pages. At its first `-- SPACE FOR MORE --`, hold SPACE down for about a second, then let go. *(Held SPACE turns one page)*
    - **Expect:** the first page is 22 dump lines, from the `POOL AT` address to that address plus `A8`. Holding SPACE shows only the next page, from the `POOL AT` address plus `B0` to plus `158`, then `-- SPACE FOR MORE --` again.
    - A held key reads continuously, so the page turns only when SPACE is released (*Confirmed*, see `pascal/CLAUDE.md`). If more than one page goes by, record it as a failure.
    - At that second pause, press `Q`. *(Paging: another key ends only the current section in `M`)* **Expect:** the dump stops, and `GENERATE HOW MANY?` appears straight away. Press ENTER alone.

### Catalogue limit

An album takes name length + artist length + 3 bytes (two length bytes and the track-count byte), plus each track's length + 1.

44. *(extra check: the album that didn't fit left nothing behind)* Select album 26, the last, and press `S`. Note its last track title, press SPACE at the pause, and count the title's letters, `k`. Then press `M`, press `Q` at the index's pause, and answer `BYTES USED` − 39 at `DUMP FROM BYTE?`, to dump the pool's last 40 bytes.
    - **Expect:** five lines. The last `k` bytes are that title's letters, and the byte just before them is `k` in hex (for example `0D` for 13). Here the model gives a last title of 1 letter, `R`, so the pool ends with `01 52`.
    - If the dump ends with other letters, a partial album was left in the pool: record it as a failure.
    - Press ENTER alone at `GENERATE HOW MANY?`. Then press `M` and read the summary. **Expect:** `BYTES USED 9620 FREE 380 OF 10000` and `ALBUMS 26 OF 200`. Press `Q` at the index's pause, then ENTER alone at both prompts.
45. Press `A`, type `A` at `NAME?`, `B` at `ARTIST?`, `2000` at `YEAR?`, then the 32-character title `ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEF` at each of `TRACK 1?` to `TRACK 12?`. Pasting the title saves typing it. *(Pool fills during an add)*
    - With 380 bytes free, the name and artist take 4 and the track count 1, leaving 375. Tracks 1 to 11 take 33 each, 363 in all, leaving 12. Track 12 needs 33 and doesn't fit, so the whole album, including tracks 1 to 11, has to be dropped.
    - **Expect:** `TRACK 12?` appears, and straight after track 12, `CATALOGUE FULL - ALBUM NOT ADDED`, then `PRESS A KEY`.
    - After SPACE, the counter's album count is still `26`, and the list doesn't show the album.
    - Press `M`. **Expect:** still `BYTES USED 9620 FREE 380 OF 10000` and `ALBUMS 26 OF 200`: the dropped album left nothing behind.
46. *(Setup for Adding to a full catalogue; New album is selected)* Using the free byte count `F` from `M`'s summary, add one album that uses between `F` − 4 and `F` bytes, so fewer than 5 are left:
    - Tracks: `k` = (`F` − 5) `DIV` 33, but at most 40, each a 32-character title.
    - The name and artist lengths add up to `F` − 3 − 33 × `k`. Split that between them, each from 1 to 32 characters.
    - Any `F` from 5 to 1387 can be filled exactly this way.
    - **Here `F` is 380:** `k` = 375 `DIV` 33 = 11 tracks (363 bytes), and 380 − 3 − 363 = 14 characters for the name and artist. Select album 1 first. Then press `A`, type `ABCDEFG` (7) at `NAME?`, `ABCDEFG` (7) at `ARTIST?`, `2000` at `YEAR?`, step 45's 32-character title at `TRACK 1?` to `TRACK 11?`, then ENTER alone at `TRACK 12?`. The album takes 7 + 7 + 3 + 363 = 380 bytes, leaving 0.
    - **Expect:** `ADDED ALBUM 27`, then `PRESS A KEY`.
    - After SPACE, the list shows albums 24 to 27, with album 27 selected and the counter showing `27 OF 27`. The spec's example adds album 31 to 30; the development pool holds 27.
    - `M`'s summary then shows `BYTES USED 10000 FREE 0 OF 10000`.
47. Press `A`. *(Adding to a full catalogue)*
    - **Expect:** `CATALOGUE FULL`, then `PRESS A KEY`, with no `NAME?` prompt.
48. Select album 1, and press `S`. *(extra check: album 1 unchanged after the generator filled the pool)*
    - **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `PRESS A KEY`.

### Quit

49. Press `Q`. *(Quit returns to 4T)*
    - **Expect:** the screen clears and shows `GOODBYE` on its top line, then 4T's editor `>`. If `Run?` appears first, press any key other than `Y` to get to the editor.

### Generating into an empty catalogue

50. Compile and run again: `C`, then `Y`. Press `M`.
    - **Expect:** `BYTES USED 0 FREE 10000 OF 10000` and `ALBUMS 0 OF 200`, no index lines, then `DUMP FROM BYTE?`. Press ENTER alone.
51. Answer `5` at `GENERATE HOW MANY?`. *(Generate albums)*
    - **Expect:** `GENERATED 5`, then `PRESS A KEY`.
    - After SPACE, the list shows 5 albums, each with a year from 1950 to 2025, with album 1 selected. They're step 37's albums 5 to 9 renumbered 1 to 5, because the generator starts again from the same seed:
      ```
      >  1 2008 MSN              ZWZXTGDKAFQXB
         2 1957 LXQIHYHNVYGO     CECQOIBTYZJPG
         3 2013 LWLJRJZNMQZKJ    RKZVUTWQFKHUA
         4 1970 HKOFEMILQWMIQCCZ URXYMUWUCFCOK
         5 1973 E                RYOIWMSM
      ```
52. Select each album from 1 to 5 in turn and press `S`. *(Random content)*
    - **Expect:** each name and artist is 1 to 32 letters from `A` to `Z`, not meant to be readable. Each album has from 0 to 40 tracks, each 1 to 32 letters, or shows `NO TRACKS`. Here album 1 has 14 tracks, album 2 shows `NO TRACKS`, album 3 has 32, album 4 has 10 and album 5 has 36. Albums 3 and 5 page, as in step 32.
53. Press `M`, then answer `1` at `DUMP FROM BYTE?`, and page through with SPACE. *(Random content)*
    - **Expect:** the first byte is album 1's name length, followed by that many letters, then the artist's length and letters, then the track count. Lengths from 32 show as characters, as step 10 describes. At the dump's first `-- SPACE FOR MORE --`, press `Q`. *(Paging: another key ends only the current section in `M`)*
    - **Expect:** the dump stops, and `GENERATE HOW MANY?` appears straight away. Press ENTER alone.

### Loading from tape

These steps load the development tapes saved in steps 7, 27 and 28. For each load, mount the named `.tmz` for playback before pressing ENTER at the name prompt. `TIN` shows `↓ PLAY`, which the CMT answers, then `Found` and the name, then `Loading`, the last two in lowercase, as in the tape probe.

54. Press `R`, then ENTER alone at `FILE NAME (MUSICCAT)?`, with step 27's `MUSICCAT` tape mounted. *(Load after a restart)*
    - The pool now holds the 5 generated albums, not the saved ones, so only a working load can bring them back.
    - **Expect:** `↓ PLAY`, `Found MUSICCAT`, `Loading`, then `LOADED 2 ALBUMS`, then `PRESS A KEY`.
    - After SPACE, the list shows exactly step 22's two rows, with album 1 selected.
    - Press `S`. **Expect:** exactly step 24's lines. Select album 2 and press `S`. **Expect:** exactly step 25's lines.
    - Press `M`. *(extra check: the index and pool came back too)* **Expect:** these lines, then `DUMP FROM BYTE?`. Answer `1`, and check the first six lines match step 10's dump. Then press ENTER alone at `GENERATE HOW MANY?`.
      ```
      POOL AT pppp  INDEX AT iiii
      BYTES USED 86 FREE 9914 OF 10000
      ALBUMS 2 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
           2    49  1973    38
      ```
55. Press `R`, then type `ROCK`, with step 7's `ROCK` tape mounted. *(extra check: a short name is found again, and an empty catalogue loads)*
    - **Expect:** `Found ROCK`, `Loading`, then `LOADED 0 ALBUMS`, then `PRESS A KEY`. After SPACE, the list shows `NO ALBUMS`, with no counter.
    - `TIN` finds a name shorter than 8 characters (*Confirmed*, `5041a76`).
56. Press `Q`, then compile and run again: `C`, then `Y`. Press `A`, then type `REVOLVER` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1966` at `YEAR?`, and ENTER alone at `TRACK 1?`.
    - **Expect:** `ADDED ALBUM 1`, then `PRESS A KEY`.
57. Press `R`, then type `COLLECTION`, with step 28's `COLLECTI` tape mounted. *(Load replaces the albums in memory)*
    - **Expect:** `Found COLLECTI`, `Loading`, then `LOADED 2 ALBUMS`, then `PRESS A KEY`. The typed name is cut to 8 characters, so it matches the name it was saved under.
    - After SPACE, the list shows exactly step 22's two rows, with no `REVOLVER`.
58. Press `Q`.
    - **Expect:** `GOODBYE`, then 4T's editor `>`.

### Release build

These steps use the release build: the committed source with `POOLSIZE=14500`, translated with `T` (see "Release build" above). Load only release tapes here: the steps' own saves, `CAT002`, and the tape probe's `PROBEDAT`. Record each save to a new `.tmz` whose name doesn't start with `dev`.

R1. Make the release build as "Release build" steps 1 to 3 describe, then start it as step 4 does. *(Start-up with no albums)*
    - **Expect:** the same screen as step 2.
R2. Press `A`, and add Abbey Road exactly as in step 8.
    - **Expect:** `ADDED ALBUM 1`, then `PRESS A KEY`.
R3. Press `M`. *(Summary and index)*
    - **Expect:** these lines, then `DUMP FROM BYTE?`. Press ENTER alone at both prompts.
      ```
      POOL AT C75C  INDEX AT C5CA
      BYTES USED 48 FREE 14452 OF 14500
      ALBUMS 1 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
      ```
    - The two addresses are the same as inside 4T at `5041a76` (*Confirmed* there). **Record** them if they differ.
R4. Add The Dark Side of the Moon exactly as in step 21. Then press `W`, and ENTER alone at `FILE NAME (MUSICCAT)?`, recording to a new file. *(Save a catalogue)*
    - **Expect:** `WRITING MUSICCAT`, then `SAVED 2 ALBUMS`, then `PRESS A KEY`.
R5. Press `Q`. *(Quit)*
    - **Expect:** the screen clears and shows `GOODBYE`, then the machine resets to the monitor's `*` prompt by itself.
R6. Start the release build again. Press `M`, skip the dump, and answer `5`, so the pool holds different albums. Then press `R`, and ENTER alone at the name prompt, with step R4's tape mounted. *(Load after a restart)*
    - **Expect:** `LOADED 2 ALBUMS`, then `PRESS A KEY`. After SPACE, the list shows exactly step 22's two rows, with album 1 selected.
R7. Press `R`, then type `CAT002`, with `data\CAT002.mzf` mounted. *(extra check: a host-built tape)*
    - **Expect:** `Found CAT002`, `Loading`, then `LOADED n ALBUMS`. **Record** `n`. After SPACE, the list shows those albums with readable names, and album 1 selected.
R8. Press `R`, then type `PROBEDAT`, with the tape probe's saved `.tmz` mounted. *(A file that isn't a catalogue)*
    - **Use a `PROBEDAT` saved by the current `tapeprobe.pas`,** whose block is 15304 bytes from `C438`. If there isn't one, run the tape probe again first (see `../tapeprobe.md`), recording to a new file so that the `.tmz` holds only that record. The older `PROBEDAT`, saved when the pool was 18000 bytes, is 18804 bytes long. Loaded at `C438` it would run 3500 bytes past `FFFF`, which is the overrun "Tape layout" warns about.
    - **Expect:** `Found PROBEDAT`, `Loading`, then `BAD TAPE - CATALOGUE EMPTIED`, then `PRESS A KEY`. After SPACE, the list shows `NO ALBUMS`.
    - The probe's file fills the block from `C438` to `FFFF` exactly, without overrunning it. Its first bytes give an album count of `3938` (14648), more than 200.
R9. *(Setup for Full catalogue round trip)* Press `M`, skip the dump, and answer `200` at `GENERATE HOW MANY?`.
    - **Expect:** `CATALOGUE FULL`, then `GENERATED n`, then `PRESS A KEY`.
    - Press `M`. **Record** the `BYTES USED` and `ALBUMS` lines, then press `Q` at the index's pause and ENTER alone at both prompts.
    - Select the last album: the list shows its page. **Record** its row.
    - Press `W`, then type `FULLCAT`, with the CMT ready to record to a new file. **Expect:** `WRITING FULLCAT`, then `SAVED n ALBUMS`, with the same `n`. **Record** the name of the `.tmz` it creates.
R10. Press `Q`, and start the release build again. Add one album by hand: press `A`, then type `PET SOUNDS`, `THE BEACH BOYS`, `1966`, and ENTER alone at `TRACK 1?`. Then press `M`, skip the dump, and answer `200`, so the pool holds different bytes.
    - **Expect:** `CATALOGUE FULL`, then `GENERATED …`, then `PRESS A KEY`.
    - Press `R`, then type `FULLCAT`, with step R9's tape mounted. *(Full catalogue round trip)*
    - **Expect:** `LOADED n ALBUMS`, with step R9's `n`.
    - Press `M`. **Expect:** the same `BYTES USED` and `ALBUMS` lines as recorded in step R9. Press `Q` at the index's pause and ENTER alone at both prompts.
    - Select the last album. **Expect:** the same row as recorded in step R9.
R11. Press `Q`.
    - **Expect:** `GOODBYE`, then the machine resets to the monitor's `*` prompt.
R12. Tell Claude the name of step R9's `FULLCAT` `.tmz`, and the `BYTES USED` figure. *(extra check: the save holds only the used pool)*
    - A one-off host check reads its header. **Expect:** the size is 804 + `BYTES USED`, and the load address is `C438`. The file stays in the emulator folder, not the repo.

### If it goes wrong

Any of these is a result in itself. Record what you saw, reset the emulator if needed, and report it:

- **The load never finds the file.** Note what is on screen. How `TIN` behaves when no record has the name is **unverified**. Try SHIFT+BREAK before resetting, and record whether the program carries on, ends, or hangs. Under `(*$C-*)` 4T doesn't take SHIFT+BREAK itself; what it does during a `TIN` is **unverified**.
- **A hang or crash during a load.** Note which file it was, and which build. Only files saved by `W`, the probe's `PROBEDAT` (release build only) and `albums2mzf`'s tapes (release build only) should ever be loaded (see "Tape layout" and "Two builds" above).
- **A page or the list scrolls, or a bar is missing.** Take a screenshot. The bottom-right cell must never be written (see "Screen output" in `pascal/CLAUDE.md`).

## Loading a built tape

These steps check that a tape built on the host by `tools.albums2mzf` (see `albums.md`) loads with `R`. Each step names the scenario of the `album-tape-builder` spec's "Built tape loads in the catalogue" requirement that it checks. They can run on their own, **in the release build** (`albums2mzf`'s tapes are built for the 14500-byte pool), started as in "Release build" step 4.

Both steps passed at `1dd375e` (*Confirmed*), with the old command prompt. The only glyphs that differ from the host's are `^` (shows as `↑`) and `_` (shows as `←`), and the apostrophe, which shows slanted. See the safe characters in `albums.md`.

1. On the host, from the repo root, build the sample and the character set album, and copy both to the emulator folder:
   ```
   python3 -m tools.albums2mzf pascal/catalogue/albums/sample.albums --copy-to <emulator folder>
   python3 -m tools.albums2mzf pascal/catalogue/albums/charset.albums --name CHARSET --copy-to <emulator folder>
   ```
   - **Expect:** each prints its four-line report, then `wrote …/MUSICCAT.mzf` and `wrote …/CHARSET.mzf`.
2. In the catalogue, with `MUSICCAT.mzf` mounted as the tape for playback, press `R`, then ENTER alone at `FILE NAME (MUSICCAT)?`. *(Load the sample)*
   - **Expect:** `↓ PLAY`, `Found MUSICCAT`, `Loading`, then `LOADED 2 ALBUMS`, then `PRESS A KEY`.
   - After SPACE, the list shows exactly step 22's two rows:
     ```
     >  1 1969 ABBEY ROAD       THE BEATLES
        2 1973 THE DARK SIDE OF PINK FLOYD
     ```
   - Press `S`. **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `PRESS A KEY`.
   - **Record** whether it loaded. A failure would point at the name padding or the `.mzf` format (see "If the load fails" below).
3. With `CHARSET.mzf` mounted, press `R`, then type `CHARSET`. *(Character set album)*
   - **Expect:** `Found CHARSET`, `Loading`, then `LOADED 1 ALBUMS`, then `PRESS A KEY`.
   - Press SPACE, then `S`. **Expect:** `CHARSET TEST (2026)`, `MZ700`, then the two tracks:
     ```
      1 !"#$%&'()*+,-./0123456789:;<=>?
      2 @ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_
     ```
   - **Record** every character that shows as a different glyph from the one above, with its position. Take a screenshot if that's easier. The safe set in `albums.md` is updated from it.

**If the load fails,** record what you saw:

- **`Found` never appears.** The name padding is the first suspect: `TIN` may not match a name padded with `0D` where 4T writes `00` bytes. Try SHIFT+BREAK before resetting, as in "If it goes wrong" above.
- **A hang, with nothing after `↓ PLAY`.** mz800emu may not serve an `.mzf` to `TIN`. Note what the CMT shows.
- **`BAD TAPE - CATALOGUE EMPTIED`.** The file loaded but failed the catalogue's checks, which points at the builder's body layout. Keep the `.mzf` for a host-side comparison.
