# catalogue

A small music catalogue held in memory. Each album has a name, an artist, a year and up to 40 tracks, and the catalogue holds up to 200 albums. The text is packed into one 14500-byte pool, each field stored as a length byte followed by only the characters typed, so how many albums fit depends on how much text they hold.

You drive it from a full-screen album list. Row 0 shows `A ADD  S SHOW  M MEMORY` and, at the right, the counter `n OF m`: the selected album and the album count, each right-justified in 3 columns. Rows 1 to 23 show 23 albums a page: number, year, name and artist, with `>` in column 0 on the selected album. Row 24 shows `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`. Keys act at once, with no ENTER:

| Key | Does |
|---|---|
| cursor up, cursor down | Select the previous or next album. Moving off the page's top or bottom row shows the previous or next page. |
| `A` | Add an album: asks `NAME?`, `ARTIST?`, `YEAR?`, then `TRACK 1?`, `TRACK 2?` … until an empty line. The new album is selected. |
| `S` or ENTER | Show the selected album in a popup over the list (see below) |
| `M` | Memory dump: where the pool and index sit and how full they are, the album index, a hex dump of the pool from a chosen byte, and a generator of random test albums |
| `W` | Save to tape in the tape popup (see below): asks `FILE NAME (MUSICCAT)?`, then saves every album under that name |
| `R` | Load from tape in the tape popup: asks for the name the same way, then replaces every album in memory with the ones on tape, without asking. Album 1 is selected. |
| `H` | Help |
| `Q` | Quit. Albums not saved with `W` are lost. |

Other keys are ignored. `A`, `M` and `H` clear the screen and run "in line mode", as the whole program used to: you type each answer and press ENTER. Each ends with `PRESS A KEY`, and a key brings back the list.

- **Don't use the cursor keys at a line-mode prompt,** nor at the tape popup's name prompt. They move the cursor around the screen, typing lands wherever it is, and what `READLN` then reads isn't understood (`screenprobe` 6B, see `pascal/CLAUDE.md`).
- Type commands and text in **uppercase**. Lowercase letters are ignored on the list.
- Names, artists and track titles hold up to 32 characters, and longer text is cut. The list cuts them further to fit one row, a 16-character name and a 13-character artist; the popup shows all 32.
- An empty line at `NAME?`, `ARTIST?` or `YEAR?` cancels the add.
- The program is compiled with `(*$C-*)`, so SHIFT+BREAK doesn't pause it.

### The album popup

The popup covers rows 1 to 23 with a frame of `+`, `-` and `!`, and keeps row 0's bar and counter. Inside are the album's name, artist and year, each on its own row and in full, then `TRACKS f-l OF n` (or `NO TRACKS`), then up to 17 tracks. Row 24 shows `</> ALBUM  UP/DOWN TRACKS  ENTER CLOSE`.

| Key | Does |
|---|---|
| cursor left, cursor right | Show the previous or next album. The selection and the counter follow, and the tracks start again at track 1. |
| cursor up, cursor down | Scroll the tracks by one, when there are more than 17 |
| ENTER or SHIFT+BREAK | Close the popup. The list comes back with the album last shown selected. |

Other keys, including the command letters and `Q`, are ignored while the popup is open. Each redraw takes a moment, and keys pressed during it are lost.

### The tape popup

`W` and `R` open a popup once the key is released. It has the album popup's frame on rows 1 to 23, keeps row 0, and blanks row 24. Row 2 shows `SAVE TO TAPE` or `LOAD FROM TAPE`, and row 4 asks `FILE NAME (MUSICCAT)?`. During the transfer, 4T's own tape messages appear from row 6. Afterwards the inside is redrawn without them: row 4 shows `FILE NAME ` and the name used, row 6 the result (`SAVED n ALBUMS`, `LOADED n ALBUMS` or `BAD TAPE - CATALOGUE EMPTIED`), and row 24 `PRESS A KEY`. Any key closes it. There's no way to cancel at the name prompt.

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
- **The development build** is the same source with a smaller `POOLSIZE`, compiled and run inside 4T. It's used for the manual test's steps with few albums. Its pool is set from the End Address of the first compile (see "The development build" below): it was 10000 bytes at `a01e127`, and 3000 at the album popup (`689b2d6`). Each name the source adds uses about 14 bytes of symbol table and so lowers it further (see `pascal/CLAUDE.md`). The dev steps need at least **500**, since the tape popup moved the steps that generate albums to the release build. The pool, index and `ALBUMCOUNT` sit higher in memory than in the release build: the pool at `10000H` − `POOLSIZE`, and the lowest global 843 bytes below it.

**Never load a tape from one build into the other.** The block starts at `ADDR(ALBUMCOUNT)`, which moves with `POOLSIZE`. A release tape whose pool holds more bytes than the development `POOLSIZE` would load past `FFFF`. Save development tapes as `DEVCAT`, or, in the manual test, under the names its steps give, to new `.tmz` files whose names start with `dev`. Mount only release tapes in the release build.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode). Press ENTER at the loader's first two questions, and **answer `5100` at the third, the symbol table size.** 4800 was enough at `689b2d6`, where 3600, 3900 and 4500 stopped the compile with `No Table Space`. The tape popup adds 25 names, about 360 bytes at 14 bytes each, so 5100 is an estimate, not yet tried. The bigger table moves the text start from `62B0` to `6AF6` (see `pascal/CLAUDE.md`). If the compile gives `No Table Space`, reload 4T and answer 300 more, and **record** the size that worked. Then get to the editor's `>` prompt and use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas --copy-to <emulator folder>
   ```
   This writes `pascal/catalogue/build/CATALOGUE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `CATALOGUE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,CATALOGUE`.
