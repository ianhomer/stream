import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from stream import owners, run


def missing(path):
    return run.CommandError(["gh"], 1, f"{path}: Not Found (HTTP 404)")


def repository(codeowners=None, admins=("Boss",), teams=(), files=()):
    """A stand-in for GitHub's API."""

    def answer(command, **options):
        path = command[-1]
        if command[-2] == ".default_branch":
            return "main"
        if command[1:3] == ["api", "user"]:
            return "boss"
        if "/contents/" in path:
            if codeowners is None or "/.github/CODEOWNERS" not in path:
                raise missing(path)
            return codeowners
        if "/pulls/" in path:
            return "\n".join(files)
        if "permission=admin" in path:
            return "\n".join(admins)
        return "\n".join(dict(teams)[path])

    return mock.patch.object(owners.run, "output", answer)


class MatchesTest(unittest.TestCase):
    def test_patterns(self):
        cases = [
            ("*", "a/b.py", True),
            ("*.py", "a/b.py", True),
            ("/*.py", "a/b.py", False),
            ("docs/", "a/docs/b.md", True),
            ("/docs/", "a/docs/b.md", False),
            ("/*", "a.py", True),
            ("/*", "a/b.py", False),
            ("docs/*", "docs/a.md", True),
            ("docs/*", "docs/a/b.md", False),
            ("a/b", "a/b/c", True),
            ("a/b", "a/bc", False),
            ("**/logs", "a/b/logs/c", True),
            ("a/**/c", "a/c", True),
            ("a/**", "a/b/c", True),
            ("a/**", "a", False),
            ("a/**/c", "a/b/d/c", True),
            # A "**" that is only part of a name doesn't cross a "/"
            ("a**b", "axxb", True),
            ("a**b", "a/x/b", False),
            ("a/**.py", "a/b.py", True),
            ("a/**.py", "a/b/c.py", False),
            ("docs/**b", "docs/a/b", False),
            # As "foo*", which covers what is in a directory that it matches
            ("foo**", "foobar/x/y", True),
        ]
        for pattern, path, expected in cases:
            with self.subTest(pattern=pattern, path=path):
                self.assertEqual(owners.matches(pattern, path), expected)

    def test_githubs_examples(self):
        """The patterns in GitHub's page about code owners, and what it says
        they match.
        """
        cases = [
            ("*", "a/b", True),
            ("*.js", "a/b.js", True),
            ("*.js", "a/b.go", False),
            ("/build/logs/", "build/logs/a/b", True),
            ("/build/logs/", "scripts/build/logs/a", False),
            ("docs/*", "docs/getting-started.md", True),
            ("docs/*", "docs/build-app/troubleshooting.md", False),
            ("apps/", "a/apps/b", True),
            ("/docs/", "docs/a/b", True),
            ("/docs/", "a/docs/b", False),
            ("/scripts/", "scripts/a/b", True),
            ("**/logs", "build/logs/a", True),
            ("**/logs", "scripts/logs/a", True),
            ("**/logs", "deeply/nested/logs/a", True),
            ("/apps/", "apps/github", True),
            ("/apps/github", "apps/github", True),
        ]
        for pattern, path, expected in cases:
            with self.subTest(pattern=pattern, path=path):
                self.assertEqual(owners.matches(pattern, path), expected)


class RulesTest(unittest.TestCase):
    def test_reads_comments_tabs_and_owners(self):
        text = (
            "# [a] \\\n\n  *\t@a-b_c @org/team a@b.com @app[bot] #c\n/d/ # @e"
        )
        self.assertEqual(
            list(owners.rules(text)),
            [
                ("*", ["@a-b_c", "@org/team", "a@b.com", "@app[bot]"]),
                ("/d/", []),
            ],
        )

    def test_refuses_what_it_cannot_be_sure_of(self):
        lines = [
            "my\\ dir/ @a",
            "\\#x @b",
            "\\!a @b",
            "!a @b",
            "[ab].py @b",
            "a#b @b",
            "a//b @b",
            "***/a @b",
            "/ @b",
            "a\xa0@b",
            "\ufeff* @b",
            "a @b writer",
            "a @b#c",
            "a b c",
        ]
        for line in lines:
            with self.subTest(line=line):
                with self.assertRaisesRegex(owners.Unreadable, "line 2"):
                    list(owners.rules(f"* @all\n{line}"))


