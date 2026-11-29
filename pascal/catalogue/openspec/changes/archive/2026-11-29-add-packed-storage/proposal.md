# Proposal

## Why

Each album reserves its maximum size: 664 bytes for two 30-character fields and 20 tracks of 30, used or not. A typical album needs about 200 bytes, so around 70% of the catalogue's memory is padding, and it tops out at 20 albums. The owner wants the catalogue to hold a useful amount of data while still running inside 4T. As this is a learning project, the owner also wants to see the data as it's actually stored.

## What Changes

- **Packed storage.** All text goes into one character pool, each field with a length byte, appended album after album. A small index holds each album's start position in the pool and its year. Only the characters actually typed are stored.
- **New limits:**
  - 32 characters per field, set by the screen: the `S` header `NAME (YEAR)` is 32 + 7 = 39 columns
  - 40 tracks per album
  - 200 albums
  - a text pool of 18,000 bytes, sized for running inside 4T (first planned at 20,000, then lowered once the compiled code's size was measured)
- **Full pool:** an album that runs out of pool space partway through is dropped whole: `CATALOGUE FULL - ALBUM NOT ADDED`.
- **Paging:** `L`, and `S` for long track lists, pause after 22 lines with `-- SPACE FOR MORE --`. SPACE (owner's choice) shows the next page, and any other key stops. Uses `INCH`, confirmed by the key probe.
- **`M` (MEMORY DUMP)**, listed in help:
  - a summary: where the pool and index sit, and bytes and albums used
  - a paged index table
  - a paged hex-and-character dump of the pool from a chosen offset
  - a generator that adds a chosen number of albums with random-length names and artists, random years, and random track lists, for testing and for watching the pool fill (owner's choice)
- **The `L` line changes by one character.** Album numbers go up to 200, so they need 3 digits. To stay within 39 columns, the artist in `L` is cut to 13 characters instead of 14. `S` still shows everything in full.
- Everything else the user sees is unchanged: prompts, messages, the `S` layout, and cancelling.

**Out of scope:** editing or deleting albums (they would leave gaps in the pool), saving to tape, and the standalone build. The pool, its counter, the index and the album count do stay one contiguous block, so a later `TOUT` can save them in one call.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `catalogue`:
  - **Modified:** Command prompt, Help, Text length limit, Catalogue limit, Track count limit, List albums, Show an album.
  - **Added:** Paging, Memory summary, Pool dump, Test data generator.

## Impact

- `pascal/catalogue/catalogue.pas`: a new data layout and most procedures. The source and code grow, and the data area changes size.
- `pascal/catalogue/catalogue.md`: the manual test, with the generator used for the paging and pool-full steps.
- `pascal/memprobe.pas` and `memprobe.md`: mirror the new declarations, and re-run the RAM check.
- `pascal/CLAUDE.md`: the memory map, re-measured.