4. `L1,32767`.
   - **Expect:** 820 lines, numbered 1 to 820, starting `PROGRAM MUSIC;` and ending `END.`. The listing pauses every 24 lines; press a key to continue.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `catalogue.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 820 lines, numbered 10 to 8200.

### The development build

The source as loaded is the release build. For the development build, replace the `POOLSIZE` line before compiling. **Do this again after every reload of 4T or `G`:** the edit lives only in 4T's text. Without it, the run stops with `Out of RAM at PC=CD61` (*Confirmed*), because the 14500-byte pool no longer fits inside 4T.

1. Compile the source as loaded first (`C` + ENTER), and **record** the `End Address`. Don't run it: answer anything but `Y` at `Run?`.
2. Work out `POOLSIZE`. The lowest global sits at `10000H` − `POOLSIZE` − 843, and it must be at least 1537 bytes above the End Address, as before the list screen. So `POOLSIZE` may be at most 63156 − the End Address, in decimal. Use the largest multiple of 500 that fits. At `689b2d6` the End Address was `E95C` (59740), which allows 3416, so 3000.
   - The `POOLSIZE` line changes the End Address only by its length: `3000` is one character shorter than `14500`, and the End Address became `E95B`. That never changes the answer, so one compile is enough.
   - If that's below 500, stop and tell Claude: the dev steps don't fit, and the manual test runs in the release build only.
3. At the editor's `>`, type `7   POOLSIZE=nnnn;` + ENTER with that value (after the paste route, `70   POOLSIZE=nnnn;`). Typing a line number and text replaces that line.
4. `L7,7` (or `L70,70`).
   - **Expect:** that one line, `POOLSIZE=nnnn;`. Line 2 is `(*$C-*)`, so `POOLSIZE` is line 7.
   - **Record** the value. The dev steps below write it as `p`.
5. If a run stops with `Out of RAM at PC=…`, lower `POOLSIZE` by 500 and compile again.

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

**Last run** at `689b2d6`, the album popup. The owner chose a shortened run: 2, 4, 5, 8, 21, 22 to 34, 47 to 49 (with the 40-track album skipped, so the long album was album 3), and 52 to 56. Three extra checks on generated album 5 stood in for steps 44 to 46: a held cursor down scrolled one track, scrolling stopped at `TRACKS 20-36 OF 36`, and a held cursor right moved one album. All passed except step 33 (see there). Not run, so **untested** at `689b2d6`: steps 6, 9 to 20, 35 to 46 (the extra checks stood in for 44 to 46 only), 50, 51 and 57 to 62, and every release step. That leaves Long track list pages, Scroll up and the top of Stop at the ends in the track list, both Paging scenarios, Held key at the end of a command, Close on another page and the tape steps unexercised. The list is in issue #63. At step 53, the editor's `R` hung the machine instead of rerunning; use `C` then `Y` as written.

Run the steps in order: later steps rely on the albums added earlier. Each step names the spec scenario it checks, or is labelled *(extra check)* when it checks a design claim or that data reads back correctly. Where two requirements have a scenario of the same name, the step names the requirement too.

- **Steps 1 to 62 use the development build,** with the pool `p` set in "The development build". They hold at most 349 bytes of albums, added by hand. The release steps after them use the release build, where the pool is always 14500, so its generator figures are fixed.
- **Every line-mode command and the tape popup end with `PRESS A KEY`.** Unless a step says otherwise, press SPACE there to get back to the list.
- **"Select album n"** means press cursor up or down until the `>` is on album n, as the counter shows.
- Answer each line-mode prompt by typing and pressing ENTER. Commands on the list and in the popup are single keys, with no ENTER.
- **SHIFT+BREAK** is PC SHIFT+ESC in mz800emu.
- **Popup rows and columns** count from 0, as on the list. Text inside the frame starts in column 2.

### Compile and start

1. Load the development build (see "Getting it into 4T" and "The development build"), then `C` + ENTER to compile.
   - **Expect:** the compile listing, no `*ERROR*`, `End Address: …`, then `Run?`
   - **Record** the `End Address`, and the symbol table size that worked. They go into the memory map in `pascal/CLAUDE.md`, which tracks how much room is left.
   - If `Y` at `Run?` then gives `Out of RAM at PC=…`, follow "The development build" step 5.
2. Press `Y`. *(Start-up with no albums)*
   - **Expect:** the screen clears. Row 0 shows `A ADD  S SHOW  M MEMORY`, with no counter. Row 1 shows `NO ALBUMS`. Row 24 shows `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`, and the screen doesn't scroll.

### The empty list

3. Press `X`, then `L`, then cursor right, then cursor up and cursor down. *(Moving the selection: Other keys are ignored)*
   - **Expect:** nothing changes.
4. Press `S`, then ENTER. *(Show with no albums)*
   - **Expect:** nothing changes: no popup, the screen isn't cleared, and no `PRESS A KEY` appears.
5. Press `H`. *(Help lists the commands; Help and back)*
   - **Expect:** the screen clears, then these eight lines, then `PRESS A KEY`, and the help stays on screen:
     ```
     UP/DOWN  SELECT AN ALBUM
     A  ADD AN ALBUM
     S/ENTER  SHOW THE SELECTED ALBUM
     M  MEMORY DUMP
     W  SAVE TO TAPE
     R  LOAD FROM TAPE
     H  HELP
     Q  QUIT (UNSAVED ALBUMS ARE LOST)
     ```
   - Press SPACE. **Expect:** the list again, as in step 2.
6. Press `H`, and at `PRESS A KEY` hold `H` down for about a second, then let go. *(Held key at the end of a command)*
   - **Expect:** the list appears once, and the help doesn't come back.
7. Press and release `W`. *(Save popup)*
   - **Expect:** row 0 unchanged, rows 1 and 23 the frame's `+` and `-` edges, `!` in columns 0 and 39 of rows 2 to 22, `SAVE TO TAPE` on row 2 from column 2, `FILE NAME (MUSICCAT)?` on row 4 with the cursor after it, and row 24 blank. Nothing scrolls.
   - **Record** roughly how long the popup takes to draw. The design estimated 0.7 seconds.
   - Type `ROCK`. Before pressing ENTER, get the emulator's tape (CMT) ready to record to a **new** file, named starting with `dev`. mz800emu adds a save to the end of a `.tmz` that's already mounted, and a later load would find any older copy first. *(Name typed; Save an empty catalogue)*
   - **Expect:** `WRITING ROCK` from column 0 of row 6. `↓ RECORD.PLAY` may come first, and the CMT answers it. It didn't appear at `a01e127`. That it depends on the CMT's state is inferred (see "Screen output" in `pascal/CLAUDE.md`). **Record** which rows the messages used, and whether anything scrolled.
   - A name shorter than 8 characters shows as `WRITING ROCK`, with nothing after it (*Confirmed*, `5041a76`). If anything else appears after `ROCK`, record it as a failure.
   - Then *(Frame repaired after the transfer)* **Expect:** the messages are gone, `!` is back in columns 0 and 39 of rows 2 to 22, row 2 still shows `SAVE TO TAPE`, row 4 shows `FILE NAME ROCK`, row 6 shows `SAVED 0 ALBUMS`, rows 3, 5 and 7 to 22 are blank inside the frame, and row 24 shows `PRESS A KEY`.
   - **Record** roughly how long that redraw takes. The design estimated 0.7 seconds.
   - **Record** the name of the `.tmz` the save created. A later step loads it.
   - Hold SPACE down for about a second, then let go. *(Close the tape popup)* **Expect:** the list once, showing `NO ALBUMS`, and no command runs.

### Adding albums

8. Press `A`, then type `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then ENTER alone at `TRACK 3?`. *(Add an album with tracks; First album after the first add)*
   - **Expect:** the prompts start at the top of a cleared screen, then `ADDED ALBUM 1`, then `PRESS A KEY`.
   - Press SPACE. **Expect:** row 1 shows `>  1 1969 ABBEY ROAD       THE BEATLES`, and the counter shows `1 OF 1`, each number right-justified in 3 columns (`  1 OF   1`).

