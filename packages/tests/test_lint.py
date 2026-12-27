import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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


class RuffTest(unittest.TestCase):
    def check(self, files, found, fix=False):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "script").write_text("#!/usr/bin/env python3\n")
            (root / "notes.md").write_text("# Notes\n")
            with (
                mock.patch.object(lint, "find_tool", return_value=found),
                mock.patch.object(lint.subprocess, "run") as run,
                contextlib.redirect_stdout(io.StringIO()),
            ):
                run.return_value.returncode = 0
                return lint.check_ruff(root, files, fix), run

    def test_formats_only_python(self):
        passed, run = self.check(["script", "notes.md"], Path("ruff"))
        self.assertTrue(passed)
        command = run.call_args.args[0]
        self.assertEqual(command[-2:], ["--", "script"])
        self.assertIn("--diff", command)

    def test_writes_when_fixing(self):
        _, run = self.check(["script"], Path("ruff"), fix=True)
        self.assertNotIn("--diff", run.call_args.args[0])

    def test_does_not_run_without_python_files(self):
        passed, run = self.check(["notes.md"], None)
        self.assertTrue(passed)
        run.assert_not_called()

    def test_fails_when_ruff_is_missing(self):
        passed, _ = self.check(["script"], None)
        self.assertFalse(passed)


class PinnedNodeTest(unittest.TestCase):
    def find(self, on_path, installed=()):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            for version in installed:
                node = home / ".nvm/versions/node" / version / "bin/node"
                node.parent.mkdir(parents=True)
                node.touch(mode=0o755)
            path = "/usr/bin/node" if on_path else None
            with (
                mock.patch.object(lint.shutil, "which", return_value=path),
                mock.patch.object(lint.run, "output", return_value=on_path),
            ):
                found = lint.pinned_node("2.0.0", home)
            return found and found.as_posix().removeprefix(home.as_posix())

    def test_uses_the_node_on_path_of_that_version(self):
        self.assertEqual(self.find("v2.0.0"), "/usr/bin")

    def test_takes_that_version_from_nvm(self):
        found = self.find("v3.0.0", ["v2.0.0", "v3.0.0"])
        self.assertEqual(found, "/.nvm/versions/node/v2.0.0/bin")

    def test_takes_no_other_version(self):
        self.assertIsNone(self.find("v3.0.0", ["v3.0.0"]))


class PrettierTest(unittest.TestCase):
    def check(self, node):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".node-version").write_text("2.0.0\n")
            with (
                mock.patch.object(
                    lint, "find_tool", return_value=Path("prettier")
                ),
                mock.patch.object(lint, "pinned_node", return_value=node),
                mock.patch.object(lint.subprocess, "run") as run,
                contextlib.redirect_stdout(io.StringIO()),
            ):
                run.return_value.returncode = 0
                return lint.check_prettier(root, ["notes.md"], False), run

    def test_takes_no_file_name_as_an_option(self):
        _, run = self.check(Path("/pinned/bin"))
        self.assertEqual(run.call_args.args[0][-2:], ["--", "notes.md"])

    def test_puts_the_pinned_node_first(self):
        passed, run = self.check(Path("/pinned/bin"))
        self.assertTrue(passed)
        path = run.call_args.kwargs["env"]["PATH"]
        self.assertEqual(path.split(os.pathsep)[0], str(Path("/pinned/bin")))

    def test_looks_for_prettier_with_the_pinned_node(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".node-version").write_text("2.0.0\n")
            with (
                mock.patch.object(
                    lint, "pinned_node", return_value=Path("/pinned/bin")
                ),
                mock.patch.object(lint, "find_tool", return_value=None) as find,
                contextlib.redirect_stdout(io.StringIO()),
            ):
                lint.check_prettier(root, ["notes.md"], False)
        path = find.call_args.args[2]["PATH"]
        self.assertEqual(path.split(os.pathsep)[0], str(Path("/pinned/bin")))

    def test_does_not_run_without_the_pinned_node(self):
        passed, run = self.check(None)
        self.assertFalse(passed)
        run.assert_not_called()


class OnPathTest(unittest.TestCase):
    def find(self, name, printed, requirements="ruff==4.5.6\n"):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "test").mkdir()
            (root / "test/package.json").write_text(
                '{"devDependencies": {"prettier": "1.2.3"}}'
            )
            (root / "test/requirements.txt").write_text(requirements)
            with (
                mock.patch.object(lint.shutil, "which", return_value=name),
                mock.patch.object(lint.run, "output", return_value=printed),
            ):
                return lint.on_path(root, name)

    def test_takes_the_pinned_version(self):
        self.assertEqual(self.find("prettier", "1.2.3"), Path("prettier"))
        self.assertEqual(self.find("ruff", "ruff 4.5.6"), Path("ruff"))

    def test_takes_the_pinned_version_when_hashes_follow(self):
        pin = "ruff==4.5.6 \\\n    --hash=sha256:12 \\\n    --hash=sha256:34\n"
        self.assertEqual(self.find("ruff", "ruff 4.5.6", pin), Path("ruff"))
        self.assertIsNone(self.find("ruff", "ruff 4.5.60", pin))

    def test_takes_no_other_version(self):
        self.assertIsNone(self.find("prettier", "1.2.4"))
        self.assertIsNone(self.find("ruff", "ruff 4.5.60"))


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
