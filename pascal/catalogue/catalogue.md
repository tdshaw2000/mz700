# catalogue

A small music catalogue held in memory. Each album has a name, an artist, a year and up to 40 tracks, and the catalogue holds up to 200 albums. The text is packed into one 14500-byte pool, each field stored as a length byte followed by only the characters typed, so how many albums fit depends on how much text they hold. You drive it with single-letter commands at a `>` prompt:

| Cmd | Does |
|---|---|
| `A` | Add an album: asks `NAME?`, `ARTIST?`, `YEAR?`, then `TRACK 1?`, `TRACK 2?` … until an empty line |
| `L` | List albums: number, year, name and artist, one line each |
| `S` | Show one album: asks `ALBUM NUMBER?`, then shows its name, year, artist and tracks |
| `M` | Memory dump: where the pool and index sit and how full they are, the album index, a hex dump of the pool from a chosen byte, and a generator of random test albums |
| `W` | Save to tape: asks `FILE NAME (MUSICCAT)?`, then saves every album under that name |
| `R` | Load from tape: asks for the name the same way, then replaces every album in memory with the ones on tape, without asking |
| `H` | Help |
| `Q` | Quit. Albums not saved with `W` are lost. |

Type commands and text in **uppercase**. Names, artists and track titles hold up to 32 characters, and longer text is cut. `L` cuts them further to fit one line, a 16-character name and a 13-character artist; `S` shows all 32. An empty line at `NAME?`, `ARTIST?` or `YEAR?` cancels the add.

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

`BLOCKSTART` and `BLOCKSIZE` are the only code that knows this. An empty catalogue saves 804 bytes, and a full one 804 + 14500, so the block runs from `C438` to `FFFF`.

- File names are 8 characters on this build. A longer name is cut to 8, and a shorter one is padded with spaces, which 4T turns into the name's end. Names containing a space aren't supported.
- **Only load files that `W` saved.** `TIN` takes the size from the tape and doesn't check it, so a big enough file of another kind would load past `FFFF` and probably crash the machine. After a load, the album count, the pool's used count and the album starts are checked, and a file that fails is rejected with `BAD TAPE - CATALOGUE EMPTIED`. But the check can't undo an overrun, and a foreign file shorter than 804 bytes can slip through.
- **After changing `POOLSIZE` or `MAXALBUMS`,** old tapes need thought. See "Migration Plan" in `openspec/changes/archive/2026-11-29-add-tape-storage/design.md`.

## Getting it into 4T

Load Hisoft Pascal 4T in mz800emu (MZ-700 mode). Press ENTER at the loader's first two questions, and **answer `3000` at the third, the symbol table size.** With the default size (2682 bytes) the compile stops with `No Table Space` at line 555. The bigger table moves the text start from `62B0` to `63EE` (see `pascal/CLAUDE.md`). Then get to the editor's `>` prompt and use **either** route.

### Option A: load the `.mzf` (recommended)

1. On the host, from the repo root, build the tape file and copy it to the emulator folder:
   ```
   python3 -m tools.pas2mzf pascal/catalogue/catalogue.pas --copy-to <emulator folder>
   ```
   This writes `pascal/catalogue/build/CATALOGUE.mzf` and copies it into `<emulator folder>`.
2. In mz800emu, mount `CATALOGUE.mzf` as the tape.
3. In 4T: `D1,32767` to clear any existing text, then `G,,CATALOGUE`.
4. `L1,32767`.
   - **Expect:** 581 lines, numbered 1 to 581, starting `PROGRAM MUSIC;` and ending `END.`. The listing pauses every 24 lines; press a key to continue.

### Option B: paste

1. In 4T: `D1,32767` to clear any existing text. `L1,32767` should then list nothing.
2. `I10,10` + ENTER, paste `catalogue.pas`, then PC SHIFT+ESC to return to `>`.
3. `L1,32767`.
   - **Expect:** 581 lines, numbered 10 to 5810.

## Standalone version (optional)

4T's `T` command compiles the catalogue into a program that runs without 4T. That leaves about 29 KB more for the stack at `5041a76`, because 4T and the source text are no longer in memory (see the memory map in `pascal/CLAUDE.md`). *Confirmed* on the MZ-700.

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
   - If `Y` at `Run?` then gives `Out of RAM at PC=…`, the code has grown into the globals. **Record** the message and the End Address, and stop: nothing else can be run.
