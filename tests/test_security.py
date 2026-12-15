#!/usr/bin/env python3
"""Offline regression checks using only synthetic values and disposable repositories."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SecurityTests(unittest.TestCase):
    def test_commit_checks_index(self):
        with tempfile.TemporaryDirectory() as work:
            def git(*args, check=True):
                return subprocess.run(["git", *args], cwd=work, check=check,
                                      text=True, capture_output=True)

            repo = Path(work)
            git("init", "-q")
            git("config", "core.hooksPath", str(ROOT / ".githooks"))
            git("config", "user.name", "Offline")
            git("config", "user.email", "test@example.invalid")
            (repo / "scripts").mkdir()
            shutil.copy(ROOT / "scripts/check_secrets.py", repo / "scripts")
            shutil.copy(ROOT / ".gitignore", repo)
            example = repo / ".env.example"
            sample = "synthetic" + "12345678"
            example.write_text("R2_SECRET_ACCESS_KEY=" + sample)
            git("add", ".env.example")
            example.write_text("R2_SECRET_ACCESS_KEY=\n")
            result = git("commit", "-qm", "blocked", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("credential assignment", result.stderr)
            self.assertNotIn(sample, result.stderr + result.stdout)
            git("add", ".env.example")
            git("commit", "-qm", "safe")
            (repo / "rclone.conf").write_text("test")
            git("check-ignore", "rclone.conf")
            git("add", "-f", "rclone.conf")
            result = git("commit", "-qm", "blocked", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("private filename", result.stderr)

    def test_flow_logs(self):
        with tempfile.TemporaryDirectory() as work:
            sample = "synthetic" + "12345678"
            env = dict(os.environ, HOME=work, GFLOW_BIN=shutil.which("python3"),
                       EXAMPLE_API_KEY=sample)
            child = """
import json, os, sys
assert 'EXAMPLE_API_KEY' not in os.environ
value = sys.argv[1]
print(json.dumps({'mediaId': 'abc', 'auth': {'access_token': value}}))
sys.stderr.write('Authorization: Bea')
sys.stderr.flush()
sys.stderr.write('rer ' + sys.argv[1] + '\\n')
print('https://example.invalid/?X-Amz-Signature=' + sys.argv[1], file=sys.stderr)
print('HTTP 403', file=sys.stderr)
"""
            safe = ROOT / "skills/gflow-safe/scripts/gflow-safe.mjs"
            result = subprocess.run(["node", safe, "-c", child, sample], env=env,
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 10)
            self.assertNotIn(sample, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["mediaId"], "abc")
            self.assertIn("HTTP 403", result.stderr)
            state = Path(work) / ".cache/gflow-safe/state.json"
            self.assertNotIn(sample, state.read_text())


if __name__ == "__main__":
    unittest.main()