### Memory dump

`M` shows a summary and the album index, then asks `DUMP FROM BYTE?` and `GENERATE HOW MANY?`, then `PRESS A KEY`. There is now exactly one album, Abbey Road, which takes 48 bytes. Below, `pppp` stands for the pool's address from the `POOL AT` line, and `iiii` for the index's. Each dump line's address is 8 more than the line before.

9. Press `M`. *(extra check: the summary in the development build. Summary and index itself is checked in the release build, step R3.)*
    - **Expect:** these lines, then `DUMP FROM BYTE?`, with `p` − 48 and `p` worked out:
      ```
      POOL AT pppp  INDEX AT iiii
      BYTES USED 48 FREE p-48 OF p
      ALBUMS 1 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
      ```
    - `POOL AT` should be `10000H` − `p`, and `INDEX AT` 402 (`192H`) lower, worked out from the declaration order. For `p` = 3000, that's `F448` and `F2B6`. **Record** both.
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

### The list

There are now exactly two albums.

22. Press cursor up. *(List with albums)*
    - **Expect:** exactly these rows, and the counter shows `1 OF 2`:
      ```
      >  1 1969 ABBEY ROAD       THE BEATLES
         2 1973 THE DARK SIDE OF PINK FLOYD
      ```
    - Press `H`, then SPACE at `PRESS A KEY`. *(Help and back)* **Expect:** the list comes back with album 1 still selected, `1 OF 2`.
23. Press cursor up again. *(Moving the selection: Stop at the ends)*
    - **Expect:** nothing changes.

### The album popup

