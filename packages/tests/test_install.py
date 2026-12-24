import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

from stream import install


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "repo"
        self.config = self.root / "config"
        (self.repo / ".agents/skills/one").mkdir(parents=True)
        (self.repo / ".claude/agents").mkdir(parents=True)
        (self.repo / ".claude/agents/two.md").write_text("agent")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def install(self):
        quiet = io.StringIO()
        with contextlib.redirect_stdout(quiet):
            with contextlib.redirect_stderr(quiet):
                return install.install(self.repo, self.config)

    def test_links_and_can_run_again(self):
        self.assertEqual(self.install(), 0)
        self.assertEqual(self.install(), 0)
        self.assertTrue((self.config / "skills/one").is_symlink())
        self.assertTrue((self.config / "agents/two.md").is_symlink())

    def test_never_replaces_what_is_there(self):
        (self.config / "skills/one").mkdir(parents=True)
        self.assertEqual(self.install(), 1)
        self.assertFalse((self.config / "skills/one").is_symlink())
        self.assertTrue((self.config / "agents/two.md").is_symlink())

    def test_refuses_a_worktree(self):
        git = ["git", "-C", str(self.repo), "-c", "user.name=test"]
        git += ["-c", "user.email=test@example.com"]
        git += ["-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-qm", "one"], check=True)
        worktree = self.root / "worktree"
        subprocess.run(
            git + ["worktree", "add", "-q", "--detach", str(worktree)],
            check=True,
        )
        self.repo = worktree
        self.assertEqual(self.install(), 1)
        self.assertFalse(self.config.exists())


if __name__ == "__main__":
    unittest.main()
