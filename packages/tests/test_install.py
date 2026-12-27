import contextlib
import io
import subprocess
import tempfile
import tomllib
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
        self.settings = agent.config_file(self.app_config)
        (self.repo / ".agents/skills/one").mkdir(parents=True)
        (self.repo / ".claude/agents").mkdir(parents=True)
        (self.repo / ".claude/agents/two.md").write_text("agent")
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)

    def install(self, mode="stream", protect=None, comment=None, teams=None):
        quiet = io.StringIO()
        with contextlib.redirect_stdout(quiet):
            with contextlib.redirect_stderr(quiet):
                code = install.install(
                    self.repo,
                    self.config,
                    mode,
                    self.app_config,
                    protect,
                    comment,
                    teams,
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
            self.assertTrue(self.saved()["protect_workflows"])
            self.assertIn("Workflow protection is on", self.output)
        self.assertEqual(self.install(protect=False), 0)
        self.assertFalse(self.saved()["protect_workflows"])
        self.assertIn("Workflow protection is off", self.output)

    def test_comment_for_accept_is_off_unless_asked_for(self):
        self.assertEqual(self.install(), 0)
        self.assertFalse(agent.comment_for_accept(self.app_config))

    def test_comment_for_accept_stays_until_turned_off(self):
        self.assertEqual(self.install(protect=True), 0)
        for comment in (True, None):
            self.assertEqual(self.install(comment=comment), 0)
            self.assertTrue(agent.comment_for_accept(self.app_config))
        self.assertEqual(self.install(comment=False), 0)
        self.assertFalse(agent.comment_for_accept(self.app_config))
        self.assertTrue(self.saved()["protect_workflows"])

    def test_team_owners_stays_off_until_asked_for(self):
        self.assertEqual(self.install(), 0)
        self.assertFalse(agent.team_owners(self.app_config))
        for teams in (True, None):
            self.assertEqual(self.install(teams=teams), 0)
            self.assertTrue(agent.team_owners(self.app_config))
            self.assertIn("Members: Read-only", self.output)
        self.assertEqual(self.install(teams=False), 0)
        self.assertFalse(agent.team_owners(self.app_config))

    def test_settings_that_cant_be_read_look_up_no_team(self):
        self.app_config.mkdir()
        self.settings.write_text('team_owners = "yes"\n')
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(agent.team_owners(self.app_config))

    def test_settings_that_cant_be_read_ask_for_a_comment(self):
        self.app_config.mkdir()
        self.settings.write_text('comment_for_accept = "no"\n')
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertTrue(agent.comment_for_accept(self.app_config))

    def saved(self):
        return tomllib.loads(self.settings.read_text())

    def test_protection_keeps_the_rest_of_the_settings(self):
        self.app_config.mkdir()
        for before, protect, after in (
            (
                "# Mine\n[other]\nprotect_workflows = false\n",
                True,
                "protect_workflows = true\n"
                "# Mine\n[other]\nprotect_workflows = false\n",
            ),
            (
                "a = 1\r\nprotect_workflows=true  # why\r\n[b]\r\n",
                False,
                "a = 1\r\nprotect_workflows=false  # why\r\n[b]\r\n",
            ),
            (
                's = """\nprotect_workflows = false\n"""\n'
                '"protect_workflows" = false\n',
                True,
                's = """\nprotect_workflows = false\n"""\n'
                '"protect_workflows" = true\n',
            ),
        ):
            with self.subTest(before):
                self.settings.write_bytes(before.encode())
                self.assertEqual(self.install(protect=protect), 0)
                self.assertEqual(self.settings.read_bytes(), after.encode())

    def test_settings_that_cant_be_used_are_left_alone(self):
        self.app_config.mkdir()
        for content in (
            "[",
            'protect_workflows = "false"\n',
            # Valid, but not a line that can be edited
            '"protect\\u005fworkflows" = false\n',
        ):
            with self.subTest(content):
                self.settings.write_text(content)
                self.assertEqual(self.install(protect=True), 1)
                self.assertEqual(self.settings.read_text(), content)
                self.assertIn(str(self.settings), self.output)
                self.assertFalse(self.config.exists())
        self.assertIn("Set it to true by hand.", self.output)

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
