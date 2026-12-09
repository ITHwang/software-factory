"""Exercise the shared hygiene CLI against isolated Git histories."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "hygiene.py"
FIXTURES = SCRIPT.parents[1] / "output" / "hygiene-tests"
MIB = 1024 * 1024


class HygieneTest(unittest.TestCase):
    def setUp(self):
        FIXTURES.mkdir(parents=True, exist_ok=True)
        self.folder = Path(tempfile.mkdtemp(dir=FIXTURES))
        self.repo = self.folder / "repo"
        self.repo.mkdir()
        self.env = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
        }
        self.git("init", "--quiet")
        self.git("config", "user.name", "Hygiene checker fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.title = self.folder / "title.txt"
        self.body = self.folder / "body.md"
        self.title.write_text("Reviewed change\n", encoding="utf-8")
        self.body.write_text("Description of the change.\n", encoding="utf-8")
        self.tracked = self.repo / "tracked.txt"
        self.tracked.write_text("baseline\n", encoding="utf-8")
        self.base = self.commit("Base")

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            check=True,
            capture_output=True,
            text=True,
            env=self.env,
        ).stdout.strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-m", message)
        return self.git("rev-parse", "HEAD")

    def check(self, expected_status):
        result = subprocess.run(
            [
                sys.executable, "-I", str(SCRIPT), "--repo", str(self.repo),
                "--base", self.base, "--pr-title", str(self.title),
                "--pr-body", str(self.body),
            ],
            capture_output=True,
            text=True,
            env=self.env,
        )
        diagnostics = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected_status, diagnostics)
        return diagnostics

    def test_clean_change_passes(self):
        self.tracked.write_text("ready\n", encoding="utf-8")
        tip = self.commit("Clean content")
        self.assertIn(f"Checked {tip[:12]}", self.check(0))

    def test_credential_removed_by_later_commit_still_blocks(self):
        synthetic_token = "gh" + "p_" + ("aB7" * 12)
        self.tracked.write_text(synthetic_token + "\n", encoding="utf-8")
        introduced = self.commit("Introduce synthetic credential")
        self.tracked.write_text("public content\n", encoding="utf-8")
        self.commit("Remove synthetic credential")

        diagnostics = self.check(1)
        self.assertIn(f"FAIL commit {introduced[:12]}: possible credential", diagnostics)
        self.assertNotIn("FAIL final change", diagnostics)
        self.assertNotIn(synthetic_token, diagnostics)

    def test_session_link_in_pr_body_blocks(self):
        session_link = "https://chatgpt.com/codex/tasks/" + "task_fixture123"
        self.body.write_text(session_link + "\n", encoding="utf-8")

        diagnostics = self.check(1)
        self.assertIn("FAIL PR body: possible agent session link", diagnostics)
        self.assertNotIn(session_link, diagnostics)

    def test_large_file_at_review_threshold_requires_owner_review(self):
        with (self.repo / "review.bin").open("wb") as file:
            file.truncate(MIB)
        self.commit("File at owner review threshold")
        self.assertIn("OWNER REVIEW final change", self.check(0))

    def test_hard_size_limit_and_unintended_artifact_block(self):
        with (self.repo / "limit.bin").open("wb") as file:
            file.truncate(50 * MIB)
        (self.repo / "editor.tmp").write_text("temporary\n", encoding="utf-8")
        self.commit("Hard size limit and unintended artifact")

        diagnostics = self.check(1)
        self.assertIn("limit is below 50 MiB", diagnostics)
        self.assertIn("unintended artifact", diagnostics)


if __name__ == "__main__":
    unittest.main()
