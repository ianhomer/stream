import contextlib
import io
import unittest
from unittest import mock

from stream import commit, run

APP = "42+my-app[bot]@users.noreply.github.com"


def committed(found, *args):
    """The git command that's run, and what's printed, where gh gives found."""

    def output(command, **options):
        if isinstance(found, Exception):
            raise found
        return found

    printed = io.StringIO()
    with (
        mock.patch.object(run, "output", output),
        mock.patch.object(run.time, "sleep"),
        mock.patch.object(commit.os, "execvp") as execvp,
        contextlib.redirect_stderr(printed),
    ):
        commit.main(list(args))
    return execvp.call_args.args[1], printed.getvalue()


class CommitTest(unittest.TestCase):
    def test_names_the_app(self):
        command, printed = committed("42 my-app[bot]", "-m", "fix: a")
        self.assertEqual(
            command,
            ["git", "commit", "--trailer"]
            + [f"Co-authored-by: my-app[bot] <{APP}>", "-m", "fix: a"],
        )
        self.assertEqual(printed, "")

    def test_names_no_account_where_gh_is_not_an_app(self):
        for found in ("7 someone", "", "null my-app[bot]"):
            with self.subTest(found):
                command, _ = committed(found, "--", "a")
                trailer = f"Co-authored-by: {commit.NO_ACCOUNT}"
                self.assertEqual(
                    command,
                    ["git", "commit", "--trailer", trailer, "--", "a"],
                )

    def test_still_marks_where_it_cannot_ask(self):
        error = run.CommandError(["gh"], 1, "not logged in")
        command, printed = committed(error)
        self.assertEqual(command[3], f"Co-authored-by: {commit.NO_ACCOUNT}")
        self.assertIn("not logged in", printed)


if __name__ == "__main__":
    unittest.main()
