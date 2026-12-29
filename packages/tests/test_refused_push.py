import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import agent, refused_push


class RefusedPushTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)

    def run_with(self, text=None):
        if text is not None:
            agent.config_file(self.directory).write_text(text)
        out, error = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(agent, "settings_dir", lambda: self.directory),
            mock.patch.object(
                agent, "config_dir", lambda: self.directory / "old"
            ),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(error),
        ):
            self.assertEqual(refused_push.main([]), 0)
        return out.getvalue(), error.getvalue()

    def test_nothing_without_a_config_file(self):
        self.assertEqual(self.run_with(), ("", ""))

    def test_nothing_when_off(self):
        self.assertEqual(self.run_with("protect_workflows = false\n"), ("", ""))

    def test_the_page_when_on(self):
        out, error = self.run_with("protect_workflows = true\n")
        self.assertEqual(out, f"{refused_push.PAGE}\n")
        self.assertEqual(error, "")
        self.assertTrue(refused_push.PAGE.is_file())

    def test_the_page_when_the_config_cant_be_understood(self):
        for text in ("protect_workflows =", 'protect_workflows = "no"'):
            with self.subTest(text):
                out, error = self.run_with(text)
                self.assertEqual(out, f"{refused_push.PAGE}\n")
                self.assertIn("Tell the user", error)

    def test_the_page_when_the_config_cant_be_read(self):
        agent.config_file(self.directory).mkdir()
        out, error = self.run_with()
        self.assertEqual(out, f"{refused_push.PAGE}\n")
        self.assertIn("Can't read", error)


if __name__ == "__main__":
    unittest.main()
