import sys
import time
import unittest
from unittest import mock

from stream import run


def python(code):
    return [sys.executable, "-c", code]


class OutputTest(unittest.TestCase):
    def test_gives_what_it_prints(self):
        self.assertEqual(run.output(python("print('a\\nb')")), "a\nb")

    def test_passes_data_on(self):
        code = "import sys; print(sys.stdin.read().upper())"
        self.assertEqual(run.output(python(code), data=b"text"), "TEXT")

    def test_reads_nothing_without_data(self):
        code = "import sys; print(repr(sys.stdin.read()))"
        self.assertEqual(run.output(python(code)), "''")

    def test_fails_with_the_message_and_code(self):
        with self.assertRaisesRegex(run.CommandError, "^broken$") as caught:
            run.output(python("import sys; print('broken', file=sys.stderr);"
                              "sys.exit(3)"))
        self.assertEqual(caught.exception.code, 3)

    def test_a_missing_command(self):
        with self.assertRaises(run.CommandError) as caught:
            run.output(["no-such-command-here"])
        self.assertEqual(caught.exception.code, 127)

    def test_stops_at_the_limit_with_all_it_started(self):
        # The child keeps the output open, so waiting for it would hang
        code = (
            "import subprocess, sys, time;"
            "subprocess.Popen([sys.executable, '-c', 'import time;"
            "time.sleep(20)']); time.sleep(20)"
        )
        started = time.monotonic()
        with self.assertRaisesRegex(run.TimedOut, "stopped after 0.5s"):
            run.output(python(code), limit=0.5)
        self.assertLess(time.monotonic() - started, 10)


class RepeatableTest(unittest.TestCase):
    def attempt(self, *results):
        with (
            mock.patch.object(run, "output", side_effect=results) as output,
            mock.patch.object(run.time, "sleep"),
        ):
            try:
                return run.repeatable(["gh"], limit=5), output.call_count
            except run.CommandError as error:
                return error, output.call_count

    def test_tries_again_after_a_passing_fault(self):
        for fault in (
            run.TimedOut(["gh"], 5),
            run.CommandError(["gh"], 1, "gh: Bad Gateway (HTTP 502)"),
            run.CommandError(["gh"], 1, "unexpected EOF"),
            run.CommandError(["git"], 1, "error: cannot lock ref 'refs/x'"),
        ):
            with self.subTest(str(fault)):
                self.assertEqual(self.attempt(fault, "found"), ("found", 2))

    def test_does_not_repeat_another_failure(self):
        fault = run.CommandError(["gh"], 1, "gh: Not Found (HTTP 404)")
        self.assertEqual(self.attempt(fault, "found"), (fault, 1))

    def test_gives_up(self):
        fault = run.TimedOut(["gh"], 5)
        self.assertEqual(self.attempt(fault, fault, fault), (fault, 3))


if __name__ == "__main__":
    unittest.main()
