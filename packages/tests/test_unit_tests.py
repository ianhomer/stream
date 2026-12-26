import tempfile
import unittest
from pathlib import Path

from stream import unit_tests


class SelectTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        files = {
            "stream/low.py": "",
            "stream/high.py": "from stream import low\n",
            "stream/other.py": "",
            "stream/middle.py": "from . import other\n",
            "stream/upper.py": "from .middle import thing\n",
            "tests/test_high.py": "from stream import high\n",
            "tests/test_other.py": "from stream.other import thing\n",
            "tests/test_skills.py": "",
            "tests/test_upper.py": "from stream import upper\n",
        }
        for name, source in files.items():
            path = self.root / "packages" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(source)

    def select(self, *names):
        return unit_tests.select(self.root, names)

    def test_follows_imports(self):
        found = self.select("packages/stream/low.py")
        self.assertEqual(found, ["tests.test_high"])

    def test_follows_relative_imports(self):
        found = self.select("packages/stream/middle.py")
        self.assertEqual(found, ["tests.test_upper"])
        found = self.select("packages/stream/other.py")
        self.assertEqual(found, ["tests.test_other", "tests.test_upper"])

    def test_a_changed_test(self):
        found = self.select("packages/tests/test_other.py")
        self.assertEqual(found, ["tests.test_other"])

    def test_a_file_that_a_test_reads(self):
        for name in (".agents/skills/a/SKILL.md", ".claude/agents/a.md"):
            with self.subTest(name):
                self.assertEqual(self.select(name), ["tests.test_skills"])

    def test_nothing_affected(self):
        self.assertEqual(self.select("README.md"), [])

    def test_everything(self):
        self.assertIsNone(self.select("Makefile"))
        self.assertIsNone(self.select("test/scripts/unit-tests.py"))


if __name__ == "__main__":
    unittest.main()
