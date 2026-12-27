import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import worktrees

LISTED = "worktree /src/repo\nHEAD abc\n\nworktree /other/linked"


class WorktreesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.patch(
            mock.patch.dict(os.environ, {"HOME": str(self.root / "home")})
        )
        os.environ.pop(worktrees.VARIABLE, None)
        self.patch(
            mock.patch.object(worktrees.run, "output", return_value=LISTED)
        )

    def patch(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_main(self):
        with (
            mock.patch("sys.stdout", new_callable=io.StringIO) as out,
            mock.patch("sys.stderr", new_callable=io.StringIO) as err,
        ):
            status = worktrees.main([])
        return status, out.getvalue().strip(), err.getvalue()

    def test_defaults_to_the_home_directory(self):
        expected = self.root / "home" / ".worktrees" / "repo"
        for value in (None, ""):
            with self.subTest(value=value):
                if value is not None:
                    os.environ[worktrees.VARIABLE] = value
                self.assertEqual(self.run_main(), (0, str(expected), ""))
                self.assertTrue(expected.is_dir())

    def test_uses_the_folder_that_the_variable_names(self):
        os.environ[worktrees.VARIABLE] = str(self.root / "set")
        expected = self.root / "set" / "repo"
        self.assertEqual(self.run_main(), (0, str(expected), ""))
        self.assertEqual(list(expected.iterdir()), [])
        self.assertFalse((self.root / "home").exists())

    def test_refuses_a_relative_path(self):
        for value in ("relative/path", "~/worktrees"):
            with self.subTest(value):
                os.environ[worktrees.VARIABLE] = value
                status, out, err = self.run_main()
                self.assertEqual((status, out), (1, ""))
                self.assertIn("isn't an absolute path", err)

    def test_does_not_fall_back_when_it_cannot_write(self):
        blocked = self.root / "file"
        blocked.write_text("not a folder")
        os.environ[worktrees.VARIABLE] = str(blocked)
        status, out, err = self.run_main()
        self.assertEqual((status, out), (1, ""))
        self.assertIn(worktrees.VARIABLE, err)
        self.assertFalse((self.root / "home").exists())


if __name__ == "__main__":
    unittest.main()
