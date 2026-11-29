# MZ-700 programs

Programs in various languages for a **stock Sharp MZ-700**, run in the **mz800emu** emulator (MZ-700 mode).

## Target machine

- Stock MZ-700: Z80, 64K RAM, 40×25 text display, no extras (no QD, no plotter-printer).
- Uses the Sharp character set, not ASCII. Lowercase and some symbols differ from what the host shows.

## Repo layout

One subdirectory per language. Each has its own `CLAUDE.md` with language-specific rules.

| Dir       | Language           | Status  |
|-----------|--------------------|---------|
| `pascal/` | Hisoft Pascal 4T   | active  |
| `basic/`  | BASIC              | planned |
| `asm/`    | Z80 assembly       | planned |

Within a language dir:

- `docs/` holds reference material (manuals etc.). **Committed.**
- `build/` holds generated output such as `.mzf` images. **Gitignored, never committed.**
- Programs: single-file programs sit flat in the language dir. Multi-file programs get their own subdir. The language's `CLAUDE.md` says which applies.
- Each program has a sibling `<name>.md` with its description and manual test steps.

Machine-wide reference material lives in a top-level `docs/` (committed). For example, `docs/Sharp_MZ-700_Owners_Manual_OCR.pdf` is the Sharp owner's manual: its Section 4 covers the memory map, bank switching and memory-mapped I/O. It has a text layer, so it can be searched (`pdftotext`). `docs/mz700-keyboard.gif` is the MZ-700 keyboard layout, showing each key's normal, shifted and GRAPH characters. It comes from <https://www.sharpmz.net/mz-700/usekbd.htm>.

Third-party binaries (e.g. the Hisoft Pascal 4T `.mzf`) are kept outside the repo.

## Host-side tools (`tools/`)

- Python 3, standard library only. Run as modules from the repo root, e.g. `python3 -m tools.pas2mzf`.
- Tests use `unittest`. Run all of them with `python3 -m unittest discover -s tools/tests -t .`
- `tools/tests/fixtures/` holds **unmodified** emulator saves used as byte-exact references. Never edit them. If a new reference is needed, add another save.
- `--copy-to` options exist because many Windows programs' file dialogs can't browse the WSL filesystem.

## Getting programs into the emulator

- Where possible, build a `.mzf` on the host and load it.
- Otherwise the user pastes source in with mz800emu's paste tool.
- **The user drives the emulator.** Never launch it. Hand over exact load/compile/run steps and wait for the user to report results.

## Testing

Global TDD rules apply, with these agreed adjustments:

- **Host-side tooling** (converters, build scripts) is under full TDD.
- **Z80 assembly** is unit tested on the host against a Z80 core. The harness will be chosen when `asm/` starts.
- **Native-only languages** (Pascal 4T, BASIC) have a **standing TDD waiver**. In its place, each program's `<name>.md` contains a manual test script ("load X, type Y, expect Z on screen"). The user runs it in the emulator **after the PR has been reviewed and merged** (see the review loop below). Any problem found is fixed in a new PR.

## Branches, PRs and review

This overrides the global "work on `main`" and "never push unless asked" rules for this repo:

- Every change goes on a branch and becomes a pull request. Claude may push PR branches, open draft PRs, mark them ready and merge them. **Claude never pushes `main` directly.**
- Merges are merge commits, never squash or rebase. The owner is told what shipped but doesn't merge.

### Review loop

Every PR is reviewed by the `reviewer` subagent (`.claude/agents/reviewer.md`) before it is marked ready or merged. A hook (`.claude/hooks/review_gate.py`) enforces this:

- It blocks opening a PR that isn't a draft.
- It blocks marking a PR ready or merging it until the pushed HEAD commit has passed review.
- It blocks merges that aren't merge commits of that exact commit, and it blocks auto-merge, `--admin` merges and merges through `gh api`.
- It blocks any Agent/Task dispatch whose description or prompt contains "review" (anywhere, so "preview" too) unless `subagent_type` is `reviewer`. Otherwise a stand-in reviewer's verdict would never be recorded. Reword unrelated dispatches.
- It fails closed. Any Bash command whose text looks like marking ready or merging (for example `gh pr ready` inside a heredoc) is checked as if it were the real thing. Write such text with the Edit tool instead. Any error inside the gate, such as a malformed hook event or git trouble, also blocks rather than letting the call through.
- It doesn't stop direct pushes to `main`.

The steps:

1. Finish the work, commit, push, and open the PR as a draft (`gh pr create --draft`).
2. Run the `reviewer` subagent with `subagent_type: "reviewer"` exactly. Give it the PR number and one line on what the change is for. Don't tell it what to conclude. Its verdict is recorded automatically when it stops.
3. **Blocking findings:** fix each one (test-first for host-side code), push, and run the reviewer again.
   - The hook allows 3 rounds with blocking findings. After the third, stop. Leave the PR open and unmerged, and tell the owner what is still blocking and why.
   - If you think a blocking finding is wrong, give the reviewer your evidence on the next round. It still counts as a round.
4. **Once it passes,** post the suggestions as one PR review with event `COMMENT` and one inline comment per suggestion. Use `gh api repos/{owner}/{repo}/pulls/<n>/reviews` with a `comments` array. Don't act on suggestions unless they are trivial.
5. **Judgment calls** take the reviewer's recommendation (the owner chose this). List each one, with the choice made, in the PR review body and in the message to the owner.
6. Wait for CI to be green on the reviewed commit (`gh pr checks <n> --watch`). Then `gh pr ready <n>` and `gh pr merge <n> --merge --match-head-commit <reviewed sha>`.
7. Tell the owner in plain words what shipped and which judgment calls were taken. For a native program, also hand over the manual test steps.

Limits, on purpose:

- The hook only runs inside Claude Code sessions, so a PR pushed by hand isn't reviewed.
- It checks the branch you are on, so mark ready and merge from the PR's own branch. `--match-head-commit` makes GitHub refuse a merge of any other head.
- It doesn't check CI; step 6 does.
- It guards against mistakes, not against an agent that edits its state.

### Launch folders

Start Claude Code sessions only from `mz700/`, `pascal/` or `pascal/catalogue/`. For a spec-driven program, start from its own folder, because the `openspec` CLI only finds the `openspec/` folder under the directory you start in.

- Claude Code reads `.claude/settings.json` (and so the hooks) **only from the folder the session starts in**. A session started in `pascal/` before it had its own settings ran with no gate, and `gh pr merge --admin` went straight to GitHub. *(Confirmed.)*
- Agents (`.claude/agents/`) *are* found in parent folders, so `reviewer` is available from any of the three. *(Confirmed.)*
- Each launch folder other than the root has a `.claude/settings.json` **symlink** to the root `.claude/settings.json`. In all three, `/hooks` lists the gate and `gh pr merge --admin 99999` is blocked. *(Confirmed.)*
- A test in `tools/tests/review/test_review_config.py` requires every `.claude/` folder below the root to have that symlink. A new spec-driven program (`openspec init` creates `.claude/`) therefore can't be added without the gate. To add a new launch folder, add the symlink and list it in `LAUNCH_FOLDERS` in that test.

Verdicts live in `.git/claude-review/`, one file per branch, and are never committed. Rounds are counted per commit reviewed. To start a branch's count again (only when the owner says so), run `rm .git/claude-review/<branch>.json`, writing any `/` in the branch name as `__`.

## Unverified behaviour

Legacy behaviour is established empirically, not from secondhand docs. Mark anything not yet confirmed in the emulator as **unverified** until it has been checked. One example is how the paste tool maps lowercase and symbols to the Sharp character set.
