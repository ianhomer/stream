import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from stream import decisions

FOLDER = "docs/decisions"
GOOD = {
    "id": "STR001",
    "status": "accepted",
    "date": "2026-12-24",
    "scope": "[src/**]",
    "tags": "[one, two]",
}


def record(**changes):
    """A record's text. None leaves a key out."""
    fields = {**GOOD, **changes}
    lines = [f"{k}: {v}" for k, v in fields.items() if v is not None]
    return "\n".join(["---", *lines, "---", "", "# Title", ""])


class FrontMatterTest(unittest.TestCase):
    def read(self, *lines):
        return decisions.front_matter("\n".join(["---", *lines, "---", "# A"]))

    def test_reads_values_and_both_kinds_of_list(self):
        found = self.read(
            "id: STR001",
            "scope:",
            "  - a/**",
            '  - "**/*.py"',
            "tags: [b, 'c']",
        )
        self.assertEqual(
            found,
            {"id": "STR001", "scope": ["a/**", "**/*.py"], "tags": ["b", "c"]},
        )

    def test_refuses_what_it_cannot_read(self):
        for lines in (
            ["scope:", "  - **/*.py"],
            ["id: STR001 # a comment"],
            ["id: STR001", "id: STR002"],
            ["id: STR001", "  - item"],
            ["tags: [a, b"],
            ["tags: [a,, b]"],
            ["just words"],
        ):
            with self.subTest(lines), self.assertRaises(ValueError):
                self.read(*lines)

    def test_refuses_a_page_without_any(self):
        for text in ("", "# Title\n", "---\nid: STR001\n"):
            with self.subTest(text), self.assertRaises(ValueError):
                decisions.front_matter(text)


class MatchesTest(unittest.TestCase):
    def test_paths_that_match(self):
        files = ["top.py", "a/b/c.py", ".agents/skills/x/SKILL.md"]
        for pattern in (
            "top.py",
            "**/*.py",
            "a/**",
            "a/**/c.py",
            "a/*/c.py",
            "a/b/?.py",
            ".agents/skills/",
            "a/b",
        ):
            with self.subTest(pattern):
                self.assertTrue(decisions.matches(pattern, files))

    def test_paths_that_do_not(self):
        files = ["top.py", "a/b/c.py"]
        for pattern in ("**/*.sh", "a/*.py", "b/**", "topxpy", "top", "a/b/c"):
            with self.subTest(pattern):
                self.assertFalse(decisions.matches(pattern, files))


class CheckTest(unittest.TestCase):
    def check(self, records, links=()):
        """What check prints for these records, without the count."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in records.items():
                path = root / FOLDER / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            files = ["src/a.py", *(f"{FOLDER}/{name}" for name in records)]
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                passed = decisions.check(root, files, [*files, *links])
        lines = printed.getvalue().splitlines()[:-1]
        self.assertEqual(passed, not lines)
        return lines

    def assert_problem(self, records, expected):
        lines = self.check(records)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn(expected, lines[0])

    def test_passes_good_records(self):
        old = {"status": "superseded", "scope": "[gone.py]"}
        self.assertEqual(
            self.check(
                {
                    "README.md": "# Decision log\n",
                    "archive/STR001-a.md": record(**old),
                    "archive/STR002-b.md": record(id="STR002", **old),
                    "STR003-c.md": record(id="STR003", supersedes="STR001"),
                    "STR004-d.md": record(
                        id="STR004", supersedes="[STR001, STR002]"
                    ),
                }
            ),
            [],
        )

    def test_finds_wrong_front_matter(self):
        for changes, expected in (
            ({"date": None}, "no date"),
            ({"id": "STR002"}, "id is STR002"),
            ({"status": "agreed"}, "status is agreed"),
            ({"status": "[accepted]"}, "status is"),
            ({"date": "20261224"}, "date is 20261224"),
            ({"date": "2026-02-30"}, "date is 2026-02-30"),
            ({"scope": "src/**"}, "scope isn't a list"),
            ({"tags": "[]"}, "tags isn't a list"),
            ({"supersede": "STR002"}, "unknown front matter key supersede"),
            ({"supersedes": "STR009"}, "supersedes STR009"),
            ({"supersedes": "STR001"}, "supersedes STR001"),
            ({"supersedes": ""}, "supersedes is empty"),
        ):
            with self.subTest(changes):
                self.assert_problem(
                    {"STR001-a.md": record(**changes)}, expected
                )

    def test_reports_a_page_it_cannot_read(self):
        self.assert_problem({"STR001-a.md": "# Title\n"}, "no front matter")

    def test_finds_a_scope_that_matches_no_file(self):
        self.assert_problem(
            {"STR001-a.md": record(scope="[src/**, gone.py]")},
            "scope gone.py matches no file",
        )

    def test_a_scope_may_name_a_link(self):
        records = {"STR001-a.md": record(scope="[linked]")}
        self.assertEqual(self.check(records, links=["linked"]), [])

    def test_finds_a_status_in_the_wrong_folder(self):
        for status, folder in decisions.STATUSES.items():
            archived = folder == decisions.ARCHIVE
            wrong = "STR001-a.md" if archived else "archive/STR001-a.md"
            with self.subTest(status):
                self.assert_problem(
                    {wrong: record(status=status)}, f"Move it to {folder}/"
                )

    def test_finds_an_id_used_twice_across_the_archive(self):
        self.assert_problem(
            {
                "STR001-a.md": record(),
                "archive/STR001-b.md": record(status="declined"),
            },
            "has the ID STR001 too",
        )

    def test_finds_a_file_name_without_an_id(self):
        self.assert_problem({"notes.md": record()}, "not named STR<nnn>")


if __name__ == "__main__":
    unittest.main()
