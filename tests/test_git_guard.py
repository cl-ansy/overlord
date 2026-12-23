import json
import os
import subprocess
import tempfile
import unittest

GUARD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "home/.claude/git-guard.sh")
TRAILER = "Co-Authored-By: Claude <noreply@anthropic.com>"
LINE = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"


def decision(command, cwd="/"):
    result = subprocess.run([GUARD], input=json.dumps({"tool_input": {"command": command}, "cwd": cwd}),
                            capture_output=True, text=True, check=True)
    if not result.stdout:
        return None
    return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]


class InlineAttributionTest(unittest.TestCase):
    def test_denies(self):
        commands = {
            "trailer in its own -m": f'git commit -m "Fix it" -m "{TRAILER}"',
            "trailer in a multi-line message": f'git commit -m "Fix it\n\n{TRAILER}"',
            "trailer with a model name": 'git commit -m "Fix it\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"',
            "trailer with no email": 'git commit -m "Fix it\n\nCo-Authored-By: Claude"',
            "trailer in lower case": f'git commit -m "Fix it\n\n{TRAILER.lower()}"',
            "message in a heredoc": f"git commit -F - <<'E'\nFix it\n\n{TRAILER}\nE",
            "chained commit with -C": f'pnpm test && git -C "/a b/c" commit -m "Fix it\n\n{TRAILER}"',
            "commit in a condition": f'if true; then git commit -m "Fix it\n\n{TRAILER}"; fi',
            "PR body": f'gh pr create --title "Fix it" --body "Why\n\n{LINE}"',
            "PR body without the link": 'gh pr create --title "Fix it" --body "Generated with Claude Code"',
            "PR edit": f'gh pr edit 12 --body "Why\n\n{LINE}"',
        }
        for name, command in commands.items():
            with self.subTest(name):
                self.assertEqual(decision(command), "deny")

    def test_allows(self):
        commands = {
            "plain commit": 'git commit -m "Fix it"',
            "another co-author": 'git commit -m "Fix it\n\nCo-Authored-By: Ada <ada@example.com>"',
            "a person called Claude": 'git commit -m "Fix it\n\nCo-Authored-By: Claude Monet <monet@example.com>"',
            "log search": f"git log --grep '{TRAILER}'",
            "search for both": f"grep -r 'git commit.*{TRAILER}' .",
            "note about it": f"echo '{LINE}' > note.md",
        }
        for name, command in commands.items():
            with self.subTest(name):
                self.assertIsNone(decision(command))


class FileAttributionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="git guard ")
        self.addCleanup(self.tmp.cleanup)
        for name, text in {"bad.md": f"Why\n\n{LINE}\n", "good.md": "Why\n"}.items():
            with open(os.path.join(self.tmp.name, name), "w") as file:
                file.write(text)

    def test_denies(self):
        path = os.path.join(self.tmp.name, "bad.md")
        commands = {
            "quoted --body-file": f'gh pr create --title "Fix it" --body-file "{path}"',
            "--body-file=": f'gh pr edit 12 --body-file="{path}"',
            "-F relative to the cwd": "gh pr create --title x -F bad.md",
            "commit --file": "git commit --file bad.md",
            "commit -aF": "git commit -aF bad.md",
        }
        for name, command in commands.items():
            with self.subTest(name):
                self.assertEqual(decision(command, self.tmp.name), "deny")

    def test_allows_a_clean_file(self):
        self.assertIsNone(decision("git commit -F good.md", self.tmp.name))

    def test_allows_a_missing_file(self):
        self.assertIsNone(decision("git commit -F missing.md", self.tmp.name))


class PublishTest(unittest.TestCase):
    def test_asks(self):
        for command in ("git push", "git -C /a push origin main", "gh pr create --fill", "gh pr merge 12"):
            with self.subTest(command):
                self.assertEqual(decision(command), "ask")


if __name__ == "__main__":
    unittest.main()
