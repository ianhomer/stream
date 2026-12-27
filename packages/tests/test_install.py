import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import agent, install


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / "repo"
        self.config = self.root / "config"
        self.app_config = self.root / "app"
        self.marker = agent.workflow_protection(self.app_config)
        (self.repo / ".agents/skills/one").mkdir(parents=True)
        (self.repo / ".claude/agents").mkdir(parents=True)
        (self.repo / ".claude/agents/two.md").write_text("agent")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def install(self, mode="stream", protect=None):
        quiet = io.StringIO()
        with contextlib.redirect_stdout(quiet):
            with contextlib.redirect_stderr(quiet):
                code = install.install(
                    self.repo, self.config, mode, self.app_config, protect
                )
        self.output = quiet.getvalue()
        return code

    def test_links_and_can_run_again(self):
        self.assertEqual(self.install(), 0)
        self.assertEqual(self.install(), 0)
        self.assertTrue((self.config / "skills/one").is_symlink())
        self.assertTrue((self.config / "agents/two.md").is_symlink())

    def test_leaves_workflows_unprotected(self):
        self.assertEqual(self.install(), 0)
        self.assertFalse(self.app_config.exists())
        self.assertNotIn("Workflow", self.output)

    def test_protection_stays_until_turned_off(self):
        for protect in (True, None):
            self.assertEqual(self.install(protect=protect), 0)
            self.assertTrue(self.marker.exists())
            self.assertIn("Workflow protection is on", self.output)
        self.assertEqual(self.install(protect=False), 0)
        self.assertFalse(self.marker.exists())
        self.assertIn("Workflow protection is off", self.output)

    def test_protection_is_off_unless_asked_for(self):
        for argv, protect in (
            ([], None),
            (["--protect-workflows"], True),
            (["--no-protect-workflows"], False),
        ):
            with self.subTest(argv):
                with mock.patch.object(install, "install") as installed:
                    install.main(argv, self.repo)
                self.assertIs(installed.call_args.kwargs["protect"], protect)

    def test_standalone_leaves_out_the_stream_skill(self):
        (self.repo / ".agents/skills/stream").mkdir()
        self.assertEqual(self.install("standalone"), 0)
        self.assertTrue((self.config / "skills/one").is_symlink())
        self.assertFalse((self.config / "skills/stream").exists())

    def test_switching_modes_adds_and_removes_stream(self):
        (self.repo / ".agents/skills/stream").mkdir()
        link = self.config / "skills/stream"
        self.assertEqual(self.install(), 0)
        self.assertTrue(link.is_symlink())
        self.assertEqual(self.install("standalone"), 0)
        self.assertFalse(link.is_symlink())

    def test_standalone_keeps_a_stream_that_is_not_ours(self):
        (self.repo / ".agents/skills/stream").mkdir()
        (self.config / "skills/stream").mkdir(parents=True)
        self.assertEqual(self.install("standalone"), 1)
        self.assertTrue((self.config / "skills/stream").is_dir())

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
        self.assertEqual(self.install(protect=True), 1)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.app_config.exists())


if __name__ == "__main__":
    unittest.main()
