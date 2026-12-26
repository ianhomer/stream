import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from stream import pr_setup


class CutTest(unittest.TestCase):
    def test_keeps_the_last_line(self):
        lines = [str(n) for n in range(10)]
        self.assertEqual(
            pr_setup.cut(lines, 3),
            ["0", "1", "2", "... 6 more lines cut", "9"],
        )
        self.assertEqual(pr_setup.cut(lines, 10), lines)


class LintCommandTest(unittest.TestCase):
    def command(self, present, default="main"):
        def on_branch(branch, path):
            return branch == default and path in present

        with (
            tempfile.TemporaryDirectory() as temp,
            mock.patch.object(pr_setup, "on_branch", on_branch),
            mock.patch.object(
                pr_setup.run, "output_bytes", return_value=b""
            ) as self.ran,
        ):
            return pr_setup.lint_command(Path(temp), default)

    def test_uses_a_shell_lint_script(self):
        command = self.command({"test/scripts/lint.sh"})
        self.assertEqual((command[0], command[-1]), ("bash", "shell"))

    def test_no_lint_script(self):
        self.assertIsNone(self.command(set()))

    def test_runs_python_isolated(self):
        with mock.patch.object(pr_setup.tarfile, "open"):
            command = self.command({"test/scripts/lint.py", "packages"})
        self.assertEqual(command[:2], [sys.executable, "-I"])
        self.assertEqual(command[-1], "syntax")

    def test_takes_the_script_from_the_default_branch(self):
        self.command({"test/scripts/lint.sh"}, "trunk")
        self.assertEqual(
            self.ran.call_args.args[0],
            ["git", "show", "origin/trunk:test/scripts/lint.sh"],
        )
        with mock.patch.object(pr_setup.tarfile, "open"):
            self.command({"test/scripts/lint.py"}, "trunk")
        self.assertEqual(
            self.ran.call_args.args[0],
            ["git", "archive", "origin/trunk", "test/scripts/lint.py"],
        )


class UnreviewedCodeTest(unittest.TestCase):
    """Set up a review with real git, in a repository that names programs by
    relative paths."""

    def test_runs_nothing_from_the_pr(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        repo, ran = root / "repo", root / "ran"
        repo.mkdir()
        # Leave out the config of whoever runs the tests
        isolated = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        isolated["HOME"] = str(root)
        patched = mock.patch.dict(os.environ, isolated)
        patched.start()
        self.addCleanup(patched.stop)

        def git(*args):
            config = ["user.name=test", "user.email=test@example.com"]
            config += ["commit.gpgsign=false"]
            options = [part for c in config for part in ("-c", c)]
            done = subprocess.run(
                ["git", *options, *args],
                cwd=repo,
                check=True,
                capture_output=True,
                text=True,
            )
            return done.stdout.strip()

        def commit():
            git("add", "-A")
            git("commit", "-qm", "commit")
            return git("rev-parse", "HEAD")

        git("init", "-q")
        (repo / "file.txt").write_text("base")
        git("update-ref", "refs/remotes/origin/main", commit())
        programs = repo / "programs"
        programs.mkdir()
        for name in (
            "post-checkout",
            "fsmonitor",
            "textconv",
            "external",
            "config-hook",
        ):
            (programs / name).write_text(f'#!/bin/sh\necho {name} >>"{ran}"\n')
            (programs / name).chmod(0o755)
        (repo / ".gitattributes").write_text("*.txt diff=named\n")
        (repo / "file.txt").write_text("head")
        head = commit()
        git("config", "core.hooksPath", "programs")
        git("config", "hook.named.command", "programs/config-hook")
        git("config", "hook.named.event", "post-checkout")
        git("config", "core.fsmonitor", "programs/fsmonitor")
        git("config", "diff.external", "programs/external")
        git("config", "diff.named.textconv", "programs/textconv")

        data = {
            "state": "OPEN",
            "head": head,
            "base": "main",
            "defaultBranch": "main",
            "lastReview": None,
        }
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(repo)
        with (
            mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
            mock.patch.object(pr_setup.run, "repeatable"),
            mock.patch("sys.stdout"),
        ):
            self.assertEqual(pr_setup.main(["1"]), 0)
            [made] = (root / ".worktrees" / "repo").iterdir()
            self.assertRegex(made.name, r"^pr-1-.+-review$")
            self.assertTrue((made / "wt-review" / "file.txt").exists())
            self.assertEqual(pr_setup.main(["--remove", str(made)]), 0)
            self.assertFalse(made.exists())
        self.assertEqual(ran.read_text() if ran.exists() else "", "")


class ReviewRootTest(unittest.TestCase):
    def test_is_named_after_the_main_checkout(self):
        listed = "worktree /src/repo\nHEAD abc\n\nworktree /other/linked"
        with mock.patch.object(pr_setup.run, "output", return_value=listed):
            self.assertEqual(
                pr_setup.review_root(), Path.home() / ".worktrees" / "repo"
            )


class RemoveTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        patched = mock.patch.object(
            pr_setup, "review_root", return_value=self.root
        )
        patched.start()
        self.addCleanup(patched.stop)

    def make(self):
        made = tempfile.mkdtemp(
            prefix=pr_setup.PREFIX, suffix=pr_setup.SUFFIX, dir=self.root
        )
        return Path(made)

    def test_removes_only_old_leftovers(self):
        old, new = self.make(), self.make()
        lookalike = self.root / "pr-setup-review"
        lookalike.mkdir()
        (lookalike / ".git").write_text("gitdir: elsewhere")
        past = time.time() - pr_setup.STALE_AFTER - 60
        for directory in (old, lookalike):
            os.utime(directory, (past, past))
        with mock.patch("sys.stderr"):
            pr_setup.remove_stale(self.root)
        self.assertEqual(
            [d.exists() for d in (old, new, lookalike)], [False, True, True]
        )

    def test_removes_what_setup_made(self):
        made = self.make()
        (made / "pr.diff").write_text("diff")
        (made / pr_setup.WORKTREE).mkdir()
        with mock.patch.object(pr_setup.run, "output") as output:
            self.assertEqual(pr_setup.main(["--remove", str(made)]), 0)
        self.assertEqual(
            output.call_args.args[0][:3], ["git", "worktree", "remove"]
        )
        self.assertFalse(made.exists())

    def test_a_failed_setup_leaves_nothing(self):
        data = {
            "state": "OPEN",
            "head": "head",
            "base": "main",
            "defaultBranch": "main",
            "lastReview": None,
        }
        made = self.make()
        failure = pr_setup.run.CommandError(["git"], 1, "failed")
        with (
            mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
            mock.patch.object(pr_setup.run, "repeatable"),
            mock.patch.object(pr_setup.run, "output", side_effect=failure),
            mock.patch.object(
                pr_setup.tempfile, "mkdtemp", return_value=str(made)
            ),
            mock.patch("sys.stdout"),
            mock.patch("sys.stderr"),
        ):
            self.assertEqual(pr_setup.main(["1"]), 1)
        self.assertFalse(made.exists())

    def test_leaves_any_other_directory(self):
        implementation = self.root / "docs-code-review"
        nested = implementation / "pr-1-x-review"
        nested.mkdir(parents=True)
        lookalike = self.root / "pr-setup-review"
        lookalike.mkdir()
        (lookalike / ".git").write_text("gitdir: elsewhere")
        for other in (self.root, implementation, nested, lookalike):
            with self.subTest(other), mock.patch("sys.stderr"):
                self.assertEqual(pr_setup.main(["--remove", str(other)]), 1)
                self.assertTrue(other.exists())


if __name__ == "__main__":
    unittest.main()
