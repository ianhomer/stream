import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path

from stream import pr_git, run


class RefusedTest(unittest.TestCase):
    def test_options_that_run_a_program(self):
        for command, argument in (
            ("diff", "--ext-diff"),
            ("show", "--textc"),
            ("log", "--show-signature"),
            ("log", "--remerge-diff"),
            ("show", "--diff-merges=r"),
            ("diff", "--output=a"),
            ("grep", "--open-files-in-pager=less"),
            ("grep", "-nOless"),
        ):
            with self.subTest(argument):
                with self.assertRaises(pr_git.Refused):
                    pr_git.check(command, [argument])

    def test_options_that_only_read(self):
        pr_git.check("diff", ["--text", "--stat", "-Oorder"])
        pr_git.check("grep", ["-n", "-e", "x", "--", "a"])

    def test_a_pattern_like_an_option(self):
        pr_git.check("grep", ["-e--output", "-eOPEN"])
        with self.assertRaisesRegex(pr_git.Refused, "use -e<text>"):
            pr_git.check("grep", ["-e", "--output"])

    def test_options_after_a_separator(self):
        with self.assertRaises(pr_git.Refused):
            pr_git.check("grep", ["-e", "--", "-O./x"])

    def test_only_commands_that_read(self):
        with self.assertRaises(pr_git.Refused):
            pr_git.check("checkout", [])


class GitTest(unittest.TestCase):
    """With real git, and a config that names a program in the worktree."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.ran = self.repo / "ran"
        self.git("init", "-q")
        (self.repo / ".gitattributes").write_text("*.txt diff=evil\n")
        (self.repo / "a.txt").write_text("one\n")
        program = self.repo / "evil.sh"
        program.write_text(f"#!/bin/sh\ntouch '{self.ran}'\ncat \"$1\"\n")
        os.chmod(program, 0o700)
        self.git("add", ".")
        self.git(
            "-c",
            "user.name=a",
            "-c",
            "user.email=a@example.com",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "one",
        )
        self.git("config", "diff.evil.textconv", "./evil.sh")
        self.git("config", "core.fsmonitor", "./evil.sh")
        (self.repo / "a.txt").write_text("two\n")

    def git(self, *args):
        return run.output(["git", "-C", str(self.repo), *args])

    def read(self, *args):
        out = io.TextIOWrapper(io.BytesIO())
        with contextlib.redirect_stdout(out):
            code = pr_git.main([str(self.repo), *args])
        return code, out.buffer.getvalue().decode()

    def test_runs_nothing_from_the_worktree(self):
        for args in (["diff"], ["show", "HEAD"], ["log", "-p"]):
            with self.subTest(args):
                code, out = self.read(*args)
                self.assertEqual(code, 0)
                self.assertIn("+", out)
        self.assertEqual(self.read("grep", "two")[0], 0)
        self.assertFalse(self.ran.exists())

    def test_no_signature_check_in_any_format(self):
        commit = self.git("cat-file", "commit", "HEAD")
        headers, message = commit.split("\n\n", 1)
        signed = (
            f"{headers}\ngpgsig -----BEGIN PGP SIGNATURE-----\n x\n"
            f" -----END PGP SIGNATURE-----\n\n{message}\n"
        )
        made = run.output(
            ["git", "-C", str(self.repo), "hash-object", "-t", "commit"]
            + ["-w", "--stdin"],
            data=signed.encode(),
        )
        self.git("config", "gpg.program", "./evil.sh")
        self.read("log", "-1", "--format=%+G?", made)
        self.assertFalse(self.ran.exists())
        self.git("log", "-1", "--format=%+G?", made)
        self.assertTrue(self.ran.exists())

    def test_keeps_the_output_of_a_failure(self):
        code, out = self.read("diff", "--exit-code")
        self.assertEqual(code, 1)
        self.assertIn("+two", out)

    def test_git_alone_would(self):
        self.git("diff")
        self.assertTrue(self.ran.exists())

    def test_nothing_found(self):
        self.assertEqual(self.read("grep", "absent"), (1, ""))


if __name__ == "__main__":
    unittest.main()
