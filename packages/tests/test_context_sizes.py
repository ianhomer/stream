import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from stream import context_sizes

ROOT = Path(__file__).resolve().parents[2]


class CasesTest(unittest.TestCase):
    """The hand kept list of cases, against the files here."""

    def listed(self):
        return {path for _, _, files in context_sizes.CASES for path in files}

    def test_every_listed_page_exists(self):
        missing = [p for p in self.listed() if not (ROOT / p).is_file()]
        self.assertEqual(sorted(missing), [])

    def test_every_page_is_in_a_case(self):
        files = set(context_sizes.markdown_files(ROOT))
        self.assertTrue(files)
        self.assertEqual(sorted(files - self.listed()), [])

    def test_no_case_is_listed_twice(self):
        names = [(skill, case) for skill, case, _ in context_sizes.CASES]
        self.assertEqual(len(names), len(set(names)))

    def test_the_doc_has_its_markers(self):
        text = (ROOT / context_sizes.DOC).read_text(encoding="utf-8")
        context_sizes.update(text, "")


class RenderTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.write(".agents/skills/a/SKILL.md", "a" * 4000)
        self.write(".agents/skills/a/script.py", "not counted")
        # Three bytes, one character
        self.write(".claude/agents/b.md", "\u2019" * 2)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_counts_bytes_and_estimates_tokens(self):
        files = (".agents/skills/a/SKILL.md", ".claude/agents/b.md")
        # A file listed twice is loaded once
        case = ("a", "Ordinary", files + files[:1])
        rendered = context_sizes.render(self.root, [case])
        rows = [
            [cell.strip() for cell in line.split("|")[1:-1]]
            for line in rendered.splitlines()
            if line.startswith("|")
        ]
        self.assertIn(["`a`", "Ordinary", "2", "4,006", "1,002"], rows)
        self.assertIn(["Both", "2", "4,006", "1,002"], rows)
        self.assertIn(["`.claude/agents/b.md`", "6", "2"], rows)
        self.assertNotIn("script.py", rendered)

    def test_aligns_the_table(self):
        self.assertEqual(
            context_sizes.table(("Name", "Bytes"), [("a", "1")], 1),
            "| Name | Bytes |\n| ---- | ----: |\n| a    |     1 |",
        )

    def test_replaces_only_what_is_between_the_markers(self):
        start, end = context_sizes.START, context_sizes.END
        text = f"before\n{start}\nold\n{end}\nafter\n"
        self.assertEqual(
            context_sizes.update(text, "new"),
            f"before\n{start}\n\nnew\n\n{end}\nafter\n",
        )

    def test_says_when_the_markers_are_missing(self):
        self.write(str(context_sizes.DOC), "no markers\n")
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(context_sizes.main([], self.root, []), 1)
        self.assertIn(context_sizes.START, errors.getvalue())

    def test_says_which_listed_page_is_gone(self):
        text = f"{context_sizes.START}\n{context_sizes.END}\n"
        self.write(str(context_sizes.DOC), text)
        case = ("a", "Ordinary", (".agents/skills/a/gone.md",))
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            self.assertEqual(context_sizes.main([], self.root, [case]), 1)
        self.assertIn(".agents/skills/a/gone.md", errors.getvalue())
        self.assertIn("CASES", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
