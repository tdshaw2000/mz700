# Design

## Context

See proposal.md for the motivation. What the design relies on, all *Confirmed* in `pascal/CLAUDE.md` ("Tape data", "Memory map"):

- Globals are allocated downwards from `FFFF` in declaration order, with no gaps. The catalogue's persistent data is therefore one contiguous block:

  ```
  FFFF +---------------------------+
       | TEXTPOOL, unused part     |   not saved
       +---------------------------+  ADDR(TEXTPOOL) + POOLUSED
       | TEXTPOOL, used part       |
  B9B0 +---------------------------+  ADDR(TEXTPOOL)
       | POOLUSED      2           |
       | ALBUMSTART  400           |
       | ALBUMYEAR   400           |
  B68C | ALBUMCOUNT    2           |  ADDR(ALBUMCOUNT)  <- save from here
       +---------------------------+
       | working globals (39)      |   ENTRY, RANDOMSTATE, ... not saved
  B665 +---------------------------+
  ```

- `TOUT(NAME, START, SIZE)` and `TIN(NAME, START)` take an 8-character `ARRAY OF CHAR` name. A named string `CONST` works as the name. `TIN` takes the size from the tape. A round trip of `B68C`–`FFFF` came back byte for byte.
- `TIN` loads straight into the live variables. There is no staging buffer, and only about 1406 bytes of stack sit between the End Address (`B0E7`) and the lowest global.

## Goals / Non-Goals

**Goals:**
- One `TOUT` and one `TIN` per command, with no buffers.
- As little new code as possible, given the stack headroom.
- Keep the layout assumption in one place and explain it in `catalogue.md`.

**Non-Goals:**
- Protecting against a tape bigger than the block (see Risks).
- A version or limits field on the tape. The range checks cover the cases that matter (see Decisions).

## Decisions

**1. Save from `ADDR(ALBUMCOUNT)`, of `ADDR(TEXTPOOL) - ADDR(ALBUMCOUNT) + POOLUSED` bytes.**
- **Why:** this saves 804 bytes plus only the used part of the pool, so an empty catalogue makes a short tape. Both addresses are negative integers, but their difference is a small positive number, so nothing overflows.
- **Where:** the two expressions live in two small functions (start and size). Those are the only places that know the layout.
- **The rule:** a comment-free `VAR` block can't explain itself, so `catalogue.md` states it: these five variables must stay declared first, in this order.
- **Alternative: wrap the data in one `RECORD`.** Clearer, but it means a refactor touching every access. The owner chose to keep the variables.
- **Alternative: one `TOUT` per variable with `SIZE()`.** Needs no layout knowledge, but writes five tape files and always the whole 18000-byte pool.

**2. The name is read with the existing `READTEXT` into the existing `ENTRY`, then copied into an 8-character array.** A `TYPE TAPENAME=ARRAY[1..TAPENAMELENGTH] OF CHAR` is padded with spaces. An empty line gives the `CONST` default `DEFAULTTAPENAME`, `MUSICCAT`. The prompt is built from the same constant, `WRITE('FILE NAME (',DEFAULTTAPENAME,')? ')`, so the two can't drift apart. This reuses input code that's already there, and the only new storage is the 8-character array, held as a local. Short names rely on 4T's header routine turning the padding spaces into `0D`. That's confirmed from the binary. That a padded name such as `ROCK` then shows as `WRITING ROCK`, and that `TIN` finds it again, is **unverified**: the probe only used a full 8-character name. The Tape file name scenarios settle it.

**3. The check after a load:**
- `ALBUMCOUNT` is in 0..`MAXALBUMS`
- `POOLUSED` is in 0..`POOLSIZE`
- if there are albums: `ALBUMSTART[1] = 1`, each start is greater than the one before, and the last start leaves room for the smallest album: last start + `SMALLESTALBUM` − 1 ≤ `POOLUSED`
- with no albums, `POOLUSED = 0`

On failure, `ALBUMCOUNT` and `POOLUSED` are set to 0. That's all it takes to empty the catalogue, as at start-up.

