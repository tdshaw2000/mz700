# Design

## Context

See proposal.md for why. The constraints come from `pascal/CLAUDE.md`, all confirmed on the MZ-700 unless marked:
- Globals are allocated from `FFFF` downwards in declaration order, with no gaps.
- Inside 4T, the space above the catalogue's code (End Address `8661`) is 31135 bytes for globals plus stack.
- `INCH` returns a key without ENTER: SPACE is 32. A held key repeats, and how it repeats is **unverified**.
- Only the first 10 characters of an identifier count.
- There is no string type: text lives in `ARRAY OF CHAR`.

## Goals / Non-Goals

**Goals:**
- Store only the characters entered.
- Make the stored bytes inspectable from inside the program.
- Change limits by editing `CONST`s alone.
- Keep the data one contiguous block, so tape storage stays a single `TOUT`.

**Non-Goals:**
- Editing or deleting albums.
- Compaction.
- Running standalone.

## Decisions

**Data layout.** The globals, declared in this order so they sit together:

```pascal
TEXTPOOL : ARRAY[1..POOLSIZE] OF CHAR;
POOLUSED : INTEGER;                       (* bytes used, 0..POOLSIZE *)
ALBUMSTART : ARRAY[1..MAXALBUMS] OF INTEGER;  (* pool position of album *)
ALBUMYEAR  : ARRAY[1..MAXALBUMS] OF INTEGER;
ALBUMCOUNT : INTEGER;
```

Two parallel arrays, rather than an array of records, keep each identifier simple. Album `i` runs from `ALBUMSTART[i]` up to `ALBUMSTART[i+1]-1`, or up to `POOLUSED` for the last album, so no length needs storing.

**The bytes of one album,** each length stored as `CHR(n)`:

```
[n]name [n]artist [t] [n]track1 ... [n]track_t
```

The track count `t` is written as a placeholder byte, then filled in once the tracks are entered. `ABBEY ROAD` / `THE BEATLES` / 2 tracks comes to 1+10 + 1+11 + 1 + 1+13 + 1+9 = **48 bytes**.

- **Alternative considered:** zero-terminated text instead of length bytes. Length bytes let the code skip a field without scanning it, and they show up clearly in the dump.

**Constants:**

| Constant | Value |
|---|---|
| `TITLELENGTH` | 32 |
| `MAXTRACKS` | 40 |
| `MAXALBUMS` | 200 |
| `POOLSIZE` | 18000 (first 20000; see the memory budget) |
| album-number digits and `L` width | 3 |
| track-number width in `S` | 2 |
| artist width in `L` | 13 |
| page length | 22 |

The new names must stay distinct within their first 10 characters. For example, a new `ALBUMNUMBERWIDTH` would clash with the existing `ALBUMNUMBERDIGITS`.

**Adding stays append-only.** `A` remembers `POOLUSED` before it starts. Before each byte is written, it checks for room. If the pool can't take the next field, `POOLUSED` goes back to the remembered value and the album is dropped. Cancelling (an empty name, artist or year) does the same. `ALBUMCOUNT` only increases once the album is complete.

**When it's full** (judgment call on #24, taken as recommended): the catalogue is full when `ALBUMCOUNT` = `MAXALBUMS`, or when the pool has fewer than 5 bytes free, the smallest possible album: a 1-character name and artist, their two length bytes, and a track-count byte. Generated albums average about 386 bytes, so the generator fills the 18000-byte pool at around 46 albums, and the 200-album branch can't be reached in a hand test. It stays in the code, as a plain check, untested by hand.

**Reading text back.** A procedure writes the field at a pool position, cut to a given width and optionally padded, and returns the position after it. `L` and `S` walk an album's bytes this way.

**Paging.** A global line counter and a stop flag. They're reset at the start of each command and again after each prompt is answered, so every page after a prompt (such as `M`'s dump after `DUMP FROM BYTE?`) is a full 22 lines. The pause line is written with `WRITELN` and stays on screen. It isn't counted in the 22, so a page plus its pause line plus the command or prompt lines above fits the 25-line screen. *Before* writing each line, the output routines call a procedure. If 22 lines are already shown since the last reset, it shows `-- SPACE FOR MORE --` and waits, then resets the counter; either way it then counts the line about to be written. So the pause only appears when another line follows. Exactly 22 lines (22 albums in `L`, or a 20-track album in `S` with its two header lines) end with no pause. In `M`, the summary lines count toward the index's first page, so a 22-album index does pause. The wait is for `INCH` to return a key other than `CHR(0)`, then for `CHR(0)` again (the key released). That `INCH` returns `CHR(0)` when no key is down comes from the manual (2.3.2.2), and hasn't been seen on the MZ-700, because the key probe prints nothing for `CHR(0)`, so it's **unverified**. SPACE continues, and anything else sets the stop flag, which the loops in `L`, `S` and `M` check. If a held key turns out to repeat with `CHR(0)` gaps, the "one page per press" scenario will fail in the manual test. The fix would then be a short delay loop after the key is released.

