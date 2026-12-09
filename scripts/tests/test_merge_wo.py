"""Exercise the post-merge sync against real, local Git repositories."""
import contextlib
import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "merge_wo", Path(__file__).resolve().parents[1] / "merge_wo.py"
)
merge_wo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(merge_wo)


def git(repo, *args):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return result.stdout.strip()


@contextlib.contextmanager
def in_repo(repo):
    previous = Path.cwd()
    os.chdir(repo)
    try:
        yield
    finally:
        os.chdir(previous)


class FastForwardSyncTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[2] / "output" / "merge-sync-tests"
        root.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(dir=root))
        self.remote = self.root / "remote.git"
        self.publisher = self.root / "publisher"
        self.local = self.root / "local"
        git(self.root, "init", "--bare", "--initial-branch=main", str(self.remote))
        git(self.root, "clone", str(self.remote), str(self.publisher))
        git(self.publisher, "config", "user.name", "Fixture Author")
        git(self.publisher, "config", "user.email", "fixture@example.invalid")
        (self.publisher / "old.txt").write_text("original\n")
        (self.publisher / ".gitignore").write_text("ignored.txt\n")
        git(self.publisher, "add", ".")
        git(self.publisher, "commit", "-m", "Create fixture")
        git(self.publisher, "push", "origin", "main")
        git(self.root, "clone", str(self.remote), str(self.local))
        git(self.local, "config", "user.name", "Fixture Author")
        git(self.local, "config", "user.email", "fixture@example.invalid")

    def publish_removal(self):
        git(self.publisher, "rm", "old.txt")
        git(self.publisher, "commit", "-m", "Remove tracked fixture")
        git(self.publisher, "push", "origin", "main")

    def sync(self):
        merge_commit = git(self.publisher, "rev-parse", "HEAD")
        with in_repo(self.local):
            merge_wo.sync_main("main", merge_commit)

    def assert_stopped(self):
        with self.assertRaises(SystemExit) as error:
            self.sync()
        self.assertEqual(error.exception.code, 1)

    def test_clean_tracked_removal(self):
        self.publish_removal()
        self.sync()
        self.assertFalse((self.local / "old.txt").exists())
        self.assertEqual(git(self.local, "rev-parse", "HEAD"),
                         git(self.local, "rev-parse", "origin/main"))

    def test_narrow_fetch_refspec_still_fetches_base(self):
        git(self.local, "config", "remote.origin.fetch",
            "+refs/heads/other:refs/remotes/origin/other")
        self.publish_removal()
        self.sync()
        self.assertFalse((self.local / "old.txt").exists())
        self.assertEqual(git(self.local, "rev-parse", "HEAD"),
                         git(self.publisher, "rev-parse", "HEAD"))

    def test_unconfirmed_merge_stops(self):
        with patch.object(merge_wo, "run", return_value='{"state":"OPEN","mergeCommit":null}'):
            with self.assertRaises(SystemExit) as error:
                merge_wo.confirmed_merge("1")
        self.assertEqual(error.exception.code, 1)

    def test_dirty_checkout_stops(self):
        self.publish_removal()
        (self.local / "old.txt").write_text("local changes\n")
        before = git(self.local, "rev-parse", "HEAD")
        self.assert_stopped()
        self.assertEqual((self.local / "old.txt").read_text(), "local changes\n")
        self.assertEqual(git(self.local, "rev-parse", "HEAD"), before)

    def test_divergence_stops(self):
        (self.local / "local.txt").write_text("local\n")
        git(self.local, "add", "local.txt")
        git(self.local, "commit", "-m", "Local commit")
        before = git(self.local, "rev-parse", "HEAD")
        self.publish_removal()
        self.assert_stopped()
        self.assertEqual(git(self.local, "rev-parse", "HEAD"), before)

    def test_ahead_checkout_stops(self):
        (self.local / "local.txt").write_text("local\n")
        git(self.local, "add", "local.txt")
        git(self.local, "commit", "-m", "Local commit")
        before = git(self.local, "rev-parse", "HEAD")
        self.assert_stopped()
        self.assertEqual(git(self.local, "rev-parse", "HEAD"), before)

    def test_ignored_collision_stops(self):
        (self.local / "ignored.txt").write_text("local artifact\n")
        (self.publisher / "ignored.txt").write_text("tracked incoming file\n")
        git(self.publisher, "add", "-f", "ignored.txt")
        git(self.publisher, "commit", "-m", "Track incoming fixture")
        git(self.publisher, "push", "origin", "main")
        before = git(self.local, "rev-parse", "HEAD")
        self.assert_stopped()
        self.assertEqual((self.local / "ignored.txt").read_text(), "local artifact\n")
        self.assertEqual(git(self.local, "rev-parse", "HEAD"), before)


if __name__ == "__main__":
    unittest.main()
