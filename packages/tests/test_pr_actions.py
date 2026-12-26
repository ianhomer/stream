import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import pr_actions, run

SHA = "a" * 40
URL = "https://example.com/1"


def act(*args, text=None, results=None):
    """The exit code, the output and each gh call with what it was sent.

    results are what gh gives in turn. The last one is given from then on.
    """
    results = list(results or [json.dumps({"html_url": URL})])
    calls = []

    def output(command, cwd=None, data=None, limit=None):
        calls.append((command, data and data.decode()))
        found = results.pop(0) if len(results) > 1 else results[0]
        if isinstance(found, Exception):
            raise found
        return found

    printed = io.StringIO()
    with (
        tempfile.TemporaryDirectory() as temp,
        mock.patch.object(run, "output", output),
        mock.patch.object(run.time, "sleep"),
        contextlib.redirect_stdout(printed),
        contextlib.redirect_stderr(printed),
    ):
        arguments = list(args)
        if text is not None:
            file = Path(temp) / "text"
            file.write_text(text)
            arguments += ["--file", str(file)]
        code = pr_actions.main(arguments)
    return code, printed.getvalue(), calls


def review(**changed):
    return json.dumps(
        {
            "body": "**Verdict:** Approve",
            "findings": [],
            "open": 0,
            **changed,
        }
    )


def sent(call):
    """The path and payload of a call that posts something."""
    command, data = call
    return command[2].removeprefix("repos/{owner}/{repo}/"), json.loads(data)


class ReviewTest(unittest.TestCase):
    def test_no_findings(self):
        code, text, calls = act("review", "1", SHA, text=review())
        self.assertEqual(code, 0)
        self.assertIn(URL, text)
        path, payload = sent(calls[0])
        self.assertEqual(path, "pulls/1/reviews")
        self.assertEqual(payload["event"], "COMMENT")
        self.assertEqual(payload["commit_id"], SHA)
        path, payload = sent(calls[1])
        self.assertEqual(path, f"statuses/{SHA}")
        self.assertEqual(payload["state"], "success")
        self.assertEqual(payload["target_url"], URL)

    def test_puts_each_finding_in_its_place(self):
        findings = [
            {"path": "a.md", "line": 3, "body": "**MUST** inline"},
            {"path": "a.md", "body": "**SHOULD** on the file"},
            {"body": "**COULD** on the PR"},
        ]
        text = review(findings=findings, open=4)
        code, _, calls = act("review", "1", SHA, text=text)
        self.assertEqual(code, 0)
        posted = [sent(call) for call in calls]
        self.assertEqual(
            [path for path, _ in posted],
            [
                "pulls/1/reviews",
                "pulls/1/comments",
                "issues/1/comments",
                f"statuses/{SHA}",
            ],
        )
        self.assertEqual(
            posted[0][1]["comments"], [{**findings[0], "side": "RIGHT"}]
        )
        self.assertEqual(posted[1][1]["subject_type"], "file")
        self.assertEqual(posted[3][1]["state"], "failure")
        self.assertEqual(posted[3][1]["description"], "4 findings remaining")

    def test_refuses_before_posting_anything(self):
        finding = {"body": "**COULD** text"}
        for name, text in {
            "an approval": review(event="APPROVE"),
            "no body": review(body=" "),
            "a body that a re-review would not find": review(body="Fine"),
            "fewer open than found": review(findings=[finding]),
            "open that is not a number": review(open="none"),
            "a line with no path": review(
                findings=[{**finding, "line": 1}], open=1
            ),
            "an empty finding": review(findings=[{"body": ""}], open=1),
            "no list of findings": review(findings=None),
            "a finding that is text": review(findings=["body"], open=1),
            "a body that is not text": review(
                findings=[{"body": None}], open=1
            ),
            "a line that is not a number": review(
                findings=[{**finding, "path": "a.md", "line": "3"}], open=1
            ),
            "a line before the first": review(
                findings=[{**finding, "path": "a.md", "line": 0}], open=1
            ),
            "not JSON": "text",
        }.items():
            with self.subTest(name):
                code, _, calls = act("review", "1", SHA, text=text)
                self.assertEqual((code, calls), (1, []))

    def test_a_failure_part_way_sets_no_status(self):
        text = review(findings=[{"body": "**COULD** text"}], open=1)
        results = [
            json.dumps({"html_url": URL}),
            run.CommandError(["gh"], 1, "HTTP 422"),
        ]
        code, printed, calls = act(
            "review", "1", SHA, text=text, results=results
        )
        self.assertEqual(code, 1)
        self.assertIn(f"review: {URL}", printed)
        self.assertEqual(len(calls), 2)


