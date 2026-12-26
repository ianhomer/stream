import unittest
from unittest import mock

from stream import owners, run


def missing(path):
    return run.CommandError(["gh"], 1, f"{path}: Not Found (HTTP 404)")


def repository(codeowners=None, admins=("Boss",), teams=()):
    """A stand-in for GitHub's API."""

    def answer(command, **options):
        path = command[-1]
        if "/contents/" in path:
            if codeowners is None or "/.github/CODEOWNERS" not in path:
                raise missing(path)
            return codeowners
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
            ("docs/*", "docs/a.md", True),
            ("docs/*", "docs/a/b.md", False),
            ("a/b", "a/b/c", True),
            ("a/b", "a/bc", False),
            ("**/logs", "a/b/logs/c", True),
            ("a/**/c", "a/c", True),
            ("a/**", "a/b/c", True),
        ]
        for pattern, path, expected in cases:
            with self.subTest(pattern=pattern, path=path):
                self.assertEqual(owners.matches(pattern, path), expected)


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
            self.assertEqual(owners.Owners("main").of("a"), {"ann"})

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

    def test_passes_on_other_faults(self):
        error = run.CommandError(["gh"], 1, "HTTP 403")
        with mock.patch.object(owners.run, "output", side_effect=error):
            with self.assertRaises(run.CommandError):
                owners.Owners("main")


if __name__ == "__main__":
    unittest.main()
