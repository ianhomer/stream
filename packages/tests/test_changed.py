import subprocess
import tempfile
import unittest
from pathlib import Path

from stream import changed


class ChangedFilesTest(unittest.TestCase):
    def test_lists_committed_uncommitted_new_and_renamed(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)

        def git(*args):
            config = ["user.name=test", "user.email=test@example.com"]
            config += ["commit.gpgsign=false", "core.hooksPath=/dev/null"]
            options = [part for c in config for part in ("-c", c)]
            subprocess.run(["git", *options, *args], cwd=root, check=True)

        git("init", "-q")
        for name in ("same", "old", "edited"):
            (root / name).write_text(name)
        git("add", "-A")
        git("commit", "-qm", "base")
        git("branch", "base")
        git("mv", "old", "renamed")
        git("commit", "-qm", "rename")
        (root / "edited").write_text("changed")
        (root / "new").write_text("new")

        self.assertEqual(
            changed.changed_files(root, "base"),
            ["edited", "new", "old", "renamed"],
        )


if __name__ == "__main__":
    unittest.main()