2. Press `Y`. *(Start-up)*
   - **Expect:** `MUSIC CATALOGUE`, then `H FOR HELP`, then `> `.

### Command prompt

3. Type `X`. *(Unknown command)*
   - **Expect:** `UNKNOWN COMMAND - H FOR HELP`, then `> `.
4. Press ENTER alone. *(Empty line)*
   - **Expect:** `> ` again, with no message.
5. Type `H`. *(Help lists the commands)*
   - **Expect:** eight lines, `A  ADD AN ALBUM`, `L  LIST ALBUMS`, `S  SHOW ONE ALBUM`, `M  MEMORY DUMP`, `W  SAVE TO TAPE`, `R  LOAD FROM TAPE`, `H  HELP`, `Q  QUIT (UNSAVED ALBUMS ARE LOST)`, then `> `.
6. Type `L`. *(List when empty)*
   - **Expect:** `NO ALBUMS`, then `> `.
7. Type `W`, then `ROCK` at `FILE NAME (MUSICCAT)?`. Before pressing ENTER, get the emulator's tape (CMT) ready to record to a **new** file. mz800emu adds a save to the end of a `.tmz` that's already mounted, and a later load would find any older copy first. *(Name typed; Save an empty catalogue)*
   - **Expect:** `↓ RECORD.PLAY`, which the CMT answers, then `WRITING ROCK`, then `SAVED 0 ALBUMS`, then `> `.
   - **Record** the name of the `.tmz` the save created. A later step loads it.
   - A name shorter than 8 characters shows as `WRITING ROCK`, with nothing after it (*Confirmed*, `5041a76`). If anything else appears after `ROCK`, record it as a failure.

### Adding albums

