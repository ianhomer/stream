import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from stream import lint


class SyntaxTest(unittest.TestCase):
    def check(self, source):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "script").write_text(source)
            with contextlib.redirect_stdout(io.StringIO()):
                return lint.check_syntax(root, ["script"])

    def test_finds_an_error_in_a_python_script(self):
        self.assertFalse(self.check("#!/usr/bin/env python3\ndef\n"))

    def test_does_not_run_what_it_checks(self):
        source = "#!/usr/bin/env python3\nraise SystemExit(1)\n"
        self.assertTrue(self.check(source))


class OnlyChangedTest(unittest.TestCase):
    def test_keeps_the_changed_files(self):
        found = lint.only_changed(["a", "b"], ["b", "removed"])
        self.assertEqual(found, ["b"])

    def test_all_when_the_config_changes(self):
        for name in (".prettierrc.json", ".python-version"):
            found = lint.only_changed(["a", "b"], [name])
            self.assertEqual(found, ["a", "b"])


if __name__ == "__main__":
    unittest.main()
