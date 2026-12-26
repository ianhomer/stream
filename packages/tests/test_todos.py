import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import todos


class UntickedTest(unittest.TestCase):
    def test_finds_each_unticked_todo(self):
        body = "- [ ] one\n* [ ] two\n  1. [ ] three\n> - [ ] four\n"
        self.assertEqual(todos.unticked(body), ["one", "two", "three", "four"])

    def test_passes_ticked_todos(self):
        self.assertEqual(todos.unticked("- [x] one\n- [X] two\nUse `- [ ]`."), [])

    def test_leaves_out_comments_and_code_blocks(self):
        body = "<!--\n- [ ] a\n-->\n```markdown\n- [ ] b\n```\n~~~\n- [ ] c\n~~~\n"
        self.assertEqual(todos.unticked(body), [])

    def test_finds_a_todo_after_a_comment_and_a_code_block(self):
        body = "<!-- a -->\n```\ncode\n```\n<!--\n--> \n- [ ] one"
        self.assertEqual(todos.unticked(body), ["one"])


class MainTest(unittest.TestCase):
    def run_with(self, body):
        with tempfile.TemporaryDirectory() as directory:
            event = Path(directory, "event.json")
            event.write_text(json.dumps({"pull_request": {"body": body}}))
            with mock.patch.dict(os.environ, GITHUB_EVENT_PATH=str(event)):
                with contextlib.redirect_stdout(io.StringIO()):
                    return todos.main([])

    def test_fails_on_an_unticked_todo(self):
        self.assertEqual(self.run_with("- [ ] one"), 1)

    def test_passes_with_no_description(self):
        self.assertEqual(self.run_with(None), 0)
