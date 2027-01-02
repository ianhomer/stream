import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import isolate

ROOT = Path(__file__).resolve().parents[2]


class IsolateTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(os.path.realpath(temp.name))
        self.home = self.temp / "home"
        self.repo = self.temp / "stream"
        self.sandbox = self.home / ".local/share/stream-sandbox"
        (self.home / ".claude/skills").mkdir(parents=True)
        (self.repo / "skill").mkdir(parents=True)
        (self.repo / ".nono-version-min").write_text("1.2.0\n")
        (self.home / ".claude/skills/a").symlink_to(self.repo / "skill")
        git = self.temp / "git"
        git.mkdir()
        (git / "git").touch()
        self.version = "nono 1.2.0"
        self.origin = "git@github.com:me/thing.git"
        self.commands = []
        for patch in (
            mock.patch.dict(os.environ, {"HOME": str(self.home)}),
            mock.patch.object(isolate.sys, "platform", "darwin"),
            mock.patch.object(isolate, "GIT_FOLDER", git),
            mock.patch.object(isolate.shutil, "which", "/bin/{}".format),
            mock.patch.object(isolate.run, "output", self.output),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def output(self, args, **options):
        self.commands.append(args)
        if "--version" in args:
            return self.version
        if "get-url" in args:
            return self.origin
        if "clone" in args:
            Path(args[-1], ".git").mkdir(parents=True)
        return ""

    def prepare(self, *args):
        with contextlib.redirect_stderr(io.StringIO()):
            return isolate.prepare(list(args), self.repo)

    def assert_refused(self, reason):
        with self.assertRaisesRegex(isolate.Refused, reason):
            self.prepare()

    def test_runs_claude_under_nono_in_a_clone_of_its_own(self):
        clone, command = self.prepare("--resume")
        self.assertEqual(clone, self.sandbox / "clones/me_thing")
        self.assertEqual(
            command,
            [
                "/bin/nono",
                "run",
                "--profile",
                str(self.repo / isolate.PROFILE),
                "--allow-cwd",
                "--allow",
                str(self.sandbox / "worktrees/me_thing"),
                "--read",
                str(self.repo),
                "--read",
                str(self.repo / "skill"),
                "--",
                "/bin/claude",
                "--resume",
            ],
        )
        link = self.sandbox / "claude/skills/a"
        self.assertEqual(link.readlink(), self.repo / "skill")
        self.assertTrue((self.sandbox / "worktrees/me_thing").is_dir())
        self.assertTrue((self.sandbox / "tmp").is_dir())

    def test_runs_no_git_in_a_clone_that_is_there(self):
        self.prepare()
        self.commands.clear()
        self.prepare()
        self.assertFalse([c for c in self.commands if "clone" in c])

    def test_the_profile_it_names_exists(self):
        self.assertTrue((ROOT / isolate.PROFILE).is_file())

    def test_the_oldest_nono_is_listed(self):
        oldest = (ROOT / ".nono-version-min").read_text().strip()
        self.assertRegex(oldest, f"^{isolate.VERSION.pattern}$")

    def test_refuses_an_older_nono(self):
        self.version = "nono 1.1.9"
        self.assert_refused("1.2.0 or later")

    def test_refuses_a_missing_tool(self):
        with mock.patch.object(isolate.shutil, "which", return_value=None):
            self.assert_refused("isn't installed")

    def test_refuses_a_tool_that_the_agent_can_write(self):
        found = str(self.sandbox / "installs/git")
        with mock.patch.object(isolate.shutil, "which", return_value=found):
            self.assert_refused("agent can write")

    def test_refuses_off_macos(self):
        with mock.patch.object(isolate.sys, "platform", "linux"):
            self.assert_refused("only runs on macOS")

    def test_refuses_an_origin_elsewhere(self):
        self.origin = "https://example.com/github.com.evil/thing"
        self.assert_refused("isn't a repository on GitHub")

    def test_refuses_a_link_in_place_of_a_folder(self):
        for folder in ("tmp", "claude/skills", "clones/me_thing"):
            with self.subTest(folder=folder):
                path = self.sandbox / folder
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.is_dir():
                    path.rmdir()
                path.symlink_to(self.temp)
                self.assert_refused("is a link")
                path.unlink()

    def test_refuses_a_skill_that_the_agent_can_write(self):
        target = self.sandbox / "installs/skill"
        target.mkdir(parents=True)
        (self.home / ".claude/skills/b").symlink_to(target)
        self.assert_refused("where the agent can write")


if __name__ == "__main__":
    unittest.main()
