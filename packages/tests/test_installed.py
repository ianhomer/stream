import contextlib
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import agent, app_setup, installed, run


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
        (self.repo / ".python-version-min").write_text("3.0.0\n")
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
        (self.repo / ".python-version-min").write_text("99.0\n")
        self.assertTrue([x for x in self.results("FIX") if "python3" in x])

    def test_python_patch_release_is_not_printed(self):
        (self.repo / ".python-version-min").write_text("3.0.9\n")
        found = [x for x in self.results("OK") if "python3" in x]
        self.assertTrue(found[0].endswith("needs 3.0 or later"))


class SettingsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.repo = root / "repo"
        self.config = root / "config"
        self.app_config = root / "app"
        self.source = self.repo / ".agents/skills/stream"
        self.source.mkdir(parents=True)
        (self.config / "skills").mkdir(parents=True)
        self.app_config.mkdir()
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop("STREAM_LOG_LEVEL", None)
        permissions = mock.patch.object(app_setup, "app_permissions")
        self.permissions = permissions.start()
        self.addCleanup(permissions.stop)
        self.permissions.return_value = {"contents": "write"}

    def states(self):
        found = installed.settings(self.repo, self.config, self.app_config)
        return [state for state, _ in found]

    def save(self, text):
        (self.app_config / "config.toml").write_text(text)

    def test_only_the_step_log_is_on_by_default(self):
        self.assertEqual(self.states(), ["OFF", "OFF", "ON"])

    def mode(self):
        return installed.settings(self.repo, self.config, self.app_config)[0]

    def test_a_manual_mode_that_isnt_saved_is_pointed_out(self):
        state, about = self.mode()
        self.assertEqual(state, "OFF")
        self.assertIn("run install.py --mode manual", about)
        self.save('mode = "manual"\n')
        state, about = self.mode()
        self.assertEqual(state, "OFF")
        self.assertNotIn("run install.py", about)

    def test_stream_installed_in_saved_manual_mode_needs_fixing(self):
        (self.config / "skills/stream").symlink_to(self.source)
        self.save('mode = "manual"\n')
        self.assertEqual(self.mode()[0], "FIX")

    def test_protection_is_read_from_the_old_file(self):
        old = self.app_config / "old"
        old.mkdir()
        (old / "config.toml").write_text("protect_workflows = true\n")
        ((state, about),) = installed.workflow_protection(self.app_config, old)
        self.assertEqual(state, "ON")
        self.assertIn(str(old), about)

    def test_step_log_off_above_info(self):
        os.environ["STREAM_LOG_LEVEL"] = "warn"
        self.assertEqual(self.states()[2], "OFF")

    def test_step_log_names_an_unrecognised_level(self):
        os.environ["STREAM_LOG_LEVEL"] = "warning"
        state, about = installed.step_logging()
        self.assertEqual(state, "ON")
        self.assertIn("level is info", about)
        self.assertIn("STREAM_LOG_LEVEL=warning isn't a level", about)

    def test_all_on(self):
        (self.config / "skills/stream").symlink_to(self.source)
        self.save("protect_workflows = true\n")
        os.environ["STREAM_LOG_LEVEL"] = "debug"
        self.assertEqual(self.states(), ["ON", "ON", "ON"])

    def test_protection_turned_off(self):
        self.save("protect_workflows = false\n")
        self.assertEqual(self.states()[1], "OFF")

    def test_unreadable_settings_are_not_guessed(self):
        self.save('protect_workflows = "yes"\n')
        ((state, about),) = installed.workflow_protection(self.app_config)
        self.assertEqual(state, "SKIP")
        self.assertIn("isn't true or false", about)

    def protection(self):
        return installed.workflow_protection(self.app_config)

    def test_off_and_the_app_can_change_workflows(self):
        self.permissions.return_value = {
            "contents": "write",
            "workflows": "write",
        }
        ((state, about),) = self.protection()
        self.assertEqual(state, "OFF")
        self.assertIn("let it change workflow files", about)

    def test_off_and_the_app_cannot_change_workflows(self):
        ((state, about),) = self.protection()
        self.assertEqual(state, "OFF")
        self.assertIn("The app can't change workflow files", about)

    def test_on_but_the_app_can_change_workflows(self):
        self.save("protect_workflows = true\n")
        self.permissions.return_value = {
            "contents": "write",
            "workflows": "write",
        }
        self.assertEqual([x for x, _ in self.protection()], ["ON", "TIP"])

    def test_permissions_that_cannot_be_read_are_not_guessed(self):
        self.permissions.side_effect = run.CommandError(["gh"], 1, "refused")
        ((state, about),) = self.protection()
        self.assertEqual(state, "OFF")
        self.assertIn("Couldn't check", about)
        self.assertIn("refused", about)

    def test_something_else_named_stream_is_not_guessed(self):
        (self.config / "skills/stream").mkdir()
        self.assertEqual(self.states()[0], "SKIP")

    def test_a_setting_that_is_off_does_not_fail(self):
        output = io.StringIO()
        with (
            mock.patch.object(installed, "check", return_value=[]),
            mock.patch.object(
                agent, "settings_dir", return_value=self.app_config
            ),
            mock.patch.object(
                agent, "config_dir", return_value=self.app_config / "old"
            ),
            mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(self.config)),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(installed.main([], self.repo), 0)
        self.assertIn("OFF: protect workflows", output.getvalue())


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
