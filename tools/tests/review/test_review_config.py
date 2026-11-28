"""Claude Code reads these files at session start, so they can't be run here. These tests pin
down the wiring between them: the settings call the hook, and the agent the hook expects exists.

Ported from retrohttp. Differences: hook commands find the repo with git rather than
$CLAUDE_PROJECT_DIR (sessions here start in subfolders), Agent and Task dispatches are gated,
and the CLAUDE.md checks follow this repo's gh-based wording. Launch folders other than the
root must link to the root settings.
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REPO_TOP_LEVEL = "$(git rev-parse --show-toplevel)"
GATED_TOOLS = [
    "mcp__github__update_pull_request",
    "mcp__github__create_pull_request",
    "mcp__plugin_gh_github__update_pull_request",
    "mcp__github__merge_pull_request",
    "mcp__github__enable_pr_auto_merge",
    "Bash",
    "Agent",
    "Task",
]
READ_ONLY_TOOLS = {"Read", "Grep", "Glob", "Bash"}
VERDICT_KEYS = ("commit", "blocking", "suggestions", "judgment_calls")
CLAUDE_FOLDER = ".claude"
SETTINGS_FILE = "settings.json"
ROOT_SETTINGS = ROOT / CLAUDE_FOLDER / SETTINGS_FILE
# Folders other than the root that sessions are started in.
LAUNCH_FOLDERS = ["pascal", "pascal/catalogue"]
# Never searched for .claude folders: git's own data and generated output.
SKIPPED_FOLDERS = {".git", "build"}


def nested_claude_folders():
    """Every .claude folder below the root, skipping ones inside another .claude folder
    (such as worktrees) and inside SKIPPED_FOLDERS."""
    found = []
    for path in ROOT.rglob(CLAUDE_FOLDER):
        relative_parts = path.relative_to(ROOT).parts
        inside_claude = CLAUDE_FOLDER in relative_parts[:-1]
        inside_skipped = SKIPPED_FOLDERS.intersection(relative_parts)
        if path.is_dir() and len(relative_parts) > 1 and not inside_claude and not inside_skipped:
            found.append(path)
    return found


def load_hooks():
    return json.loads((ROOT / ".claude/settings.json").read_text())["hooks"]


def load_reviewer():
    """(frontmatter as a dict of strings, body). The frontmatter is flat `key: value` lines."""
    text = (ROOT / ".claude/agents/reviewer.md").read_text()
    _, frontmatter, body = text.split("---", 2)
    fields = dict(
        line.split(":", 1) for line in frontmatter.strip().splitlines() if ":" in line
    )
    return {key.strip(): value.strip() for key, value in fields.items()}, body


def load_claude_md():
    return (ROOT / "CLAUDE.md").read_text()


def commands_for(hooks, event, tool):
    return [
        handler["command"]
        for group in hooks.get(event, [])
        if re.fullmatch(group["matcher"], tool)
        for handler in group["hooks"]
    ]


class HookSettingsTest(unittest.TestCase):
    def setUp(self):
        self.hooks = load_hooks()

    def test_the_gate_runs_before_every_way_of_opening_readying_or_merging_a_pr(self):
        for tool in GATED_TOOLS:
            with self.subTest(tool=tool):
                commands = commands_for(self.hooks, "PreToolUse", tool)

                self.assertTrue(
                    any("review_gate.py" in c and c.endswith(" gate") for c in commands)
                )

    def test_the_gate_does_not_run_on_unrelated_tools(self):
        self.assertEqual(commands_for(self.hooks, "PreToolUse", "Read"), [])

    def test_the_reviewers_verdict_is_recorded_when_it_stops(self):
        commands = commands_for(self.hooks, "SubagentStop", "reviewer")

        self.assertTrue(
            any("review_gate.py" in c and c.endswith(" record") for c in commands)
        )

    def test_hook_commands_find_the_repo_with_git_so_they_work_from_any_subfolder(self):
        handlers = [
            handler
            for event in ("PreToolUse", "SubagentStop")
            for group in self.hooks.get(event, [])
            for handler in group["hooks"]
        ]

        self.assertTrue(handlers)
        for handler in handlers:
            with self.subTest(command=handler["command"]):
                self.assertIn(REPO_TOP_LEVEL, handler["command"])
                self.assertNotIn("$CLAUDE_PROJECT_DIR", handler["command"])


class ReviewerAgentTest(unittest.TestCase):
    def setUp(self):
        self.frontmatter, self.body = load_reviewer()

    def test_the_reviewer_is_named_as_the_hook_expects(self):
        self.assertEqual(self.frontmatter["name"], "reviewer")

    def test_the_reviewer_cannot_edit_files(self):
        tools = {tool.strip() for tool in self.frontmatter["tools"].split(",")}

        self.assertLessEqual(tools, READ_ONLY_TOOLS)

    def test_the_reviewer_uses_the_sessions_model(self):
        self.assertEqual(self.frontmatter["model"], "inherit")

    def test_the_reviewer_is_told_the_verdict_format_the_hook_parses(self):
        for key in VERDICT_KEYS:
            with self.subTest(key=key):
                self.assertIn(f'"{key}"', self.body)


class LaunchFolderSettingsTest(unittest.TestCase):
    """Claude Code reads settings.json only from the folder a session starts in, though it finds
    agents in parent folders. Every other folder people start sessions in links to the root
    settings, so the gate can't silently be missing there."""

    def assert_links_to_root_settings(self, folder):
        settings = folder / CLAUDE_FOLDER / SETTINGS_FILE
        self.assertTrue(settings.is_symlink(), f"{settings} is not a symlink")
        self.assertEqual(settings.resolve(), ROOT_SETTINGS)

    def test_each_supported_launch_folder_links_to_the_root_settings(self):
        for folder in LAUNCH_FOLDERS:
            with self.subTest(folder=folder):
                self.assert_links_to_root_settings(ROOT / folder)

    def test_every_nested_claude_folder_links_to_the_root_settings(self):
        for folder in nested_claude_folders():
            with self.subTest(folder=str(folder.relative_to(ROOT))):
                self.assert_links_to_root_settings(folder.parent)


class ClaudeMdTest(unittest.TestCase):
    def setUp(self):
        self.text = load_claude_md()

    def test_claude_md_describes_the_review_loop(self):
        self.assertIn("### Review loop", self.text)

    def test_claude_md_says_how_to_reset_a_branchs_review_rounds(self):
        self.assertIn("rm .git/claude-review/", self.text)

    def test_claude_md_says_claude_merges_with_a_merge_commit_of_the_reviewed_head(self):
        self.assertNotIn("Never merge", self.text)
        self.assertIn("gh pr merge <n> --merge --match-head-commit", self.text)

    def test_claude_md_says_slashes_in_branch_names_become_double_underscores(self):
        self.assertIn("writing any `/` in the branch name as `__`", self.text)
