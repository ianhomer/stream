import unittest
from unittest import mock

from stream import owners, run


def missing(path):
    return run.CommandError(["gh"], 1, f"{path}: Not Found (HTTP 404)")


def repository(codeowners=None, teams=()):
    """A stand-in for GitHub's API."""

    def answer(command, **options):
        path = command[-1]
        if "/contents/" in path:
            if codeowners is None or "/.github/CODEOWNERS" not in path:
                raise missing(path)
            return codeowners
        return "\n".join(dict(teams)[path])

    return mock.patch.object(owners.run, "output", answer)


class RulesTest(unittest.TestCase):
    def test_reads_comments_tabs_and_owners(self):
        text = (
            "# [a] \\\n\n  *\t@a-b_c @org/team a@b.com @app[bot] #c\n/d/ # @e"
        )
        self.assertEqual(
            owners.rules(text),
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
                found = owners.unreadable(f"* @all\n{line}")
                self.assertEqual([number for number, _ in found], [2])


class CodeownersTest(unittest.TestCase):
    def test_gives_none_without_one(self):
        with repository():
            self.assertIsNone(owners.codeowners("org/repo"))

    def test_only_a_newline_ends_a_line(self):
        for character in "\r\x0b\x0c\x1c\x85\u2028\u2029":
            with self.subTest(character=character):
                with repository(f"* @all\n*.py{character}@ann"):
                    found = owners.unreadable(owners.codeowners("org/repo"))
                    self.assertEqual([number for number, _ in found], [2])

    def test_reads_windows_line_endings(self):
        self.assertEqual(
            owners.rules("a @ann\r\nb @bob\r\n"),
            [("a", ["@ann"]), ("b", ["@bob"])],
        )

    def test_passes_on_other_faults(self):
        error = run.CommandError(["gh"], 1, "HTTP 403")
        with mock.patch.object(owners.run, "output", side_effect=error):
            with self.assertRaises(run.CommandError):
                owners.codeowners("org/repo")


class TeamsTest(unittest.TestCase):
    def test_a_team_stands_for_its_members(self):
        teams = {"orgs/org/teams/core/members": ["Ann"]}
        with repository(teams=teams):
            self.assertEqual(owners.Teams().members("@org/core"), {"ann"})

    def test_an_email_or_a_bot_stands_for_nobody(self):
        for name in ("a@b.com", "@app[bot]"):
            with self.subTest(name=name):
                self.assertEqual(owners.Teams().members(name), set())


if __name__ == "__main__":
    unittest.main()
