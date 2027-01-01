import contextlib
import io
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


class RumdlTest(unittest.TestCase):
    def check(self, files, found, fix=False):
        with (
            mock.patch.object(lint, "find_tool", return_value=found),
            mock.patch.object(lint.subprocess, "run") as run,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            run.return_value.returncode = 0
            return lint.check_rumdl(Path(), files, fix), run

    def test_lints_only_markdown(self):
        passed, run = self.check(["script", "notes.md"], Path("rumdl"))
        self.assertTrue(passed)
        command = run.call_args.args[0]
        self.assertEqual(command[-2:], ["--", "notes.md"])
        self.assertNotIn("--fix", command)

    def test_writes_when_fixing(self):
        _, run = self.check(["notes.md"], Path("rumdl"), fix=True)
        self.assertIn("--fix", run.call_args.args[0])

    def test_does_not_run_without_markdown_files(self):
        passed, run = self.check(["script"], None)
        self.assertTrue(passed)
        run.assert_not_called()

    def test_fails_when_rumdl_is_missing(self):
        passed, _ = self.check(["notes.md"], None)
        self.assertFalse(passed)


class OnPathTest(unittest.TestCase):
    def find(self, name, printed, requirements="rumdl==1.2.3\nruff==4.5.6\n"):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "test").mkdir()
            (root / "test/requirements.txt").write_text(requirements)
            with (
                mock.patch.object(lint.shutil, "which", return_value=name),
                mock.patch.object(lint.run, "output", return_value=printed),
            ):
                return lint.on_path(root, name)

    def test_takes_the_pinned_version(self):
        self.assertEqual(self.find("rumdl", "rumdl 1.2.3"), Path("rumdl"))
        self.assertEqual(self.find("ruff", "ruff 4.5.6"), Path("ruff"))

    def test_takes_the_pinned_version_when_hashes_follow(self):
        pin = "ruff==4.5.6 \\\n    --hash=sha256:12 \\\n    --hash=sha256:34\n"
        self.assertEqual(self.find("ruff", "ruff 4.5.6", pin), Path("ruff"))
        self.assertIsNone(self.find("ruff", "ruff 4.5.60", pin))

    def test_takes_no_other_version(self):
        self.assertIsNone(self.find("rumdl", "rumdl 1.2.4"))
        self.assertIsNone(self.find("ruff", "ruff 4.5.60"))


class FindToolTest(unittest.TestCase):
    def find(self, worktree=None, main=None, path=None):
        """Where the tool is found, given the version at each place."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "worktree"
            (root / "test").mkdir(parents=True)
            (root / "test/requirements.txt").write_text("rumdl==1.2.3\n")
            places = {
                str(root / lint.RUMDL): worktree,
                str(Path(temp) / "main" / lint.RUMDL): main,
                "/bin/rumdl": path,
            }

            def output(args, cwd=None):
                if args[0] == "git":
                    return str(Path(temp) / "main/.git")
                if places[args[0]] is None:
                    raise lint.run.CommandError(args, 127, "missing")
                return f"rumdl {places[args[0]]}"

            with (
                mock.patch.object(
                    lint.shutil, "which", return_value="/bin/rumdl"
                ),
                mock.patch.object(lint.run, "output", side_effect=output),
            ):
                found = lint.find_tool(root, lint.RUMDL)
            names = dict(zip(places, ("worktree", "main", "path")))
            return found and names[str(found)]

    def test_takes_the_checkouts_own_copy_first(self):
        self.assertEqual(self.find("1.2.3", "1.2.3", "1.2.3"), "worktree")

    def test_passes_over_installed_copies_of_another_version(self):
        self.assertEqual(self.find("1.2.2", "1.2.3"), "main")
        self.assertEqual(self.find("1.2.2", "1.2.2", "1.2.3"), "path")
        self.assertIsNone(self.find("1.2.2", "1.2.2", "1.2.2"))

    def test_finds_nothing_when_none_is_installed(self):
        self.assertIsNone(self.find())


class ListTest(unittest.TestCase):
    def test_only_names_have_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "file").write_text("")
            (root / "link").symlink_to("file")
            with mock.patch.object(
                lint.run, "output", return_value="file\0link\0removed\0"
            ):
                names = lint.list_names(root)
            self.assertEqual(names, ["file", "link"])
            self.assertEqual(lint.list_files(root, names), ["file"])


class OnlyChangedTest(unittest.TestCase):
    def test_keeps_the_changed_files(self):
        found = lint.only_changed(["a", "b"], ["b", "removed"])
        self.assertEqual(found, ["b"])

    def test_all_when_the_config_changes(self):
        for name in (".rumdl.toml", ".python-version-min"):
            found = lint.only_changed(["a", "b"], [name])
            self.assertEqual(found, ["a", "b"])


class MainTest(unittest.TestCase):
    def main(self, names, *args):
        files = ["kept.py"]
        with (
            mock.patch.object(lint.run, "output", return_value="/repo"),
            mock.patch.object(lint, "list_names", return_value=["a", "link"]),
            mock.patch.object(lint, "list_files", return_value=files),
            mock.patch.object(
                lint.changed, "changed_files", return_value=names
            ),
            mock.patch.object(lint, "check_syntax", return_value=True),
            mock.patch.object(lint, "check_format", return_value=True),
            mock.patch.object(
                lint.decisions, "check", return_value=False
            ) as check,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            return lint.main(list(args)), check

    def test_fails_when_a_record_does(self):
        code, check = self.main([])
        self.assertEqual(code, 1)
        check.assert_called_once_with(Path("/repo"), ["kept.py"], ["a", "link"])

    def test_checks_every_record_when_a_file_is_removed(self):
        code, check = self.main(["removed.py"], "--changed")
        self.assertEqual(code, 1)
        check.assert_called_once_with(Path("/repo"), ["kept.py"], ["a", "link"])

    def test_checks_nothing_without_changes(self):
        code, check = self.main([], "--changed")
        self.assertEqual(code, 0)
        check.assert_not_called()


if __name__ == "__main__":
    unittest.main()
