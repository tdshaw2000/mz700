# Proposal

## Why

The repo's only Pascal program so far is hello world. A small music catalogue exercises records, arrays and keyboard input in Hisoft Pascal 4T on the MZ-700. It is also a base to grow later: a nicer screen interface and saving to tape.

## What Changes

- New program `pascal/catalogue/catalogue.pas`: an in-memory music catalogue driven by single-letter commands at a prompt.
- An album has a name, an artist, a year and a track listing.
- Commands: `A` add an album, `L` list albums, `S` show one album's tracks, `H` help, `Q` quit.
- Fixed limits: 10 albums, 12 tracks per album, 20-character names, artists and track titles. They are expected to rise later.
- Clear messages instead of crashes for a full catalogue, a full album, an unknown command, a bad year and a bad album number.
- New `pascal/catalogue/catalogue.md`: description, loading steps and the manual test script.

**Out of scope:** editing or deleting albums or tracks, sorting or searching, a full-screen text interface, and saving or loading on tape. Data lasts only until the program ends.

## Capabilities

### New Capabilities

- `catalogue`: keeping a list of albums (name, artist, year, tracks) in memory, and the command prompt for adding, listing and showing them.

### Modified Capabilities

None.

## Impact

- New files only, under `pascal/catalogue/`. No host-side tool changes: the existing `pas2mzf` converter builds the tape file.
- Memory: the data is 2842 bytes (about 2.8 KB), within the roughly 20 KB the manual says is left for program and data. Whether that figure holds on the MZ-700 build is unverified.