class OwnersTest(unittest.TestCase):
    def test_admins_own_all_where_there_is_no_codeowners(self):
        with repository():
            found = owners.Owners("main")
            self.assertTrue(found.owns("boss", ["a"]))
            self.assertFalse(found.owns("other", ["a"]))

    def test_the_last_match_wins(self):
        with repository("* @all\n/docs/ @writer # docs\n"):
            found = owners.Owners("main")
            self.assertEqual(found.of("docs/a.md"), {"writer"})
            self.assertFalse(found.owns("boss", ["a"]))

    def test_admins_own_what_it_names_no_one_for(self):
        with repository("* @all\n/docs/\n"):
            self.assertEqual(owners.Owners("main").of("docs/a.md"), {"boss"})

    def test_a_team_stands_for_its_members(self):
        teams = {"orgs/org/teams/core/members": ["Ann"]}
        with repository("* @org/core a@b.com @app[bot]", teams=teams):
            found = owners.Owners("main", teams=True)
            self.assertEqual(found.of("a"), {"ann"})
            self.assertEqual(found.skipped(["a"]), [])

    def test_an_owner_owns_every_path(self):
        with repository("a @ann\nb @bob"):
            found = owners.Owners("main")
            self.assertFalse(found.owns("ann", ["a", "b"]))
            self.assertFalse(found.owns("ann", []))

    def test_gives_the_share_that_a_login_owns(self):
        with repository("a @ann\nb @bob"):
            found = owners.Owners("main")
            self.assertEqual(found.share("ann", ["a", "b"]), ["a"])
            self.assertIs(found.share("ann", ["a"]), True)
            self.assertIs(found.share("eve", ["a", "b"]), False)

    def test_a_line_it_cannot_read_leaves_nobody_an_owner(self):
        with repository("* @all\n[a] @ann"):
            with self.assertRaises(owners.Unreadable):
                owners.Owners("main")

    def test_only_a_newline_ends_a_line(self):
        for character in "\r\x0b\x0c\x1c\x85\u2028\u2029":
            with self.subTest(character=character):
                with repository(f"* @all\n*.py{character}@ann"):
                    with self.assertRaisesRegex(owners.Unreadable, "line 2"):
                        owners.Owners("main")

    def test_reads_windows_line_endings(self):
        with repository("a @ann\r\nb @bob\r\n"):
            found = owners.Owners("main")
            self.assertEqual(found.of("a"), {"ann"})
            self.assertEqual(found.of("b"), {"bob"})

    def test_passes_on_other_faults(self):
        error = run.CommandError(["gh"], 1, "HTTP 403")
        with mock.patch.object(owners.run, "output", side_effect=error):
            with self.assertRaises(run.CommandError):
                owners.Owners("main")


class TeamLookupOffTest(unittest.TestCase):
    def owners(self, text):
        # No teams given, so a call to list one would raise KeyError
        with repository(text):
            found = owners.Owners("main")
            return found, found.of("a")

    def test_a_team_alone_leaves_nobody(self):
        found, logins = self.owners("* @org/core")
        self.assertEqual(logins, set())
        self.assertEqual(found.skipped(["a"]), ["@org/core"])

    def test_users_beside_a_team_still_count(self):
        self.assertEqual(self.owners("* @org/core @Ann")[1], {"ann"})

    def test_says_how_to_turn_it_on(self):
        for by, code in ((["--by", "boss"], 1), ([], 0)):
            out = io.StringIO()
            with (
                self.subTest(by=by),
                repository("* @org/core"),
                mock.patch.object(
                    owners.agent, "team_owners", return_value=False
                ),
                redirect_stdout(out),
            ):
                self.assertEqual(owners.main([*by, "a"]), code)
            self.assertIn("@org/core", out.getvalue())
            self.assertIn("install.py --team-owners", out.getvalue())


class VerdictTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(
            owners.agent, "team_owners", return_value=False
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    CODEOWNERS = "* @boss\na @ann\nb @bob"

    def run_main(self, *argv, **repo):
        out = io.StringIO()
        with repository(self.CODEOWNERS, **repo), redirect_stdout(out):
            code = owners.main(list(argv))
        return code, out.getvalue()

    def test_counts_for_paths(self):
        cases = [
            (["ann"], ["a"], 0),
            (["Ann"], ["a"], 0),
            (["eve"], ["a"], 1),
            # Owners can each agree their part
            (["ann", "bob"], ["a", "b"], 0),
            (["ann"], ["a", "b"], 1),
        ]
        for logins, paths, expected in cases:
            with self.subTest(logins=logins, paths=paths):
                by = [arg for login in logins for arg in ("--by", login)]
                self.assertEqual(self.run_main(*by, *paths)[0], expected)

    def test_names_what_is_missing(self):
        code, out = self.run_main("--by", "ann", "a", "b")
        self.assertEqual(code, 1)
        self.assertIn("b: owned by bob", out)
        self.assertNotIn("a: owned by", out)

    def test_no_file_needs_an_owner_of_codeowners(self):
        self.assertEqual(self.run_main("--by", "ann", "--no-file")[0], 1)
        self.assertEqual(self.run_main("--by", "boss", "--no-file")[0], 0)

    def test_takes_the_files_of_a_pr(self):
        files = ("a", "b")
        by = ["--by", "ann", "--pr", "1"]
        self.assertEqual(self.run_main(*by, files=files)[0], 1)
        by += ["--by", "bob"]
        self.assertEqual(self.run_main(*by, files=files)[0], 0)

    def test_a_pr_with_no_files_counts_for_nobody(self):
        self.assertEqual(self.run_main("--by", "boss", "--pr", "1")[0], 1)

    def test_cannot_tell_from_a_line_it_cannot_read(self):
        err = io.StringIO()
        with repository("* @boss\n!a @ann"), redirect_stderr(err):
            self.assertEqual(owners.main(["--by", "boss", "b"]), 2)
        self.assertIn("line 2", err.getvalue())

    def test_cannot_tell(self):
        error = run.CommandError(["gh"], 1, "HTTP 403")
        with mock.patch.object(owners.run, "output", side_effect=error):
            with redirect_stderr(io.StringIO()):
                self.assertEqual(owners.main(["--by", "ann", "a"]), 2)


if __name__ == "__main__":
    unittest.main()