class ActionsTest(unittest.TestCase):
    def test_posts_only_once(self):
        faults = (
            run.TimedOut(["gh"], 60),
            run.CommandError(["gh"], 1, "gh: Bad Gateway (HTTP 502)"),
        )
        commands = (
            ("comment", "1"),
            ("reply", "1", "2"),
            ("create", "--title", "t", "--base", "b"),
        )
        for fault in faults:
            for args in commands:
                with self.subTest((str(fault), args)):
                    code, text, calls = act(*args, text="b", results=[fault])
                    self.assertEqual((code, len(calls)), (1, 1))
                    self.assertIn("look before trying again", text)

    def test_a_rejection_did_not_go_through(self):
        fault = run.CommandError(["gh"], 1, "gh: Invalid (HTTP 422)")
        code, text, _ = act("comment", "1", text="b", results=[fault])
        self.assertEqual(code, 1)
        self.assertNotIn("look before", text)

    def test_repeats_what_does_no_harm(self):
        fault = run.TimedOut(["gh"], 60)
        for args in (
            ("resolve", "PRRT_a"),
            ("auto-merge", "1", "off"),
            ("underway", SHA),
        ):
            with self.subTest(args):
                code, _, calls = act(*args, results=[fault, "{}"])
                self.assertEqual((code, len(calls)), (0, 2))

    def test_never_merges_or_approves_directly(self):
        _, _, calls = act("auto-merge", "1", "on")
        self.assertEqual(
            calls[0][0], ["gh", "pr", "merge", "1", "--auto", "--squash"]
        )
        for args in (("merge", "1"), ("approve", "1")):
            with self.subTest(args), self.assertRaises(SystemExit):
                act(*args)

    def test_creates_against_the_default_branch(self):
        _, _, calls = act(
            "create", "--title", "t", text="b", results=["trunk", URL]
        )
        command, data = calls[1]
        self.assertEqual(command[command.index("--base") + 1], "trunk")
        self.assertEqual(data, "b")

    def test_edits_only_what_is_given(self):
        _, _, calls = act("edit", "1", "--base", "main", results=[URL])
        self.assertEqual(
            calls, [(["gh", "pr", "edit", "1", "--base", "main"], None)]
        )
        code, _, calls = act("edit", "1")
        self.assertEqual((code, calls), (1, []))

    def test_waits_for_mergeable(self):
        unknown = json.dumps({"state": "OPEN", "mergeable": "UNKNOWN"})
        known = json.dumps({"state": "OPEN", "mergeable": "CONFLICTING"})
        _, text, calls = act("view", "1", results=[unknown, known])
        self.assertEqual(len(calls), 2)
        self.assertIn("CONFLICTING", text)

    def test_waits_for_checks_to_finish(self):
        def found(*checks):
            return json.dumps({"statusCheckRollup": list(checks)})

        review = {"context": "review", "state": "SUCCESS"}
        running = {"name": "lint", "conclusion": ""}
        done = {"name": "lint", "conclusion": "FAILURE"}
        results = [found(review), found(running), found(done)]
        with mock.patch.object(pr_actions.time, "sleep"):
            _, text, _ = act("checks", "1", "--wait", results=results)
        self.assertIn("failure: lint", text)

    def test_waits_for_the_named_check_of_the_pushed_commit(self):
        def found(head, *names):
            checks = [{"name": n, "conclusion": "SUCCESS"} for n in names]
            return json.dumps({"headRefOid": head, "statusCheckRollup": checks})

        old, new = "a" * 40, "b" * 40
        results = [found(old, "lint"), found(new, "quick")]
        results.append(found(new, "quick", "lint"))
        with mock.patch.object(pr_actions.time, "sleep"):
            _, text, calls = act(
                "checks",
                "1",
                "--commit",
                new,
                "--wait",
                "lint",
                results=results,
            )
        self.assertEqual(len(calls), 3)
        self.assertIn("success: lint", text)

    def test_counts_every_check_of_a_name(self):
        results = [("lint", "not finished"), ("lint", "success")]
        self.assertTrue(pr_actions.unfinished(results, ["lint"]))

    def test_lists_checks(self):
        found = {
            "statusCheckRollup": [
                {"name": "lint", "conclusion": "FAILURE"},
                {"name": "test", "conclusion": ""},
                {"context": "review", "state": "PENDING"},
            ]
        }
        _, text, _ = act("checks", "1", results=[json.dumps(found)])
        self.assertEqual(
            text.splitlines(),
            ["failure: lint", "not finished: test", "pending: review"],
        )

    def test_a_comment_on_a_file_needs_the_commit(self):
        code, _, calls = act("comment", "1", "--path", "a.md", text="text")
        self.assertEqual((code, calls), (1, []))

    def test_refuses_an_empty_text(self):
        code, _, calls = act("comment", "1", text="\n")
        self.assertEqual((code, calls), (1, []))


if __name__ == "__main__":
    unittest.main()
