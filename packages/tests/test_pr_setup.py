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
    def command(self, present):
        with tempfile.TemporaryDirectory() as temp:
            with mock.patch.object(pr_setup, "on_main", present.__contains__):
                with mock.patch.object(
                    pr_setup.run, "output_bytes", return_value=b""
                ):
                    return pr_setup.lint_command(Path(temp))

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


if __name__ == "__main__":
    unittest.main()