8. Type `A`, then `ABBEY ROAD` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1969` at `YEAR?`, `COME TOGETHER` at `TRACK 1?`, `SOMETHING` at `TRACK 2?`, then ENTER alone at `TRACK 3?`. *(Add an album with tracks)*
   - **Expect:** `ADDED ALBUM 1`, then `> `.

### Memory dump

`M` shows a summary and the album index, then asks `DUMP FROM BYTE?` and `GENERATE HOW MANY?`. There is now exactly one album, Abbey Road, which takes 48 bytes. Below, `pppp` stands for the pool's address from the `POOL AT` line, and `iiii` for the index's. Each dump line's address is 8 more than the line before.

9. Type `M`. *(Summary and index)*
    - **Expect:** these lines, then `DUMP FROM BYTE?`:
      ```
      POOL AT pppp  INDEX AT iiii
      BYTES USED 48 FREE 14452 OF 14500
      ALBUMS 1 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
      ```
    - **Record** the `POOL AT` and `INDEX AT` addresses for the memory map in `pascal/CLAUDE.md`.
    - **Record** whether the numbers in the `BYTES USED` and `ALBUMS` lines are followed by one space or two. The CPC manual (2.3.1) suggests `WRITE(n:1)` adds a trailing space when the number needs more than one column, which would give `48  FREE 14452  OF 14500`. That's **unverified** on the MZ-700, and either is acceptable.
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
    - Whether `:2:H` prints every byte as exactly 2 hex digits is **unverified**. If any byte shows as 1 or 4 digits, record it as a finding.
11. Press ENTER alone at `GENERATE HOW MANY?`.
    - **Expect:** `> `, with nothing generated.
12. Type `M`, then answer `45` at `DUMP FROM BYTE?`. *(extra check: a dump from the middle of the pool, ending part-way through a line)*
    - **Expect:** one line, `pppp 48 49 4E 47  HING`, whose address is the `POOL AT` address plus `2C` (44). Then `GENERATE HOW MANY?`: press ENTER alone.
13. Type `M`, then press ENTER alone at `DUMP FROM BYTE?`. *(Skip the dump)*
    - **Expect:** no dump, and `GENERATE HOW MANY?` straight away.
    - Answer `0`. *(Bad generate count)* **Expect:** `BAD NUMBER`, then `> `.
14. Type `M`, then answer `0` at `DUMP FROM BYTE?`. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, no dump, then `GENERATE HOW MANY?`.
    - Answer `A`. *(Bad generate count)* **Expect:** `BAD NUMBER`, then `> `.
15. Type `M`, then answer `49`, one past the last byte used. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, then `GENERATE HOW MANY?`.
    - Answer `99999`. *(Bad generate count)* **Expect:** `BAD NUMBER`, then `> `. The program keeps running, with no `Overflow` error.
16. Type `M`, then answer `A`. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, then `GENERATE HOW MANY?`: press ENTER alone.
17. Type `M`, then answer `99999`. *(Position that isn't in the pool)*
    - **Expect:** `NO SUCH BYTE`, with no `Overflow` error, then `GENERATE HOW MANY?`: press ENTER alone.
    - The summary at the top of this `M` still shows `BYTES USED 48` and `ALBUMS 1 OF 200`: none of the bad answers generated anything.

### More adding

18. Type `A`, then ENTER alone at `NAME?`. *(Empty name cancels)*
   - **Expect:** `CANCELLED`, then `> `.
19. Type `A`, `LET IT BE` at `NAME?`, then ENTER alone at `ARTIST?`. *(Empty artist cancels)*
   - **Expect:** `CANCELLED`, then `> `.
20. Type `A`, `TEST` at `NAME?`, `TEST` at `ARTIST?`, then at each `YEAR?`:
    1. `19X9` *(Letters in the year)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
    2. `69` *(Too few digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again.
    3. `99999` *(Too many digits)*. **Expect:** `YEAR MUST BE 4 DIGITS`, then `YEAR?` again. The program keeps running, with no `Overflow` error.
    4. ENTER alone *(Empty year cancels)*. **Expect:** `CANCELLED`, then `> `.
21. Type `A`, `THE DARK SIDE OF THE MOON` at `NAME?`, `PINK FLOYD` at `ARTIST?`, `1973` at `YEAR?`, then ENTER alone at `TRACK 1?`. *(Add an album with no tracks)*
    - **Expect:** `ADDED ALBUM 2`, then `> `.

### Listing and showing

There are now exactly two albums.

22. Type `L`. *(List with albums)*
    - **Expect:** exactly these two lines, then `> `:
      ```
        1 1969 ABBEY ROAD       THE BEATLES
        2 1973 THE DARK SIDE OF PINK FLOYD
      ```
23. Type `S`, then `1` at `ALBUM NUMBER?`. *(Show an album's tracks)*
    - **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `> `.
24. Type `S`, then `2`. *(Show an album with no tracks)*
    - **Expect:** `THE DARK SIDE OF THE MOON (1973)`, then `PINK FLOYD`, then `NO TRACKS`, then `> `. The 25-character name fits within 32, so nothing is cut.
25. Type `S`, then `3`. *(Number out of range)*
    - **Expect:** `NO SUCH ALBUM`, then `> `.
26. Type `S`, then `A`. *(Not a number)*
    - **Expect:** `NO SUCH ALBUM`, then `> `.
27. Type `S`, then `99999`. *(Number too large for the machine)*
    - **Expect:** `NO SUCH ALBUM`, then `> `. The program keeps running, with no `Overflow` error.

### Saving to tape

There are still exactly two albums. For each save, get the CMT ready to record before pressing ENTER at the name prompt, as in step 7, and **record** the name of the `.tmz` it creates. Steps 28 and 29 can share one file, because their names differ: `TIN` skips a record whose name doesn't match (*Confirmed*).

28. Type `W`, then press ENTER alone at `FILE NAME (MUSICCAT)?`. *(Default name; Save a catalogue)*
    - **Expect:** `↓ RECORD.PLAY`, then `WRITING MUSICCAT`, then `SAVED 2 ALBUMS`, then `> `.
    - Type `L`. **Expect:** the same two lines as in step 22: saving left the albums unchanged.
29. Type `W`, then `COLLECTION` at `FILE NAME (MUSICCAT)?`. *(Long name is cut)*
    - **Expect:** `↓ RECORD.PLAY`, then `WRITING COLLECTI`, then `SAVED 2 ALBUMS`, then `> `.

### Track limit

30. Type `A`, `FORTY` at `NAME?`, `TEST` at `ARTIST?`, `2000` at `YEAR?`, then `T1`, `T2` … `T40` at `TRACK 1?` to `TRACK 40?`. *(Last track ends entry)*
    - **Expect:** after `T40`, `ALBUM FULL`, then `ADDED ALBUM 3`, then `> `, with no `TRACK 41?`.
31. Type `S`, then `3`. *(Long track list pages)*
    - **Expect:** `FORTY (2000)`, `TEST`, then ` 1 T1` to `20 T20`, then `-- SPACE FOR MORE --`. That's 22 lines before the pause.
    - Press SPACE once. **Expect:** `21 T21` to `40 T40`, then `> `.

### Long text

32. Type `A`, `THE RISE AND FALL OF ZIGGY STARDUST` at `NAME?`, `ORCHESTRAL MANOEUVRES IN THE DARK` at `ARTIST?`, `1972` at `YEAR?`, then ENTER alone at `TRACK 1?`. Text longer than the screen line wraps as you type; that's expected.
    - **Expect:** `ADDED ALBUM 4`, then `> `.
33. Type `S`, then `4`. *(Long name is shortened; Long artist is shortened)*
    - **Expect:** `THE RISE AND FALL OF ZIGGY STARD (1972)`, then `ORCHESTRAL MANOEUVRES IN THE DAR`, then `NO TRACKS`, then `> `.
34. Type `L`. *(Long artist is cut in the list)*
    - **Expect:** four lines, the last being `  4 1972 THE RISE AND FAL ORCHESTRAL MA`, then `> `.

### Typing ahead

35. Type `L` + ENTER, and straight away, before the listing finishes, type `H` + ENTER. *(extra check: confirmed MZ-700 behaviour)*
    - **Expect:** the listing, then `> ` with no help: the `H` is dropped (confirmed MZ-700 behaviour, see `pascal/CLAUDE.md`).

### Using `M` to add test albums

The paging and pool-full steps add albums with the test-data generator under `M`. `M` shows its summary and the index, then asks `DUMP FROM BYTE?` and `GENERATE HOW MANY?`. Once the catalogue holds more than a page of albums, the index pauses with `-- SPACE FOR MORE --`: press `Q` to skip the rest of it. Press ENTER alone at `DUMP FROM BYTE?` to skip the dump, and at `GENERATE HOW MANY?` to skip generating. Generated names are random letters and aren't meant to be readable. The generator starts from the same seed every time the program runs, so the generated albums, and the counts below, are the same on every run. They were worked out on the host with a model of the generator, so any change to `NEXTRANDOM`, `RANDOMSEED`, the generator's ranges or the order it draws numbers in means working them out again.

### Paging

In these steps and step 31, if a listing stops at its first `-- SPACE FOR MORE --` without a key being pressed, record it as a finding. It would mean the ENTER that started the command was still held when the pause came, and was read as "stop". The fix is for the pause to wait for every key to be released before reading one.

36. *(Setup for Exactly one page has no pause)* Type `M`, skip the dump, and answer `18` at `GENERATE HOW MANY?`.
    - **Expect:** `GENERATED 18`, then `> `. There are now 22 albums.
37. Type `L`. *(Exactly one page has no pause)*
    - **Expect:** 22 lines, `  1` to ` 22`, then `> `, with no `-- SPACE FOR MORE --`.
    - Albums 5 to 9, the first generated ones, are exactly:
      ```
        5 2008 MSN              ZWZXTGDKAFQXB
        6 1957 LXQIHYHNVYGO     CECQOIBTYZJPG
        7 2013 LWLJRJZNMQZKJ    RKZVUTWQFKHUA
        8 1970 HKOFEMILQWMIQCCZ URXYMUWUCFCOK
        9 1973 E                RYOIWMSM
      ```
38. *(Setup for Next page on SPACE)* Type `M`. The summary and the 22-album index don't fit one page, so the index pauses with `-- SPACE FOR MORE --`. Press `Q`. *(Skip a long index)*
    - **Expect:** the index stops, and `DUMP FROM BYTE?` appears straight away.
    - Skip the dump, and answer `8` at `GENERATE HOW MANY?`. **Expect:** `GENERATED 8`, then `> `. There are now 30 albums.
39. Type `L`. *(Next page on SPACE)*
    - **Expect:** 22 lines, `  1` to ` 22`, then `-- SPACE FOR MORE --`.
    - Press SPACE once. **Expect:** ` 23` to ` 30`, then `> `.
40. Type `L`, and at the `-- SPACE FOR MORE --` press `Q`. *(Stop on another key)*
    - **Expect:** the listing stops and `> ` appears, with no ` 23` line.
41. Type `M`, press `Q` at the index's pause, and answer `1` at `DUMP FROM BYTE?`. The pool now holds 11354 bytes, so the dump runs to many pages. At its first `-- SPACE FOR MORE --`, hold SPACE down for about a second, then let go. *(Held SPACE turns one page)*
    - **Expect:** the first page is 22 dump lines, from the `POOL AT` address to that address plus `A8`. Holding SPACE shows only the next page, from the `POOL AT` address plus `B0` to plus `158`, then `-- SPACE FOR MORE --` again.
    - A held key reads continuously, so the page turns only when SPACE is released (*Confirmed*, see `pascal/CLAUDE.md`). If more than one page goes by, record it as a failure.
42. At that second pause, press `Q`. *(Paging: another key ends only the current section in `M`)*
    - **Expect:** the dump stops, and `GENERATE HOW MANY?` appears straight away. Press ENTER alone.

### Catalogue limit

An album takes name length + artist length + 3 bytes (two length bytes and the track-count byte), plus each track's length + 1.

43. Type `M`, press `Q` at the index's pause, skip the dump, then answer `200` at `GENERATE HOW MANY?`. *(Generate until full; setup for Pool fills during an add)*
    - **Expect:** `CATALOGUE FULL`, then `GENERATED 10`, then `> `. There are now 40 albums.
    - *(extra check: the album that didn't fit left nothing behind)* Type `S` and the last album's number, which is the album count in `M`'s summary. Note its last track title, press SPACE at each pause, and count the title's letters, `k`. Then type `M`, press `Q` at the index's pause, and answer `BYTES USED` − 39 at `DUMP FROM BYTE?`, to dump the pool's last 40 bytes.
      - **Expect:** five lines. The last `k` bytes are that title's letters, and the byte just before them is `k` in hex (for example `0D` for 13). Press ENTER alone at `GENERATE HOW MANY?`.
      - If the last album shows `NO TRACKS`, the pool instead ends with its artist's letters, then `00`, the track count.
      - If the dump ends with other letters, a partial album was left in the pool: record it as a failure.
    - Type `M` and read the summary. **Expect:** `BYTES USED 14070 FREE 430 OF 14500` and `ALBUMS 40 OF 200`. Press `Q` at the index's pause, then ENTER alone at both prompts.
44. Type `A`, `A` at `NAME?`, `B` at `ARTIST?`, `2000` at `YEAR?`, then the 32-character title `ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEF` at each of `TRACK 1?` to `TRACK 13?`. Pasting the title saves typing it. *(Pool fills during an add)*
    - With 430 bytes free, the name and artist take 4 and the track count 1, leaving 425. Tracks 1 to 12 take 33 each, 396 in all, leaving 29. Track 13 needs 33 and doesn't fit, so the whole album, including tracks 1 to 12, has to be dropped.
    - **Expect:** `TRACK 13?` appears, and straight after track 13, `CATALOGUE FULL - ALBUM NOT ADDED`, then `> `.
    - Type `M`. **Expect:** still `BYTES USED 14070 FREE 430 OF 14500` and `ALBUMS 40 OF 200`: the dropped album left nothing behind.
    - Type `L`, pressing SPACE at each `-- SPACE FOR MORE --`. **Expect:** the last line's number is `M`'s album count, and the dropped album isn't listed.
45. *(Setup for Adding to a full catalogue)* Using the free byte count `F` from `M`'s summary, add one album that uses between `F` − 4 and `F` bytes, so fewer than 5 are left:
    - Tracks: `k` = (`F` − 5) `DIV` 33, but at most 40, each a 32-character title.
    - The name and artist lengths add up to `F` − 3 − 33 × `k`. Split that between them, each from 1 to 32 characters.
    - Any `F` from 5 to 1387 can be filled exactly this way.
    - **Here `F` is 430:** `k` = 425 `DIV` 33 = 12 tracks (396 bytes), and 430 − 3 − 396 = 31 characters for the name and artist. Say `ABCDEFGHIJKLMNOP` (16) at `NAME?`, `ABCDEFGHIJKLMNO` (15) at `ARTIST?`, `2000` at `YEAR?`, step 44's 32-character title at `TRACK 1?` to `TRACK 12?`, then ENTER alone at `TRACK 13?`. The album takes 16 + 15 + 3 + 396 = 430 bytes, leaving 0.
    - **Expect:** `ADDED ALBUM 41`, then `> `. `M`'s summary then shows `BYTES USED 14500 FREE 0 OF 14500`.
46. Type `A`. *(Adding to a full catalogue)*
    - **Expect:** `CATALOGUE FULL`, then `> `, with no `NAME?` prompt.
47. Type `S`, then `1`. *(extra check: album 1 unchanged after the generator filled the pool)*
    - **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `> `.

### Quit

48. Type `Q`. *(Quit returns to 4T)*
    - **Expect:** `GOODBYE` at the start of the line below `> Q`, then 4T's editor `>`. On the MZ-700 there's one empty line between them, and no `Run?` (*Confirmed*). If `Run?` appears first, press any key other than `Y` to get to the editor.
    - `GOODBYE` is how you tell the program has ended. The editor's `>` and the catalogue's `> ` look almost the same: they differ only by a trailing space.

### Generating into an empty catalogue

49. Compile and run again: `C`, then `Y`. Type `M`.
    - **Expect:** `BYTES USED 0 FREE 14500 OF 14500` and `ALBUMS 0 OF 200`, no index lines, then `DUMP FROM BYTE?`. Press ENTER alone.
50. Answer `5` at `GENERATE HOW MANY?`. *(Generate albums)*
    - **Expect:** `GENERATED 5`, then `> `.
51. Type `L`. *(Generate albums)*
    - **Expect:** 5 lines, each with a year from 1950 to 2025, then `> `. They're step 37's albums 5 to 9 renumbered 1 to 5, because the generator starts again from the same seed:
      ```
        1 2008 MSN              ZWZXTGDKAFQXB
        2 1957 LXQIHYHNVYGO     CECQOIBTYZJPG
        3 2013 LWLJRJZNMQZKJ    RKZVUTWQFKHUA
        4 1970 HKOFEMILQWMIQCCZ URXYMUWUCFCOK
        5 1973 E                RYOIWMSM
      ```
52. Type `S` and each number from 1 to 5 in turn. *(Random content)*
    - **Expect:** each name and artist is 1 to 32 letters from `A` to `Z`, not meant to be readable. Each album has from 0 to 40 tracks, each 1 to 32 letters, or shows `NO TRACKS`. Here album 1 has 14 tracks, album 2 shows `NO TRACKS`, album 3 has 32, album 4 has 10 and album 5 has 36. Albums 3 and 5 page, as in step 31.
53. Type `M`, then answer `1` at `DUMP FROM BYTE?`, and page through with SPACE. *(Random content)*
    - **Expect:** the first byte is album 1's name length, followed by that many letters, then the artist's length and letters, then the track count. Lengths from 32 show as characters, as step 10 describes. At the dump's first `-- SPACE FOR MORE --`, press `Q`. *(Paging: another key ends only the current section in `M`)*
    - **Expect:** the dump stops, and `GENERATE HOW MANY?` appears straight away. Press ENTER alone.

### Loading from tape

These steps load the tapes saved in steps 7, 28 and 29, and the tape probe's `PROBEDAT` file. For each load, mount the named `.tmz` for playback before pressing ENTER at the name prompt. `TIN` shows `↓ PLAY`, which the CMT answers, then `Found` and the name, then `Loading`, the last two in lowercase, as in the tape probe.

54. Type `R`, then press ENTER alone at `FILE NAME (MUSICCAT)?`, with step 28's `MUSICCAT` tape mounted. *(Load after a restart)*
    - The pool now holds the 5 generated albums, not the saved ones, so only a working load can bring them back.
    - **Expect:** `↓ PLAY`, `Found MUSICCAT`, `Loading`, then `LOADED 2 ALBUMS`, then `> `.
    - Type `L`. **Expect:** exactly step 22's two lines.
    - Type `S`, then `1`. **Expect:** exactly step 23's lines. Type `S`, then `2`. **Expect:** exactly step 24's lines.
    - Type `M`. *(extra check: the index and pool came back too)* **Expect:** these lines, then `DUMP FROM BYTE?`. Answer `1`, and check the first six lines match step 10's dump. Then press ENTER alone at `GENERATE HOW MANY?`.
      ```
      POOL AT pppp  INDEX AT iiii
      BYTES USED 86 FREE 14414 OF 14500
      ALBUMS 2 OF 200
       ALBUM START  YEAR BYTES
           1     1  1969    48
           2    49  1973    38
      ```
55. Type `R`, then `ROCK`, with step 7's `ROCK` tape mounted. *(extra check: a short name is found again, and an empty catalogue loads)*
    - **Expect:** `Found ROCK`, `Loading`, then `LOADED 0 ALBUMS`, then `> `. Type `L`. **Expect:** `NO ALBUMS`.
    - `TIN` finds a name shorter than 8 characters (*Confirmed*, `5041a76`).
56. Type `Q`, then compile and run again: `C`, then `Y`. Type `A`, then `REVOLVER` at `NAME?`, `THE BEATLES` at `ARTIST?`, `1966` at `YEAR?`, and ENTER alone at `TRACK 1?`.
    - **Expect:** `ADDED ALBUM 1`, then `> `.
57. Type `R`, then `COLLECTION`, with step 29's `COLLECTI` tape mounted. *(Load replaces the albums in memory)*
    - **Expect:** `Found COLLECTI`, `Loading`, then `LOADED 2 ALBUMS`, then `> `. The typed name is cut to 8 characters, so it matches the name it was saved under.
    - Type `L`. **Expect:** exactly step 22's two lines, with no `REVOLVER`.
58. Type `R`, then `PROBEDAT`, with the tape probe's saved `.tmz` mounted. *(A file that isn't a catalogue)*
    - **Use a `PROBEDAT` saved by the current `tapeprobe.pas`,** whose block is 15304 bytes from `C438`. Before this run, run the tape probe again (see `../tapeprobe.md`) to make one, recording to a new file so that the `.tmz` holds only that record. The older `PROBEDAT`, saved when the pool was 18000 bytes, is 18804 bytes long. Loaded at `C438` it would run 3500 bytes past `FFFF`, which is the overrun "Tape layout" warns about.
    - **Expect:** `Found PROBEDAT`, `Loading`, then `BAD TAPE - CATALOGUE EMPTIED`, then `> `.
    - Type `L`. **Expect:** `NO ALBUMS`.
    - The probe's file fills the block from `C438` to `FFFF` exactly, without overrunning it. Its first bytes give an album count of `3938` (14648), more than 200.
59. *(Setup for Full catalogue round trip)* Type `M`, skip the dump, and answer `200` at `GENERATE HOW MANY?`.
    - **Expect:** `CATALOGUE FULL`, then `GENERATED n`, then `> `.
    - Type `M`. **Record** the `BYTES USED` and `ALBUMS` lines, then press `Q` at the index's pause and ENTER alone at both prompts.
    - Type `L`, pressing SPACE at each `-- SPACE FOR MORE --`. **Record** the last line.
    - Type `W`, then `FULLCAT`, with the CMT ready to record. **Expect:** `WRITING FULLCAT`, then `SAVED n ALBUMS`, with the same `n`. **Record** the name of the `.tmz` it creates.
60. Type `Q`, then compile and run again: `C`, then `Y`. Add one album by hand: `A`, then `PET SOUNDS`, `THE BEACH BOYS`, `1966`, and ENTER alone at `TRACK 1?`. Then type `M`, skip the dump, and answer `200`, so the pool holds different bytes.
    - **Expect:** `CATALOGUE FULL`, then `GENERATED …`, then `> `.
    - Type `R`, then `FULLCAT`, with step 59's tape mounted. *(Full catalogue round trip)*
    - **Expect:** `LOADED n ALBUMS`, with step 59's `n`.
    - Type `M`. **Expect:** the same `BYTES USED` and `ALBUMS` lines as recorded in step 59. Press `Q` at the index's pause and ENTER alone at both prompts.
    - Type `L`, pressing SPACE at each pause. **Expect:** the same last line as recorded in step 59.
61. Type `Q`.
    - **Expect:** `GOODBYE`, then 4T's editor `>`.
62. Tell Claude the name of step 59's `FULLCAT` `.tmz`, and the `BYTES USED` figure. *(extra check: the save holds only the used pool)*
    - A one-off host check reads its header. **Expect:** the size is 804 + `BYTES USED`, and the load address is `C438`. The file stays in the emulator folder, not the repo.

### If it goes wrong

Any of these is a result in itself. Record what you saw, reset the emulator if needed, and report it:

- **The load never finds the file.** Note what is on screen. How `TIN` behaves when no record has the name is **unverified**. Try SHIFT+BREAK before resetting, and record whether the program carries on, ends, or hangs. What SHIFT+BREAK does to a running program is also **unverified**.
- **A hang or crash during a load.** Note which file it was. Only files saved by `W`, and the probe's `PROBEDAT`, should ever be loaded (see "Tape layout" above).

## Loading a built tape

These steps check that a tape built on the host by `tools.albums2mzf` (see `albums.md`) loads with `R`. Each step names the scenario of the `album-tape-builder` spec's "Built tape loads in the catalogue" requirement that it checks. They can run on their own, with the catalogue compiled and started as in steps 1 and 2.

Both steps passed at `1dd375e` (*Confirmed*). The only glyphs that differ from the host's are `^` (shows as `↑`) and `_` (shows as `←`), and the apostrophe, which shows slanted. See the safe characters in `albums.md`.

1. On the host, from the repo root, build the sample and the character set album, and copy both to the emulator folder:
   ```
   python3 -m tools.albums2mzf pascal/catalogue/albums/sample.albums --copy-to <emulator folder>
   python3 -m tools.albums2mzf pascal/catalogue/albums/charset.albums --name CHARSET --copy-to <emulator folder>
   ```
   - **Expect:** each prints its four-line report, then `wrote …/MUSICCAT.mzf` and `wrote …/CHARSET.mzf`.
2. In the catalogue, with `MUSICCAT.mzf` mounted as the tape for playback, type `R`, then press ENTER alone at `FILE NAME (MUSICCAT)?`. *(Load the sample)*
   - **Expect:** `↓ PLAY`, `Found MUSICCAT`, `Loading`, then `LOADED 2 ALBUMS`, then `> `.
   - Type `L`. **Expect:** exactly step 22's two lines:
     ```
       1 1969 ABBEY ROAD       THE BEATLES
       2 1973 THE DARK SIDE OF PINK FLOYD
     ```
   - Type `S`, then `1`. **Expect:** `ABBEY ROAD (1969)`, `THE BEATLES`, ` 1 COME TOGETHER`, ` 2 SOMETHING`, then `> `.
   - **Record** whether it loaded. A failure would point at the name padding or the `.mzf` format (see "If the load fails" below).
3. With `CHARSET.mzf` mounted, type `R`, then `CHARSET`. *(Character set album)*
   - **Expect:** `Found CHARSET`, `Loading`, then `LOADED 1 ALBUMS`, then `> `.
   - Type `S`, then `1`. **Expect:** `CHARSET TEST (2026)`, `MZ700`, then the two tracks:
     ```
      1 !"#$%&'()*+,-./0123456789:;<=>?
      2 @ABCDEFGHIJKLMNOPQRSTUVWXYZ[\]^_
     ```
   - **Record** every character that shows as a different glyph from the one above, with its position. Take a screenshot if that's easier. The safe set in `albums.md` is updated from it.

**If the load fails,** record what you saw:

- **`Found` never appears.** The name padding is the first suspect: `TIN` may not match a name padded with `0D` where 4T writes `00` bytes. Try SHIFT+BREAK before resetting, as in "If it goes wrong" above.
- **A hang, with nothing after `↓ PLAY`.** mz800emu may not serve an `.mzf` to `TIN`. Note what the CMT shows.
- **`BAD TAPE - CATALOGUE EMPTIED`.** The file loaded but failed the catalogue's checks, which points at the builder's body layout. Keep the `.mzf` for a host-side comparison.
