import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import installed


class InstalledTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.repo = root / "repo"
        self.config = root / "config"
        for name in ("one", "stream"):
            (self.repo / ".agents/skills" / name).mkdir(parents=True)
        (self.config / "skills").mkdir(parents=True)
        (self.repo / ".python-version").write_text("3.0.0\n")
        patcher = mock.patch.object(installed, "clone", return_value=[])
        patcher.start()
        self.addCleanup(patcher.stop)

    def link(self, name):
        source = self.repo / ".agents/skills" / name
        (self.config / "skills" / name).symlink_to(source)

    def results(self, result):
        return [
            about
            for found, about in installed.check(self.repo, self.config)
            if found == result
        ]

    def test_all_linked(self):
        self.link("one")
        self.link("stream")
        self.assertEqual(self.results("TIP"), [])
        self.assertFalse([x for x in self.results("FIX") if "config" in x])

    def test_a_missing_skill_needs_fixing(self):
        self.assertIn("is missing", self.results("FIX")[0])

    def test_no_stream_skill_is_not_a_fault(self):
        self.link("one")
        self.assertIn("stream skill", self.results("TIP")[0])

    def test_something_else_in_the_way(self):
        (self.config / "skills/one").mkdir()
        self.assertIn("isn't a link", self.results("FIX")[0])

    def test_a_link_left_behind(self):
        self.link("one")
        self.link("stream")
        gone = self.config / "skills/gone"
        gone.symlink_to(self.repo / ".agents/skills/gone")
        self.assertIn(f"{gone} links to nothing", self.results("FIX")[0])

    def test_an_old_python_needs_fixing(self):
        (self.repo / ".python-version").write_text("99.0\n")
        self.assertTrue([x for x in self.results("FIX") if "python3" in x])


if __name__ == "__main__":
    unittest.main()
