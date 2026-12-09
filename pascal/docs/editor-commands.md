# Hisoft Pascal 4T editor commands

Taken from Section 4 of the CPC464 manual (`Hisoft_Pascal_4T_Manual_(English).pdf`). Status markers:

- **Confirmed**: seen working on 4T 1.5 for the MZ-700 in mz800emu.
- **Confirmed (qualifier)**: seen working, but it behaves differently from the manual as the qualifier and the row say (for example `X`, start only).
- **CPC**: specific to the Amstrad, so likely different or missing on the MZ-700.
- *Unmarked*: described in the manual but not yet tried on the MZ-700.

## Arguments

Commands take up to four arguments, `n,m,f,s`, separated by commas: two line numbers (1–32767) and two strings (up to 20 characters).

**The editor remembers the last arguments given to any command and reuses them when you leave any out.** Always give arguments explicitly. For example, bare `I` after `D1,32767` inserts one line at line 1 and then exits. *(Confirmed)* The manual's `Y`, which should show the remembered values, does nothing on the MZ-700 (see below).

## Editor commands (at the `>` prompt)

| Cmd | Form | Does | Status |
|---|---|---|---|
| *(number)* | `n text` | Enters or replaces line `n`. `n` on its own deletes it. | Confirmed |
| `I` | `I n,m` | Insert mode: auto-numbers from `n` in steps of `m`. PC SHIFT+ESC exits. | Confirmed |
| `L` | `L n,m` | Lists lines `n`–`m`, 24 at a time. Defaults to the whole text. | Confirmed |
| `D` | `D n,m` | Deletes lines `n`–`m`. Both arguments are required. | Confirmed |
| `M` | `M n,m,d` | Moves lines `n`–`m` to just before line `d`. | |
| `N` | `N n,m` | Renumbers everything, starting at `n` in steps of `m`. | |
| `F` | `F n,m,f,s` | Finds string `f` in lines `n`–`m` and opens that line for editing. `s` is the replacement string. | |
| `E` | `E n` | Edits line `n`, with the sub-commands below. | |
| `C` | `C n` | Compiles, starting at line `n` (default: the first line). `Y` at `Run?` runs the program. | Confirmed |
| `R` | `R` | Runs the last compiled code, as long as the source hasn't grown since. On the MZ-700 it **hung the machine** after a run of the catalogue had ended at `Q` (`689b2d6`, development build): only a reset got out of it. Why is **unknown**. `C` then `Y` reran the same program without trouble. | |
| `A` | `A` | Changes the defaults: symbol table size (1858 at start) and the translate stack address. | |
| `T` | `T n` | Translate: compiles from line `n` and asks `Ok?`. `Y` moves the code to just after the runtimes, which destroys the compiler, and saves runtimes plus code to tape as a standalone program named after the remembered find string. The manual says any other key cancels safely (4.2.5). That cancel path is **unverified**: only `Y` has been tried. On the MZ-700 the file is an MZF with type `B0`, loading and executing at `1200`. The monitor's `L` loads and runs it. Set the name with a harmless command, e.g. `L1,1,NAME`. Reload 4T afterwards. | Confirmed |
| `P` | `P n,m,s` | Saves lines `n`–`m` to tape under the name `s`. | Confirmed |
| `G` | `G,,s` | Loads text file `s` from tape. It is appended to any text already there, then renumbered from 1 in steps of 1. | Confirmed |
| `V` | `V,,s` | Compares tape file `s` with the text in memory. | |
| `S` | `S n` | Tape speed: `S1` is fast, `S` alone is normal. | |
| `Z` | `Z n,m` | Lists to the printer. | |
| `H` | `H` | Help screen. | |
| `Q` | `Q,,d` | Changes the argument separator to `d` (not a space). | |
| `U` | `U` | Shows the last line number. | |
| `Y` | `Y` | The manual says it shows the remembered arguments: separator, line range, find and replace strings. On the MZ-700 it does nothing (owner, several tries). The arguments are still remembered: `T` used a find string set by `L`. | Confirmed (does nothing) |
| `X` | `X` | The manual says it shows the text start and end addresses in hex. On the MZ-700 it shows only the start, `62B0`, the same with the catalogue loaded and with an empty buffer. | Confirmed (start only) |
| `W` | `W` | Switches between 40 and 80 columns. The MZ-700 is 40-column only. | CPC |
| `\|` | `\|cmd` | Runs ROM commands. | CPC |

## `E` (edit line) sub-commands

| Key | Does |
|---|---|
| SPACE / DEL | Moves the pointer right / left. |
| TAB | Moves the pointer to the next tab stop. |
| ENTER | Ends the edit and keeps the changes. |
| `Q` | Ends the edit and discards the changes. |
| `R` | Reloads the original line. |
| `L` | Lists the rest of the line. |
| `K` | Deletes the character at the pointer. |
| `Z` | Deletes from the pointer to the end of the line. |
| `I` | Inserts at the pointer until ENTER. |
| `X` | Jumps to the end of the line and inserts. |
| `C` | Overwrites characters until ENTER. |
| `F` / `S` | Finds the next match / replaces it and finds the next. |

The CPC manual also describes SHIFT+cursor-key screen editing with the COPY key. **CPC:** the MZ-700 has no COPY key.

## Compile and run prompts

- After `C`, `Run?` appears. `Y` runs the program; any other key returns to the editor. *(Confirmed)*
- On an error the listing stops at `*ERROR*`. `E` edits the offending line, `P` edits the previous line, and any other key carries on.
- To interrupt a listing or a run, press any key. Then ESC aborts, and any other key resumes. On the MZ-700 the ESC equivalent for this is unverified; PC SHIFT+ESC is confirmed only for leaving `I` mode.