24. Press `S`. *(Show an album's tracks)*
    - **Expect:** row 0 is unchanged, with the counter still `1 OF 2`. The rest of the screen is exactly this, every row 40 characters wide, except row 24, which leaves column 39 empty:
      ```
      +--------------------------------------+
      ! ABBEY ROAD                           !
      ! THE BEATLES                          !
      ! 1969                                 !
      ! TRACKS 1-2 OF 2                      !
      !  1 COME TOGETHER                     !
      !  2 SOMETHING                         !
      !                                      !
      ```
      … and so on, blank inside the frame, down to row 22, then:
      ```
      +--------------------------------------+
      </> ALBUM  UP/DOWN TRACKS  ENTER CLOSE
      ```
    - **The screen doesn't scroll:** row 0's bar is still at the top. Writing row 23's last `+` moves the cursor to row 24, which is inferred not to scroll the screen. If it does, take a screenshot and record it as a failure.
    - **Record** roughly how long the popup takes to draw.
25. Press `X`, `S`, `A`, `M`, then `Q`. *(Closing the popup: Other keys are ignored)*
    - **Expect:** nothing changes, and the program keeps running.
26. Press cursor down, then cursor up. *(Short track list doesn't scroll)*
    - **Expect:** nothing changes.
27. Press cursor left. *(Browsing albums in the popup: Stop at the ends)*
    - **Expect:** nothing changes.
28. Press cursor right. *(Next album; Show an album with no tracks)*
    - **Expect:** row 2 shows `THE DARK SIDE OF THE MOON`, row 3 `PINK FLOYD`, row 4 `1973`, row 5 `NO TRACKS`, and rows 6 to 22 are blank inside the frame. The counter shows `2 OF 2`. The frame and row 24 don't change.
    - **Record** roughly how long the redraw takes.
29. Press cursor right again. *(Browsing albums in the popup: Stop at the ends)*
    - **Expect:** nothing changes.
30. Press ENTER. *(Close with ENTER)*
    - **Expect:** the list, with album 2 selected, the counter `2 OF 2`, and row 24 `TAPE: W SAVE  R LOAD    H HELP  Q QUIT`.
31. Press ENTER. *(ENTER opens the popup)*
    - **Expect:** the popup, showing album 2 as in step 28.
    - Press cursor left. *(Previous album)* **Expect:** album 1, as in step 24, and the counter `1 OF 2`.
32. Press SHIFT+BREAK. *(Close with SHIFT+BREAK)*
    - **Expect:** the list, with album 1 selected.
33. Hold ENTER down for about a second, then let go. *(Opening the popup: Held key opens once)*
    - **Expect:** the popup opens, showing album 1, and stays open.
    - **Known failure** at `689b2d6`: with `S` or ENTER held, the popup opens on the press and closes again on the release. Every other held key works. Deferred by the owner as a future investigation.
    - Hold ENTER down again for about a second, then let go. *(Held key closes once)* **Expect:** the list, and the popup doesn't open again.
34. Press cursor down twice. *(Moving the selection: Stop at the ends)*
    - **Expect:** the first press selects album 2, the last one. The second changes nothing.

### Saving to tape

There are still exactly two albums. For each save, get the CMT ready to record before pressing ENTER at the name prompt, as in step 7, and **record** the name of the `.tmz` it creates. Steps 35 and 36 can share one file, because their names differ: `TIN` skips a record whose name doesn't match (*Confirmed*).

35. Hold `W` down for about a second, then let go. *(Tape popup: Held key opens once)*
    - **Expect:** the save popup opens once, and no `W` appears after `FILE NAME (MUSICCAT)?`.
    - Press ENTER alone. *(Default name; Save a catalogue)* **Expect:** `WRITING MUSICCAT` from row 6, perhaps after `↓ RECORD.PLAY` as in step 7. Then row 4 shows `FILE NAME MUSICCAT`, row 6 `SAVED 2 ALBUMS` and row 24 `PRESS A KEY`.
    - Press SPACE. *(Save keeps the selection)* **Expect:** the list shows the same two albums as in step 22, with album 2 still selected and the counter `2 OF 2`: saving left the albums and the selection unchanged.
36. Press `W`, then type `COLLECTION` at `FILE NAME (MUSICCAT)?`. *(Long name is cut)*
    - **Expect:** `WRITING COLLECTI` from row 6, perhaps after `↓ RECORD.PLAY` as in step 7. Then row 4 shows `FILE NAME COLLECTI`, row 6 `SAVED 2 ALBUMS` and row 24 `PRESS A KEY`.

### Track limit, moving and scrolling

37. Press `A`, type `FORTY` at `NAME?`, `TEST` at `ARTIST?`, `2000` at `YEAR?`, then `T1`, `T2` … `T40` at `TRACK 1?` to `TRACK 40?`. *(Last track ends entry)*
    - **Expect:** after `T40`, `ALBUM FULL`, then `ADDED ALBUM 3`, then `PRESS A KEY`, with no `TRACK 41?`.
38. Select album 1, then press cursor down once. *(Move down within a page)*
    - **Expect:** the `>` moves from row 1 to row 2, and the counter shows `2 OF 3`. That's two spaces, `2 OF`, three spaces and `3`: `  2 OF   3`, in columns 30 to 39. Nothing else on the screen changes, and the move looks instant.
39. Select album 1, then hold cursor down for about a second, then let go. *(Moving the selection: Held key moves one album)*
    - **Expect:** album 2 is selected, not album 3.
40. Select album 3 and press `S`. *(Long track list pages)*
    - **Expect:** row 2 `FORTY`, row 3 `TEST`, row 4 `2000`, row 5 `TRACKS 1-17 OF 40`, and rows 6 to 22 ` 1 T1` to `17 T17`. No `-- SPACE FOR MORE --`.
41. Press cursor up. *(Scrolling the track list: Stop at the ends)*
    - **Expect:** nothing changes.
42. Press cursor down. *(Scroll down)*
    - **Expect:** row 5 `TRACKS 2-18 OF 40`, and rows 6 to 22 ` 2 T2` to `18 T18`. Rows 2 to 4 don't change.
    - **Record** roughly how long the scroll takes.
43. Press cursor up. *(Scroll up)*
    - **Expect:** row 5 `TRACKS 1-17 OF 40`, and rows 6 to 22 ` 1 T1` to `17 T17`.
44. Hold cursor down for about a second, then let go. *(Held key scrolls one track)*
    - **Expect:** row 5 `TRACKS 2-18 OF 40`.
45. Press cursor down 22 more times, then once more. *(Scrolling the track list: Stop at the ends)*
    - **Expect:** after the 22 presses, row 5 `TRACKS 24-40 OF 40`, and rows 6 to 22 `24 T24` to `40 T40`. The last press changes nothing.
46. Press ENTER. Select album 1 and press `S`. Hold cursor right for about a second, then let go. *(Browsing albums in the popup: Held key moves one album)*
    - **Expect:** the popup shows album 2, not album 3, and the counter `2 OF 3`. Press ENTER.

### Long text

47. Press `A`, type `THE RISE AND FALL OF ZIGGY STARDUST` at `NAME?`, `ORCHESTRAL MANOEUVRES IN THE DARK` at `ARTIST?`, `1972` at `YEAR?`, the 32-character title `ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEF` at `TRACK 1?`, then ENTER alone at `TRACK 2?`. Text longer than the screen line wraps as you type; that's expected.
    - **Expect:** `ADDED ALBUM 4`, then `PRESS A KEY`.
48. Press SPACE. *(Long artist is cut in the list)*
    - **Expect:** row 4 shows `>  4 1972 THE RISE AND FAL ORCHESTRAL MA`, all 40 columns, and row 5 is empty: the full row didn't push anything down.
49. Press `S`. *(Long name is shortened; Long artist is shortened; Full-length text)*
    - **Expect:** row 2 `THE RISE AND FALL OF ZIGGY STARD`, ending in column 33. Row 3 `ORCHESTRAL MANOEUVRES IN THE DAR`, also ending in column 33. Row 4 `1972`, row 5 `TRACKS 1-1 OF 1`, and row 6 ` 1 ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEF`, ending in column 36. The frame's side is still in column 39 on every row.
    - Press ENTER.

### Paging in `M`

The pool now holds 349 bytes: 48 + 38 + 163 + 100 for the four albums.

50. Press `M`, then answer `1` at `DUMP FROM BYTE?`. *(Paging: Next page on SPACE)*
    - **Expect:** 22 dump lines, from the `POOL AT` address to that address plus `A8`, then `-- SPACE FOR MORE --`.
    - Press SPACE once. **Expect:** 22 more lines, from plus `B0` to plus `158`. The last holds 5 bytes. Then `GENERATE HOW MANY?` with no further pause: press ENTER alone.
51. Press `M`, answer `1`, and at the `-- SPACE FOR MORE --` press `Q`. *(Paging: Stop on another key)*
    - **Expect:** the dump stops, and `GENERATE HOW MANY?` appears straight away. Press ENTER alone. The program keeps running.

### Quit

52. Press `Q`. *(Quit returns to 4T)*
    - **Expect:** the screen clears and shows `GOODBYE` on its top line, then 4T's editor `>`. If `Run?` appears first, press any key other than `Y` to get to the editor.

### Restart

53. Compile and run again: `C`, then `Y`. Press `M`.
    - **Expect:** `BYTES USED 0 FREE p OF p` and `ALBUMS 0 OF 200`, no index lines, then `DUMP FROM BYTE?`. Press ENTER alone at both prompts.

Steps 54 to 57, which generated albums, moved to the release build as steps G1 to G4: the development pool is too small for them since the tape popup. The numbers are kept so that earlier results still match.

### Loading from tape

These steps load the development tapes saved in steps 7, 35 and 36. For each load, mount the named `.tmz` for playback before pressing ENTER at the name prompt. `TIN` shows `↓ PLAY`, which the CMT answers, then `Found` and the name, a blank row, then `Loading`, the last two in lowercase, as in the tape probe. In the popup they start on row 6.

58. Press and release `R`. *(Load popup)*
    - **Expect:** the same popup as in step 7, with row 2 showing `LOAD FROM TAPE`.
    - Press ENTER alone at `FILE NAME (MUSICCAT)?`, with step 35's `MUSICCAT` tape mounted. *(Tape messages inside the popup; extra check: a load in the development build)*
    - The catalogue is empty after step 53's restart, so a load that did nothing would leave `NO ALBUMS`.
    - **Expect:** during the load, `↓ PLAY`, `Found MUSICCAT`, a blank row and `Loading` on rows 6 to 9 from column 0, and the screen doesn't scroll. **Record** the rows they used.
    - Then row 4 shows `FILE NAME MUSICCAT`, row 6 `LOADED 2 ALBUMS` and row 24 `PRESS A KEY`, with the frame whole again.
    - After SPACE, the list shows exactly step 22's two rows, with album 1 selected.
    - Press `S`. **Expect:** exactly step 24's popup. Press cursor right. **Expect:** exactly step 28's. Press ENTER.
    - Press `M`. *(extra check: the index and pool came back too)* **Expect:** these lines, then `DUMP FROM BYTE?`. Answer `1`, and check the first six lines match step 10's dump. Then press ENTER alone at `GENERATE HOW MANY?`.
      ```
      POOL AT pppp  INDEX AT iiii
      BYTES USED 86 FREE p-86 OF p
      ALBUMS 2 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
           2    49  1973    38
      ```
59. Press `R`, then type `ROCK`, with step 7's `ROCK` tape mounted. *(extra check: a short name is found again, and an empty catalogue loads)*
    - **Expect:** `Found ROCK` and `Loading` in the popup, then row 4 `FILE NAME ROCK`, row 6 `LOADED 0 ALBUMS` and row 24 `PRESS A KEY`. After SPACE, the list shows `NO ALBUMS`, with no counter.
    - `TIN` finds a name shorter than 8 characters (*Confirmed*, `5041a76`).
60. Press `Q`, then compile and run again: `C`, then `Y`. Press `A`, then type `REVOLVER` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1966` at `YEAR?`, and ENTER alone at `TRACK 1?`.
    - **Expect:** `ADDED ALBUM 1`, then `PRESS A KEY`.
61. Press `R`, then type `COLLECTION`, with step 36's `COLLECTI` tape mounted. *(Load replaces the albums in memory)*
    - **Expect:** `Found COLLECTI` and `Loading` in the popup, then row 4 `FILE NAME COLLECTI`, row 6 `LOADED 2 ALBUMS` and row 24 `PRESS A KEY`. The typed name is cut to 8 characters, so it matches the name it was saved under.
    - After SPACE, the list shows exactly step 22's two rows, with no `REVOLVER`.
62. Press `Q`.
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
    - The two addresses are the same as at `a01e127` (*Confirmed* there). **Record** them if they differ.
R4. Add The Dark Side of the Moon exactly as in step 21. Then press `W`, and ENTER alone at `FILE NAME (MUSICCAT)?`, recording to a new file. *(Save a catalogue)*
    - **Expect:** the save popup, `WRITING MUSICCAT` from row 6, then row 6 `SAVED 2 ALBUMS` and row 24 `PRESS A KEY`.
R5. Press `Q`. *(Quit)*
    - **Expect:** the screen clears and shows `GOODBYE`, then the machine resets to the monitor's `*` prompt by itself.
#### Generating into an empty catalogue

The generator starts from the same seed every time the program runs, so the generated albums are the same on every run. The figures below were worked out on the host with a model of the generator, and they don't depend on `POOLSIZE` as long as the albums fit. Any change to `NEXTRANDOM`, `RANDOMSEED`, the generator's ranges or the order it draws numbers in means working them out again. These steps were steps 53 to 57 of the development build until the tape popup.

G1. Start the release build again. Press `M`.
    - **Expect:** `BYTES USED 0 FREE 14500 OF 14500` and `ALBUMS 0 OF 200`, no index lines, then `DUMP FROM BYTE?`. Press ENTER alone.
    - Answer `5` at `GENERATE HOW MANY?`. *(Generate albums)*
    - **Expect:** `GENERATED 5`, then `PRESS A KEY`. They take 1761 bytes.
    - After SPACE, the list shows 5 albums, each with a year from 1950 to 2025, with album 1 selected:
      ```
      >  1 2008 MSN              ZWZXTGDKAFQXB
         2 1957 LXQIHYHNVYGO     CECQOIBTYZJPG
         3 2013 LWLJRJZNMQZKJ    RKZVUTWQFKHUA
         4 1970 HKOFEMILQWMIQCCZ URXYMUWUCFCOK
         5 1973 E                RYOIWMSM
      ```
G2. Press `S`, then cursor right four times, looking at each album. *(Random content)*
    - **Expect:** each name and artist is 1 to 32 letters from `A` to `Z`, not meant to be readable, and each track title 1 to 32 letters. Row 5 shows, for albums 1 to 5: `TRACKS 1-14 OF 14`, `NO TRACKS`, `TRACKS 1-17 OF 32`, `TRACKS 1-10 OF 10` and `TRACKS 1-17 OF 36`.
    - Album 1's artist shows in full as `ZWZXTGDKAFQXBFJSYGIBDPHVF`, where the list cut it to 13.
G3. Press cursor left twice, to album 3, then cursor down 4 times. Then press cursor right. *(Next album starts at track 1)*
    - **Expect:** after the 4 presses, row 5 shows `TRACKS 5-21 OF 32`. After cursor right, album 4, with row 5 `TRACKS 1-10 OF 10` and tracks 1 to 10 on rows 6 to 15.
    - Press ENTER. **Expect:** the list, with album 4 selected.
G4. Press `M`, then answer `1` at `DUMP FROM BYTE?`. *(Random content)*
    - **Expect:** the first byte is album 1's name length, `03`, followed by `MSN`, then the artist's length and letters, then the track count `0E` (14). Lengths from 32 show as characters, as step 10 describes. At the dump's first `-- SPACE FOR MORE --`, press `Q`, then ENTER alone at `GENERATE HOW MANY?`.

#### Loading

R6. Press `R`, and ENTER alone at the name prompt, with step R4's tape mounted. The pool holds G1's 5 generated albums, not the saved ones, so only a working load can bring them back. *(Load after a restart)*
    - **Expect:** row 6 `LOADED 2 ALBUMS` and row 24 `PRESS A KEY`. After SPACE, the list shows exactly step 22's two rows, with album 1 selected.
R7. Press `R`, then type `CAT002`, with `data\CAT002.mzf` mounted. *(extra check: a host-built tape)*
    - **Expect:** `Found CAT002` and `Loading` in the popup, then row 6 `LOADED n ALBUMS`. **Record** `n`. After SPACE, the list shows those albums with readable names, and album 1 selected.
R8. Press `R`, then type `PROBEDAT`, with the tape probe's saved `.tmz` mounted. *(A file that isn't a catalogue)*
    - **Use a `PROBEDAT` saved by the current `tapeprobe.pas`,** whose block is 15304 bytes from `C438`. If there isn't one, run the tape probe again first (see `../tapeprobe.md`), recording to a new file so that the `.tmz` holds only that record. The older `PROBEDAT`, saved when the pool was 18000 bytes, is 18804 bytes long. Loaded at `C438` it would run 3500 bytes past `FFFF`, which is the overrun "Tape layout" warns about.
    - **Expect:** `Found PROBEDAT` and `Loading` in the popup, then row 6 `BAD TAPE - CATALOGUE EMPTIED` and row 24 `PRESS A KEY`. After SPACE, the list shows `NO ALBUMS`.
    - The probe's file fills the block from `C438` to `FFFF` exactly, without overrunning it. Its first bytes give an album count of `3938` (14648), more than 200.

#### Pages and a full pool

These steps start from a fresh run, so the generator starts from its seed. The figures were worked out on the host with the generator model, for the 14500-byte pool. The full catalogue they reach, 37 albums and 14257 bytes, matches `FULLCAT` at `5041a76`.

R9. Press `Q`, and start the release build again. Press `M`, skip the dump, and answer `18` at `GENERATE HOW MANY?`.
    - **Expect:** `GENERATED 18`, then `PRESS A KEY`. After SPACE, the list shows 18 albums, with album 1 selected, starting with the five rows of step 54.
R10. Press `M`. *(Paging: Exactly one page has no pause)*
    - **Expect:** 22 lines: the summary, with `BYTES USED 7843 FREE 6657 OF 14500` and `ALBUMS 18 OF 200`, the index heading and 18 index lines. Then `DUMP FROM BYTE?`, with no `-- SPACE FOR MORE --`.
    - Skip the dump, and answer `200` at `GENERATE HOW MANY?`. *(Generate until full)* **Expect:** `CATALOGUE FULL`, then `GENERATED 19`, then `PRESS A KEY`. There are now 37 albums, and the album that didn't fit left nothing behind (checked in step R15).
R11. Press SPACE. *(The screen never scrolls)*
    - **Expect:** a full page, albums 1 to 23 on rows 1 to 23. Row 0's bar is still at the top and row 24's bar at the bottom, and the counter shows `1 OF 37`. Row 23 is `23 2007 W                WFIJ`.
R12. Press `M`. The summary and the 37-album index don't fit one page, so the index pauses with `-- SPACE FOR MORE --`. Press `Q`. *(Skip a long index)*
    - **Expect:** the index stops, and `DUMP FROM BYTE?` appears straight away.
    - Answer `1`. The pool holds 14257 bytes, so the dump runs to many pages. At its first `-- SPACE FOR MORE --`, hold SPACE down for about a second, then let go. *(Held SPACE turns one page)*
    - **Expect:** the first page is 22 dump lines, from `C75C` to `C804`. Holding SPACE shows only the next page, from `C80C` to `C8B4`, then `-- SPACE FOR MORE --` again.
    - A held key reads continuously, so the page turns only when SPACE is released (*Confirmed*, see `pascal/CLAUDE.md`). If more than one page goes by, record it as a failure.
    - At that second pause, press `Q`. *(Paging: Stop on another key)* **Expect:** the dump stops, and `GENERATE HOW MANY?` appears straight away. Press ENTER alone.
R13. Select album 23, on row 23, then press cursor down. *(Next page)*
    - **Expect:** the list is redrawn with albums 24 to 37 on rows 1 to 14, the `>` on row 1, and the counter shows `24 OF 37`. The spec's example has 30 albums.
    - **Record** roughly how long the redraw takes.
    - Press cursor up. *(Previous page)* **Expect:** the list is redrawn with albums 1 to 23, the `>` on row 23, and the counter shows `23 OF 37`.
R14. Press `S`, then cursor right. *(Close on another page)*
    - **Expect:** the popup shows album 23, `W` by `WFIJ`, then album 24: `YCHVUYCHKI`, `JVVNJNXWSSGK`, `2002`, `TRACKS 1-8 OF 8`. The counter shows `24 OF 37`.
    - Press ENTER. **Expect:** the list shows albums 24 to 37, with album 24 selected and the counter `24 OF 37`.

#### Catalogue limit

An album takes name length + artist length + 3 bytes (two length bytes and the track-count byte), plus each track's length + 1.

R15. *(extra check: the album that didn't fit left nothing behind)* Select album 37, the last, and press `S`. Press cursor down 9 times.
    - **Expect:** row 5 `TRACKS 10-26 OF 26`, and row 22 `26 LOCLCRHRTNYLF`, a 13-letter title. Press ENTER.
    - Press `M`, press `Q` at the index's pause, and answer `14218` at `DUMP FROM BYTE?`, to dump the pool's last 40 bytes. **Expect:** five lines. The last 13 bytes are `LOCLCRHRTNYLF`, and the byte just before them is `0D` (13). If the dump ends with other letters, a partial album was left in the pool: record it as a failure.
    - Press ENTER alone at `GENERATE HOW MANY?`. Then press `M` and read the summary. **Expect:** `BYTES USED 14257 FREE 243 OF 14500` and `ALBUMS 37 OF 200`. Press `Q` at the index's pause, then ENTER alone at both prompts.
R16. Press `A`, type `A` at `NAME?`, `B` at `ARTIST?`, `2000` at `YEAR?`, then the 32-character title `ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEF` at each of `TRACK 1?` to `TRACK 8?`. Pasting the title saves typing it. *(Pool fills during an add)*
    - With 243 bytes free, the name and artist take 4 and the track count 1, leaving 238. Tracks 1 to 7 take 33 each, 231 in all, leaving 7. Track 8 needs 33 and doesn't fit, so the whole album, including tracks 1 to 7, has to be dropped.
    - **Expect:** `TRACK 8?` appears, and straight after track 8, `CATALOGUE FULL - ALBUM NOT ADDED`, then `PRESS A KEY`.
    - After SPACE, the counter's album count is still `37`, and the list doesn't show the album.
    - Press `M`. **Expect:** still `BYTES USED 14257 FREE 243 OF 14500` and `ALBUMS 37 OF 200`: the dropped album left nothing behind.
R17. *(Setup for Adding to a full catalogue; New album is selected)* Select album 1. Press `A`, type `ABCDE` (5) at `NAME?`, `ABCD` (4) at `ARTIST?`, `2000` at `YEAR?`, step R16's 32-character title at `TRACK 1?` to `TRACK 7?`, then ENTER alone at `TRACK 8?`.
    - The album takes 5 + 4 + 3 + 231 = 243 bytes, leaving 0.
    - **Expect:** `ADDED ALBUM 38`, then `PRESS A KEY`.
    - After SPACE, the list shows albums 24 to 38, with album 38 selected and the counter showing `38 OF 38`. The spec's example adds album 31 to 30.
    - `M`'s summary then shows `BYTES USED 14500 FREE 0 OF 14500`.
R18. Press `A`. *(Adding to a full catalogue)*
    - **Expect:** `CATALOGUE FULL`, then `PRESS A KEY`, with no `NAME?` prompt.
R19. Select album 1, and press `S`. *(extra check: album 1 unchanged after the generator filled the pool)*
    - **Expect:** `MSN`, `ZWZXTGDKAFQXBFJSYGIBDPHVF`, `2008`, `TRACKS 1-14 OF 14`, then ` 1 FUEYJWKKIEVQRAH` and ` 2 BLEVL` on rows 6 and 7. Press ENTER.

#### Full catalogue round trip

R20. *(Setup for Full catalogue round trip)* Select the last album, and **record** its row. Then press `W`, and type `FULLCAT`, with the CMT ready to record to a new file.
    - **Expect:** `WRITING FULLCAT` in the popup, then row 4 `FILE NAME FULLCAT` and row 6 `SAVED 38 ALBUMS`. **Record** the name of the `.tmz` it creates.
R21. Press `Q`, and start the release build again. Add one album by hand: press `A`, then type `PET SOUNDS`, `THE BEACH BOYS`, `1966`, and ENTER alone at `TRACK 1?`. Then press `M`, skip the dump, and answer `200`, so the pool holds different bytes.
    - **Expect:** `CATALOGUE FULL`, then `GENERATED …`, then `PRESS A KEY`.
    - Press `R`, then type `FULLCAT`, with step R20's tape mounted. *(Full catalogue round trip)*
    - **Expect:** row 6 `LOADED 38 ALBUMS`.
    - Press `M`. **Expect:** `BYTES USED 14500 FREE 0 OF 14500` and `ALBUMS 38 OF 200`. Press `Q` at the index's pause and ENTER alone at both prompts.
    - Select the last album. **Expect:** the same row as recorded in step R20, `38 2000 ABCDE            ABCD`.
R22. Press `Q`.
    - **Expect:** `GOODBYE`, then the machine resets to the monitor's `*` prompt.
R23. Tell Claude the name of step R20's `FULLCAT` `.tmz`. *(extra check: the save holds only the used pool)*
    - A one-off host check reads its header. **Expect:** the size is 804 + 14500 = 15304, and the load address is `C438`, so the block ends exactly at `FFFF`. The file stays in the emulator folder, not the repo.

### Timing

R24. From the times recorded in steps 24, 28 and 42, and the page change in step R13, say whether opening, browsing and scrolling feel quick enough. The design estimated about 0.7, 0.65 and 0.55 seconds. *(extra check: design decision 1)*
R25. From the times recorded in step 7, say whether the tape popup's opening and its redraw after the transfer feel quick enough. The design estimated about 0.7 seconds each. *(extra check: tape popup design decision 1)*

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
   - **Expect:** the load popup, `↓ PLAY`, `Found MUSICCAT` and `Loading` from row 6, then row 6 `LOADED 2 ALBUMS` and row 24 `PRESS A KEY`.
   - After SPACE, the list shows exactly step 22's two rows:
     ```
     >  1 1969 ABBEY ROAD       THE BEATLES
        2 1973 THE DARK SIDE OF PINK FLOYD
     ```
   - Press `S`. **Expect:** the popup, exactly as in the manual test's step 24: `ABBEY ROAD`, `THE BEATLES`, `1969`, `TRACKS 1-2 OF 2`, ` 1 COME TOGETHER` and ` 2 SOMETHING`. Press ENTER.
   - **Record** whether it loaded. A failure would point at the name padding or the `.mzf` format (see "If the load fails" below).
3. With `CHARSET.mzf` mounted, press `R`, then type `CHARSET`. *(Character set album)*
   - **Expect:** `Found CHARSET` and `Loading` in the popup, then row 6 `LOADED 1 ALBUMS` and row 24 `PRESS A KEY`.
   - Press SPACE, then `S`. **Expect:** the popup shows `CHARSET TEST`, `MZ700`, `2026` and `TRACKS 1-2 OF 2`, then the two tracks on rows 6 and 7:
     ```
      1 !"#$%&'()*+,-./0123456789:;<=>?
      2 @ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_
     ```
   - **Record** every character that shows as a different glyph from the one above, with its position. Take a screenshot if that's easier. The safe set in `albums.md` is updated from it.

**If the load fails,** record what you saw:

- **`Found` never appears.** The name padding is the first suspect: `TIN` may not match a name padded with `0D` where 4T writes `00` bytes. Try SHIFT+BREAK before resetting, as in "If it goes wrong" above.
- **A hang, with nothing after `↓ PLAY`.** mz800emu may not serve an `.mzf` to `TIN`. Note what the CMT shows.
- **`BAD TAPE - CATALOGUE EMPTIED`.** The file loaded but failed the catalogue's checks, which points at the builder's body layout. Keep the `.mzf` for a host-side comparison.
