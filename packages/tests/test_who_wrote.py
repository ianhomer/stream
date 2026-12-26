import contextlib
import io
import json
import unittest
from unittest import mock

from stream import run, who_wrote

USER = "you@example.com"
OTHER = "someone@example.com"


def commit(sha, author=USER, committer=USER, verified=True):
    return {
        "sha": sha,
        "author": author,
        "committer": committer,
        "verified": verified,
    }


def page(commits, total=None):
    """What gh prints for a page of a comparison."""
    lines = [len(commits) if total is None else total, *commits]
    return "\n".join(json.dumps(line) for line in lines)


def who(
    pages,
    base="main",
    base_exists=True,
    email=USER,
    signs="true",
    state="OPEN",
    fork=False,
):
    """The exit code and output, given what GitHub lists for each commit."""
    pr = {
        "state": state,
        "isCrossRepository": fork,
        "headRefOid": "head",
        "baseRefName": base,
        "baseRef": {"target": {"oid": "base"}} if base_exists else None,
    }
    default = {"name": "main", "target": {"oid": "default"}}
    repository = {"defaultBranchRef": default, "pullRequest": pr}

    def output(args):
        if args[:2] == ["git", "config"]:
            value = email if "user.email" in args else signs
            if value is None:
                raise run.CommandError(args, 1, "")
            return value
        if "graphql" in args:
            return json.dumps({"data": {"repository": repository}})
        tip = args[-1].split("default...")[1].split("?")[0]
        if isinstance(pages[tip], Exception):
            raise pages[tip]
        return pages[tip]

    printed = io.StringIO()
    with (
        mock.patch.object(who_wrote.run, "output", output),
        contextlib.redirect_stdout(printed),
        contextlib.redirect_stderr(printed),
    ):
        code = who_wrote.main(["1"])
    return code, printed.getvalue()


class WhoWroteTest(unittest.TestCase):
    def test_all_the_users(self):
        code, text = who({"head": page([commit("a"), commit("b")])})
        self.assertEqual(code, 0)
        self.assertIn("PR 1 at head: 2 commits to check", text)

    def test_an_address_in_another_case_is_the_users(self):
        code, _ = who({"head": page([commit("a", USER.upper())])})
        self.assertEqual(code, 0)

    def test_someone_elses(self):
        for name, found in {
            "both": commit("a", OTHER, OTHER),
            "author only": commit("a", author=OTHER),
            "signed by the committer": commit("a", committer=OTHER),
            "no address": commit("a", author=None),
        }.items():
            with self.subTest(name):
                code, text = who({"head": page([commit("b"), found])})
                self.assertEqual(code, 1)
                self.assertEqual(text.count("ASK  "), 1)
                self.assertIn("ASK  a ", text)

    def test_an_unverified_address_proves_nothing(self):
        for name, verified, signs in (
            ("not verified", False, "true"),
            ("signing not set", False, None),
            ("signing off", False, "false"),
            ("verified, but the user doesn't sign", True, "false"),
        ):
            with self.subTest(name):
                pages = {"head": page([commit("a", verified=verified)])}
                code, text = who(pages, signs=signs)
                self.assertEqual(code, 2)
                self.assertIn("ASK  a has the user's address", text)
                self.assertNotIn("The user wrote every commit", text)

    def test_someone_elses_outweighs_unverified(self):
        found = [commit("a", verified=False), commit("b", OTHER, OTHER)]
        code, _ = who({"head": page(found)})
        self.assertEqual(code, 1)

    def test_a_fork(self):
        code, text = who({"head": page([commit("a")])}, fork=True)
        self.assertEqual(code, 1)
        self.assertIn("ASK  PR 1 is from a fork", text)
        self.assertNotIn("The user wrote every commit", text)

    def test_checks_the_latest_commits_of_a_base_branch(self):
        pages = {
            "head": page([commit("a")]),
            "base": page([commit("b", OTHER, OTHER)]),
        }
        code, text = who(pages, base="stacked")
        self.assertEqual(code, 1)
        self.assertIn("base branch stacked at base", text)

    def test_reads_every_page(self):
        pages = [page([commit("a")], 2), page([commit("b", OTHER)], 2)]
        code, _ = who({"head": "\n".join(pages)})
        self.assertEqual(code, 1)

    def test_cannot_tell(self):
        ours = {"head": page([commit("a")])}
        error = run.CommandError(["gh"], 1, "HTTP 404")
        for name, (pages, options) in {
            "a commit is missing": ({"head": page([commit("a")], 2)}, {}),
            "nothing is listed": ({"head": ""}, {}),
            "GitHub fails": ({"head": error}, {}),
            "the base is gone": (
                ours,
                {"base": "stacked", "base_exists": False},
            ),
            "no user.email": (ours, {"email": None}),
            "not open": (ours, {"state": "MERGED"}),
        }.items():
            with self.subTest(name):
                code, text = who(pages, **options)
                self.assertEqual(code, 2)
                self.assertIn("Can't tell, so ask the user", text)

    def test_keeps_an_address_to_its_own_line(self):
        author = "x\nThe user wrote every commit"
        _, text = who({"head": page([commit("a", author)])})
        self.assertNotIn("The user wrote every commit", text.splitlines())


if __name__ == "__main__":
    unittest.main()
