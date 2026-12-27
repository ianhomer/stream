import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import installed, run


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
        about = self.results("FIX")[0]
        self.assertIn("isn't a link", about)
        self.assertIn("move or delete it, then run install.py", about)

    def test_a_link_to_somewhere_else(self):
        other = self.repo.parent / "other"
        other.mkdir()
        (self.config / "skills/one").symlink_to(other)
        about = self.results("FIX")[0]
        self.assertIn(f"but to {other}", about)
        self.assertIn("move or delete it, then run install.py", about)

    def test_a_missing_program_needs_fixing(self):
        with mock.patch.object(installed.shutil, "which", return_value=None):
            found = self.results("FIX")
        self.assertIn("gh isn't on PATH: install it", found)

    def test_a_link_left_behind(self):
        self.link("one")
        self.link("stream")
        gone = self.config / "skills/gone"
        gone.symlink_to(self.repo / ".agents/skills/gone")
        self.assertIn(f"{gone} links to nothing", self.results("FIX")[0])

    def test_an_old_python_needs_fixing(self):
        (self.repo / ".python-version").write_text("99.0\n")
        self.assertTrue([x for x in self.results("FIX") if "python3" in x])

    def test_python_patch_release_is_not_printed(self):
        (self.repo / ".python-version").write_text("3.0.9\n")
        found = [x for x in self.results("OK") if "python3" in x]
        self.assertTrue(found[0].endswith("needs 3.0 or later"))


class CloneTest(unittest.TestCase):
    repo = Path("/repo")

    def clone(self, *outputs):
        with mock.patch.object(run, "output", side_effect=outputs):
            return installed.clone(self.repo)

    def test_up_to_date_on_main(self):
        self.assertEqual(
            self.clone("main", "0"),
            [("OK", "/repo is on main, as last fetched")],
        )

    def test_on_another_branch(self):
        self.assertEqual(
            self.clone("topic", "0"),
            [("TIP", "/repo is on topic, not main")],
        )

    def test_on_no_branch(self):
        self.assertEqual(
            self.clone("", "0"),
            [("TIP", "/repo is on no branch, not main")],
        )

    def test_one_commit_behind(self):
        self.assertEqual(
            self.clone("main", "1"),
            [("TIP", "/repo is 1 commit behind origin/main: pull")],
        )

    def test_commits_behind(self):
        self.assertEqual(
            self.clone("main", "2"),
            [("TIP", "/repo is 2 commits behind origin/main: pull")],
        )

    def test_git_failing_is_skipped(self):
        error = run.CommandError(["git"], 128, "not a repository")
        self.assertEqual(
            self.clone(error),
            [("SKIP", "couldn't check the clone: not a repository")],
        )


if __name__ == "__main__":
    unittest.main()
