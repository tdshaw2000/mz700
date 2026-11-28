# Proposal

## Why

The v1 limits (20-character text, 12 tracks, 10 albums) were set before we knew how much memory was free. Real album titles and track listings often run past them. The memory probe now shows at least 18925 bytes free above the catalogue's code (`pascal/CLAUDE.md`, Memory map), so the limits can rise well within safe bounds.

## What Changes

- Names, artists and track titles hold up to **30** characters (from 20).
- An album holds up to **20** tracks (from 12).
- The catalogue holds up to **20** albums (from 10).
- The data grows from 2842 to 13282 bytes. Globals are placed from `FFFF` downwards, so the data will cover `CC1E`–`FFFF`, including `D000`–`EFFF`, normally video RAM and I/O. Whether that's usable under 4T is unverified, so the probe first checks the whole area with a write-and-read-back test. If it fails, setting RAM top to `CFFF` at the loader should still leave 18925 bytes, enough for the data (unverified: the prompt's meaning on the MZ-700 isn't confirmed).
- No change to the screen layout. `L` still cuts names to 16 and artists to 14 in a 39-column line, and album numbers stay at 2 digits. `S` now shows up to 30 characters.
- `memprobe.pas` gets the same limits, so it keeps measuring the catalogue's real layout, plus a RAM check over the catalogue's whole data area.

**Out of scope:** tape storage, editing or deleting albums, and layout changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`: Text length limit (20 to 30) and Catalogue limit (10 to 20) are modified. Track limit (12) is replaced by Track count limit (20), because OpenSpec can't rename its "Twelfth track" scenario in place.

## Impact

- `pascal/catalogue/catalogue.pas`: three `CONST` values.
- `pascal/memprobe.pas`: the same three `CONST` values.
- `pascal/catalogue/catalogue.md`: manual test steps for the new limits.
- `pascal/memprobe.md` and `pascal/CLAUDE.md`: expected sizes and the memory notes, re-measured after the owner's run.