- **The checks must be nested, not combined.** 4T's `AND` isn't documented as short-circuit, and range checking is on by default. So the loop over `ALBUMSTART[2..ALBUMCOUNT]` runs only inside an `IF` that has already found `ALBUMCOUNT` in range. Otherwise `PROBEDAT`'s negative count would index out of range and stop the program instead of showing `BAD TAPE`.
- **Why this is enough:** it rejects files that aren't catalogues. The tape probe's `PROBEDAT` gives `ALBUMCOUNT = 8D8C`, which is negative.
- **Tapes from another build:** counted from `ALBUMCOUNT`, the offsets are `ALBUMYEAR` +2, `ALBUMSTART` +402, `POOLUSED` +802 and `TEXTPOOL` +804, whatever `POOLSIZE` is. A `POOLSIZE` change only moves the base. So an old tape whose `804 + POOLUSED` fits the new block loads correctly. One that doesn't fit overruns `FFFF` during `TIN`, before the check runs. That's the same unguarded risk as an oversized foreign file. A `MAXALBUMS` change moves every field after `ALBUMYEAR` (`ALBUMSTART` sits at 2 + 2 × `MAXALBUMS`), so it's usually rejected, but not always. `MAXTRACKS` and `TITLELENGTH` don't affect the layout at all.
- **What it doesn't catch:** a block that passes but holds corrupt field lengths inside the pool. Walking every field would cost much more code, for a case that needs a damaged tape.

**4. The command letters, `W` and `R`, become `CONST`s,** like the existing command letters, and `SHOWHELP` builds its lines from them.

**5. No confirmation before `R` replaces the albums** (owner's choice). The help and the spec say so.

**6. `POOLSIZE` drops from 18000 to 14500, in the same change.** Review of the first implementation found that the stack-headroom risk below was certain, not just possible:
- Inside 4T the source text sits in memory below the code. The tape commands add 1685 bytes of tokenised text (measured with `pas2mzf`), plus about 1180 bytes of code. That's estimated from earlier builds, which have 0.70 bytes of code per byte of text.
- That puts the End Address near `BC18`, past the lowest global at `B665`.
- A 14500-byte pool moves every global up 3500 bytes: `ALBUMCOUNT` to `C438`, `TEXTPOOL` to `C75C`, and the lowest global to `C411`. That leaves an estimated 2041 bytes of stack, against the 1406 known to work.
- The figures in "Context" above are the 18000-byte ones. The block offsets don't change.
- **The manual test changes with it.** At 14500 the generator fills the pool at 40 albums, so `L` can't reach a second pause. The Held SPACE scenario moves to `M`'s pool dump, and Stop on another key uses `L`'s first pause. The Memory summary figure becomes 14452 free.
- **`PROBEDAT` must be saved again** by the updated tape probe (15304 bytes from `C438`) before the bad-tape step. The old 18804-byte file would overrun `FFFF`.
- **Reversible:** once the real End Address is measured, `POOLSIZE` can rise again as far as the headroom allows. That needs only the `CONST`, the two probes and the figures in the docs. No catalogue tapes exist yet.

## Risks / Trade-offs

- **A tape bigger than the block** (`TIN` trusts the size on the tape) → it would load past `FFFF` and wrap into low memory, which probably crashes the machine. *Mitigation:* none in code. `catalogue.md` warns that only `R` files made by `W` should be loaded. It isn't worth adding a format with its own header for this.
- **A tape shorter than 804 bytes** → `TIN` overwrites only the start of the index, and the rest keeps what was in memory. The mix of tape and memory can pass the check. *Mitigation:* none in code. It needs a foreign file, which the same `catalogue.md` warning covers.
- **Stack headroom** → the new code moves the End Address up from `B0E7` into the space of about 1406 bytes below the globals. If the program then stops with `Out of RAM`, or misbehaves, *mitigation:* lower `POOLSIZE`. That moves the block's base, so `memprobe.pas` and `tapeprobe.pas` must be updated to match. Old tapes keep their offsets: one that fits the smaller block still loads correctly, but a nearly full one would overrun `FFFF` (decision 3). So lower `POOLSIZE` before any real catalogue tapes exist, or tell the owner which old tapes are too big to load.
- **A wrong name, or SHIFT+BREAK during `TIN`** → behaviour **unverified**. The probe saw neither. The manual test records what happens, and a follow-up change handles it if it's bad.
- **A load emptied by the check loses the albums that were in memory** → that's accepted, because `R` replaces them anyway (decision 5).

## Migration Plan

There are no existing tapes, so nothing needs migrating. After any later change to the persistent variables, old tapes need thought:
- **A `POOLSIZE` change:** see decision 3. Old tapes that fit still load, and bigger ones overrun.
- **A `MAXALBUMS` change, or a different declaration order:** the check usually rejects old tapes with `BAD TAPE - CATALOGUE EMPTIED`, but it can't guarantee to.

Such a change should say in its own proposal what happens to existing tapes.
