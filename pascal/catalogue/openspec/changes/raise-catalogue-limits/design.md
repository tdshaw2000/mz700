# Design

## Context

The v1 design (archived `2026-11-28-add-music-catalogue`) keeps every limit as a `CONST` and all data in one global record. The memory map in `pascal/CLAUDE.md` gives the space free above the catalogue's code (`End Address 8613`): 18925 bytes up to `CFFF` to plan against, and up to 28341 bytes if `D000`–`EFFF` is usable RAM (unverified).

## Goals / Non-Goals

**Goals:**
- Raise the limits by changing `CONST` values only, as v1 intended.
- Keep every line on screen within 39 columns and every command's output within the 25-line screen.

**Non-Goals:**
- Any change to the `L` layout.

## Decisions

**New values.**

| Constant | Before | After |
|---|---|---|
| `TITLELENGTH` | 20 | 30 |
| `MAXTRACKS` | 12 | 20 |
| `MAXALBUMS` | 10 | 20 |

These don't change: `ALBUMNUMBERDIGITS` and `NUMBERWIDTH` stay at 2 (20 albums is still 2 digits), and `LISTNAMEWIDTH` (16) and `LISTARTISTWIDTH` (14) stay as they are, since both fit within the larger `TITLELENGTH`.

**Data size.** An album takes 30 + 30 + 2 + 2 + 20 × 30 = 664 bytes, and the catalogue 2 + 20 × 664 = 13282. Even against the smaller 18925-byte figure, that leaves about 5.6 KB for the stack and for the code, which stays almost the same size because only constants change.
- **Alternative considered:** 38-character text, the most that fits the `S` header. That makes 16802 bytes and leaves only about 2 KB. Rejected as too tight while the `D000` question is open.

**Screen fit.**
- **`S` header:** `NAME (YEAR)` is at most 30 + 7 = 37 columns.
- **Artist line:** at most 30.
- **Track lines:** a 2-wide number, a space and the title, at most 33.
- **A 20-track album under `S`:** the echoed `> S` line, the `ALBUM NUMBER?` line, the header, the artist and 20 tracks make 24 lines, then the `> ` prompt. That's exactly 25 lines on a 25-line screen, with no margin. It fits only because the final `> ` has no newline, so `> S` is the top line.
- **`L` with 20 albums:** 20 lines plus the prompt.
- **Input isn't held to 39 columns, only output is.** `NAME? ` plus 30 characters is 36 columns and `ARTIST? ` plus 30 is 38, but `TRACK 20? ` plus 30 is 40. Typing beyond 30 characters, as the manual test does with long names, wraps onto the next line, as it already did in v1. The text is still cut to 30 characters.

**Where the data goes, and checking that region first.** Globals are allocated from RAM top (`FFFF` by default) downwards. So the 13282-byte catalogue occupies `CC1E`–`FFFF`, which includes `D000`–`EFFF`. On a stock MZ-700 that range is video RAM (`D000`–`DFFF`) and memory-mapped I/O (`E000`+). Whether 4T switches it to plain RAM while a program runs is unverified. v1's data only reached down to `F4D0`, so it never answered this.
- The memory map's "plan against 18925 bytes" assumed data sits below `D000`. That only holds if RAM top is lowered to `CFFF` at the loader. With the default RAM top, the data uses `D000`–`EFFF` first.
- **Decision: verify before raising the limits.** `memprobe.pas` gets the new limits and a RAM check. The owner runs it before the catalogue change. The check has to show the area holds data *while the program prints*, because that's what the catalogue does:
  - **Pattern:** each byte gets the low byte of its own address, and a second pass uses the complement. A constant fill couldn't catch two addresses that map to the same cell, or bits stuck at one value.
  - **Output between write and read:** after writing, the check prints and scrolls at least a full screen (25 lines), then reads back and compares. Video RAM reads back whatever was written, so an immediate read could pass even if `D000`–`DFFF` were still screen memory. Printing in between also catches 4T switching banks or writing there when it outputs.
  - **Report:** `RAM OK`, or the first bad address in hex, for each pass.
  - **Locals only:** the check's variables (address, loop counter, first bad address) live inside a procedure. Globals would move `COLLECTION`, and the probe must keep the catalogue's global layout.
- **If the check passes,** `D000`–`EFFF` is RAM under 4T. That's confirmed in `pascal/CLAUDE.md`, and the catalogue gets the new limits with the default loader answers.
- **If it fails,** the fallback is to answer the loader's RAM top prompt with `53247` (`CFFF`), so the globals sit below `D000`. **Unverified:** the CPC manual (0.2) defines the answer as the highest location *not* used, and the MZ-700 default puts the globals right up to `FFFF`, so the prompt's exact meaning here isn't confirmed. Either reading keeps the data below `D000`. The fallback would be tried, and its result recorded, before group 2. That's 18925 bytes for data plus stack, still enough for 13282. The load steps in `catalogue.md` would then say so. Choosing between the two is the owner's call once the result is in.
- **Alternative considered:** lowering RAM top from the start. Rejected because it adds a manual step to every load, and the check may show it's unnecessary.

**The RAM check covers 40 albums, more than the catalogue needs (owner's choice).** For the check, the probe sets `MAXALBUMS` to 40: 2 + 40 × 664 = 26562 bytes, `983E`–`FFFF`. One run then answers both whether 20 albums fit, and whether a later change could go to about 40. Memory allows that; the screen doesn't, without a paged `L`, because more than about 23 albums scroll the list off the top. That later change is out of scope here.
- After the check, task 2.3 sets the probe's `MAXALBUMS` back to 20, so it mirrors the catalogue again, as `memprobe.md` requires.

## Risks / Trade-offs

- [Writing to `D000`–`EFFF` while it's still video RAM or I/O could corrupt the screen, or make the I/O chips misbehave, during the probe's RAM check.] → It only runs in the emulator, and a reset fixes it. A failure is itself the answer, and it triggers the RAM top fallback.
- [The memory map in `pascal/CLAUDE.md` says to plan against 18925 bytes without saying RAM top must be lowered for that.] → This change corrects that wording with the probe result.
- [Typing 20 track titles and 20 albums by hand is slow.] → The manual test fills most albums with the quick path (no tracks), and fills one album to exactly 20 tracks.
- [A future text length over 37 would overflow the `S` header line.] → The design says so here. Raising `TITLELENGTH` past 37 needs a layout change.
