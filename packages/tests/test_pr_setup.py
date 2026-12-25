import sys
import tempfile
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


class RemoveTest(unittest.TestCase):
    def test_removes_what_setup_made(self):
        made = Path(tempfile.mkdtemp(prefix=pr_setup.PREFIX))
        (made / "pr.diff").write_text("diff")
        (made / "wt").mkdir()
        with mock.patch.object(pr_setup.run, "output") as output:
            self.assertEqual(pr_setup.main(["--remove", str(made)]), 0)
        self.assertEqual(output.call_args.args[0][:3], ["git", "worktree", "remove"])
        self.assertFalse(made.exists())

    def test_a_failed_setup_leaves_nothing(self):
        data = {
            "state": "OPEN",
            "head": "head",
            "base": "main",
            "defaultBranch": "main",
            "lastReview": None,
        }
        made = Path(tempfile.mkdtemp(prefix=pr_setup.PREFIX))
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
        with tempfile.TemporaryDirectory() as temp:
            inside = Path(temp) / f"{pr_setup.PREFIX}x"
            inside.mkdir()
            for other in (Path(temp), inside):
                with self.subTest(other), mock.patch("sys.stderr"):
                    self.assertEqual(
                        pr_setup.main(["--remove", str(other)]), 1
                    )
                    self.assertTrue(other.exists())


if __name__ == "__main__":
    unittest.main()