**`M`, the memory dump.**
- **Summary:** `ADDR(TEXTPOOL)` and `ADDR(ALBUMSTART)` in hex (`:4:H`, confirmed), with the used, free (`POOLSIZE` − `POOLUSED`) and total counts.
- **Index:** a paged line per album: number, start, year, and bytes. That's the next album's start minus this one's, or `POOLUSED` + 1 − start for the last album.
- **Dump:** a paged line per 8 bytes: the address in hex, each byte as 2 hex digits, then the characters. Bytes from 32 to 95 print as themselves, and anything else as `.`. So a length or count byte that happens to fall in that range shows as a character: a 32-character field's length byte shows as a space, and a 40-track count shows as `(`. That's intended, because it's what's stored, and `catalogue.md` says so for the tester. Whether `:2:H` prints exactly 2 hex digits is **unverified**; if it doesn't, the byte gets split into two nibbles by hand.

**Answers in `M`** (judgment calls on #24, taken as recommended):
- **Parsing:** `DUMP FROM BYTE?` and `GENERATE HOW MANY?` are parsed by hand, like the album number in `S`: digits only, with the digit count checked first. A byte position can have 5 digits (the pool is 18000), and 5 digits can exceed `MAXINT`. So before each digit is added, the parser checks that `VALUE` ≤ (`MAXINT` − digit) `DIV` 10, and rejects the answer if not.
- **Bad answers:** anything out of range shows `NO SUCH BYTE` or `BAD NUMBER` and skips that step.
- **The dump's end:** the dump stops at `POOLUSED`, not `POOLSIZE`.
- **Paging inside `M`:** a key other than SPACE ends only the current section (index or dump), so the generator can be reached without paging through a long index.

**The generator.** It has its own generator rather than 4T's `RANDOM`. The CPC manual's `RANDOM(0)` (2.3.6.1) fails on the MZ-700 build with error 2 (semi-colon expected) just after `RANDOM`, which suggests this build's `RANDOM` takes no parameter. What it returns is **unverified**. The replacement is the multiplicative generator `X := 171 X MOD 30269` (the first stage of Wichmann–Hill), worked out by Schrage's method as `171 (X MOD 177) − 2 (X DIV 177)`, adding 30269 if negative, so no intermediate value passes `MAXINT`. Its state is one global, `RANDOMSTATE`, set to a constant seed at start-up, so every run generates the same albums. That lets `catalogue.md` give exact expected counts, worked out with a host model. Each range takes `MOD`: lengths 1–32, years 1950–2025, tracks 0–40, and letters `A`–`Z`. Each album goes through the same append-and-roll-back code as `A`, so a full pool stops it cleanly.

**Memory budget, an estimate checked afterwards with `memprobe`:**
- **Measured (#30):** the catalogue compiled to End Address `B0E7`, far above the estimate below. A 20000-byte pool would have put the globals at `AE95`, over the code, so `POOLSIZE` came down to 18000. The globals then start at `B665`, leaving 1406 bytes for the stack.
- **The data (original estimate):** 20000 pool bytes + 2 × 200 × 2 index bytes + 4 = about 20.8 KB.
- **The code:** the new code and source text are expected to grow the End Address by 3–5 KB, to around `9900`.
- **What's left:** about 25 KB from there up to `FFFF`, so roughly 4–5 KB for the stack and margin.
- **If it's too tight:** lower `POOLSIZE`, a constant change.

## Risks / Trade-offs

- [The compiler's symbol table (default 1858) could overflow with many more identifiers, giving `No Table Space`.] → The `A` editor command raises it (manual 4.2.5). Recorded as a finding if it happens.
- [The source text grows inside 4T and uses memory too.] → Comments stay minimal. The End Address measures the combined cost.
- [Held-key repeat mechanism.] → See Paging above. The manual test includes a held SPACE.
- [Filling 20 KB by hand is impractical.] → The generator is the test tool for paging and pool-full. The manual test uses it.
- [The `L` artist column shrinks by one character (13).] → Needed for 3-digit album numbers in 39 columns. `S` still shows everything in full.
