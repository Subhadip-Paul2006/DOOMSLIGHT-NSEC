import json
from pathlib import Path
import subprocess
import sys
import unittest

GUARD = Path(__file__).with_name("guard.py")

class GuardTests(unittest.TestCase):
    def call(self, command, tool="Bash"):
        p = subprocess.run(
            [sys.executable, str(GUARD)], input=json.dumps({
                "tool_name": tool, "tool_input": {"command": command}
            }), text=True, capture_output=True, check=True,
        )
        return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] if p.stdout else None

    def test_secret_patterns(self):
        for command in ("cat .env", "Get-Content backend/.env.local",
                        "cat backup.env", "cat .env.example.bak", "cat .ENV"):
            with self.subTest(command=command):
                self.assertEqual("deny", self.call(command))

    def test_template_and_local_checks_are_allowed(self):
        for command in ("cat .env.example", "git diff --check", "python -m unittest"):
            with self.subTest(command=command):
                self.assertIsNone(self.call(command))

    def test_remote_writes(self):
        for command in ("git push", "git -C repo push origin main", "gh api -X POST repos"):
            with self.subTest(command=command):
                self.assertEqual("deny", self.call(command))
        self.assertEqual("deny", self.call("", "mcp__github__create_pull_request"))

    def test_invalid_input_fails_closed(self):
        p = subprocess.run([sys.executable, str(GUARD)], input="[]", text=True,
                           capture_output=True, check=True)
        self.assertEqual("deny", json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"])

if __name__ == "__main__":
    unittest.main()
