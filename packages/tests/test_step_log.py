import contextlib
import io
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from stream import pr_actions, step_log


class StepLogTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name) / "log"
        self.path = self.folder / "steps.csv"
        self.patch(
            os.environ,
            {"STREAM_LOG_DIR": str(self.folder), "STREAM_LOG_LEVEL": "debug"},
        )
        self.output = mock.patch.object(
            step_log.run, "output", side_effect=self.git
        ).start()
        self.addCleanup(mock.patch.stopall)

    def patch(self, target, values):
        patcher = mock.patch.dict(target, values)
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, command, **kwargs):
        if command[1] == "worktree":
            return "worktree /code/app\nHEAD abc"
        return "feat/a"

    def events(self):
        return step_log.matching(step_log.read_lines(self.path)[0])

    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = step_log.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_records_a_line(self):
        problem = step_log.record("push", "done", 3, "implement", level="info")
        self.assertIsNone(problem)
        (event,) = self.events()
        self.assertRegex(event["time"], r"^\d{4}-.*T.*\.\d{3}Z$")
        self.assertEqual(
            [event[c] for c in step_log.COLUMNS[1:]],
            ["app", "feat/a", "3", "implement", "push", "done", "", "info"],
        )

    def logged(self, setting):
        """The levels that are logged when STREAM_LOG_LEVEL is setting."""
        with mock.patch.dict(os.environ):
            os.environ.pop("STREAM_LOG_LEVEL")
            if setting is not None:
                os.environ["STREAM_LOG_LEVEL"] = setting
            self.path.unlink(missing_ok=True)
            for level in step_log.LEVELS:
                step_log.record("push", "done", level=level)
        return [event["level"] for event in self.events()]

    def test_logs_the_level_set_and_above(self):
        for setting, levels in (
            ("debug", ["debug", "info", "warn", "error"]),
            ("info", ["info", "warn", "error"]),
            ("WARN", ["warn", "error"]),
            ("error", ["error"]),
        ):
            with self.subTest(setting):
                self.assertEqual(self.logged(setting), levels)

    def test_logs_info_and_above_unless_set_to_a_level(self):
        for setting in (None, "", "true"):
            with self.subTest(setting=setting):
                self.assertEqual(
                    self.logged(setting), ["info", "warn", "error"]
                )

    def test_runs_no_git_for_a_level_that_is_not_logged(self):
        with mock.patch.dict(os.environ, {"STREAM_LOG_LEVEL": "error"}):
            self.assertIsNone(step_log.record("push", "done", level="info"))
        self.assertFalse(self.folder.exists())
        self.output.assert_not_called()

    def test_says_why_nothing_may_be_logged(self):
        _, out, _ = self.run_main("show")
        self.assertIn("where STREAM_LOG_LEVEL is warn or error", out)

    def test_logs_at_the_level_given_or_info(self):
        self.run_main("log", "--step", "push")
        self.run_main("log", "--step", "push", "--level", "warn")
        self.assertEqual([e["level"] for e in self.events()], ["info", "warn"])

    def test_shows_a_line_without_a_level_as_info(self):
        self.folder.mkdir()
        self.path.write_text("t,app,,,,push,done,\n")
        _, out, _ = self.run_main("show")
        self.assertEqual(out, "t  info  app  push done\n")

    def test_logs_a_step_that_names_no_skill(self):
        code, _, err = self.run_main("log", "--step", "push")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(self.events()[0]["skill"], "")

    def test_values_stay_in_their_column_and_line(self):
        step_log.record(
            "push", "done", note="a,b\nc\x1b[2J", branch="", level="info"
        )
        self.assertEqual(self.path.read_text().count("\n"), 1)
        self.assertEqual(self.events()[0]["note"], "a b c [2J")

    def test_lines_from_several_writers_stay_whole(self):
        def write():
            for _ in range(20):
                step_log.append(self.path, ["x" * 100])

        self.folder.mkdir()
        writers = [threading.Thread(target=write) for _ in range(5)]
        for writer in writers:
            writer.start()
        for writer in writers:
            writer.join()
        lines = self.path.read_text().splitlines()
        self.assertEqual(len(lines), 100)
        self.assertTrue(all(line.endswith("," + "x" * 100) for line in lines))
        self.assertEqual(lines, sorted(lines))

    def test_failing_to_log_never_fails_the_step(self):
        self.patch(os.environ, {"STREAM_LOG_DIR": "relative"})
        code, _, err = self.run_main("log", "--step", "push")
        self.assertEqual(code, 0)
        self.assertIn("not logged", err)

    def test_does_not_write_through_a_link(self):
        self.folder.mkdir()
        other = self.folder / "other"
        other.write_text("")
        self.path.symlink_to(other)
        problem = step_log.record("push", "done", level="info")
        self.assertIn("not logged", problem)
        self.assertEqual(other.read_text(), "")

    def test_shows_what_was_asked_for(self):
        step_log.record("push", "done", 3, branch="", level="info")
        step_log.record("commit", "failed", 4, "implement-change", level="info")
        code, out, _ = self.run_main("show", "--pr", "4")
        self.assertEqual(code, 0)
        self.assertNotIn("push", out)
        self.assertIn(
            "info  app #4 feat/a  implement-change: commit failed", out
        )

    def test_cleans_what_it_shows(self):
        self.folder.mkdir()
        self.path.write_text("t,\x1b]0;x\x07\n")
        _, out, _ = self.run_main("show")
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\x07", out)

    def test_reads_only_whole_lines_and_then_the_rest(self):
        self.folder.mkdir()
        self.path.write_text("one\ntw")
        lines, offset = step_log.read_lines(self.path)
        self.assertEqual(lines, ["one"])
        with self.path.open("a") as log:
            log.write("o\n")
        self.assertEqual(step_log.read_lines(self.path, offset)[0], ["two"])

    def test_pr_actions_log_what_they_change(self):
        url = "https://github.com/o/app/pull/7"
        with (
            mock.patch.object(pr_actions, "create", return_value=url),
            mock.patch.object(pr_actions, "read_text", return_value="body"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            pr_actions.main(["create", "--title", "t", "--file", "f"])
        (event,) = self.events()
        self.assertEqual(
            (event["step"], event["status"], event["pr"], event["branch"]),
            ("open-pr", "done", "7", "feat/a"),
        )

    def test_pr_actions_log_whether_auto_merge_went_on(self):
        url = "https://github.com/o/app/pull/7"
        for merging, status in ((True, "done"), (False, "failed")):
            with (
                self.subTest(status),
                mock.patch.object(pr_actions, "create", return_value=url),
                mock.patch.object(pr_actions, "read_text", return_value="b"),
                mock.patch.object(
                    pr_actions,
                    "auto_merge_new",
                    return_value=(merging, "line"),
                ),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                self.path.unlink(missing_ok=True)
                pr_actions.main(
                    ["create", "--title", "t", "--file", "f", "--auto-merge"]
                )
                self.assertEqual(
                    [
                        (e["step"], e["status"], e["pr"], e["note"])
                        for e in self.events()
                    ],
                    [
                        ("open-pr", "done", "7", ""),
                        ("auto-merge", status, "7", "on"),
                    ],
                )

    def test_pr_actions_log_the_pr_they_are_given(self):
        with (
            mock.patch.object(pr_actions, "set_resolved", return_value="ok"),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            pr_actions.main(["resolve", "abc", "--pr", "7"])
        (event,) = self.events()
        self.assertEqual((event["step"], event["pr"]), ("resolve", "7"))

    def test_pr_actions_log_a_failure(self):
        error = pr_actions.Refused("no")
        with (
            mock.patch.object(pr_actions, "auto_merge_off", side_effect=error),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            pr_actions.main(["auto-merge", "7", "off"])
        (event,) = self.events()
        self.assertEqual(
            (event["step"], event["status"], event["pr"], event["note"]),
            ("auto-merge", "failed", "7", "off"),
        )


if __name__ == "__main__":
    unittest.main()
