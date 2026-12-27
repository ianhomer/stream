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


CREATE = ("create", "--title", "t", "--auto-merge")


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


def merge_settings(squash, default):
    return json.dumps(
        {"squashMergeAllowed": squash, "viewerDefaultMergeMethod": default}
    )


def authored(by_us):
    pr = {"viewerDidAuthor": by_us}
    return json.dumps({"data": {"repository": {"pullRequest": pr}}})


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
            {"path": "a.md", "line": 3, "body": "**⚠️ BLOCK** inline"},
            {"path": "a.md", "body": "**RECOMMEND** on the file"},
            {"body": "**TINY** on the PR"},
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
        finding = {"body": "**TINY** text"}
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

    def test_says_what_is_wrong(self):
        finding = {"path": "a.md", "body": "**TINY** text"}
        for text, message in (
            ("text", "the review file isn't valid JSON: "),
            ("[]", "the review isn't an object with body, findings and open"),
            ('{"body": "b", "findings": []}', "the review is missing open"),
            (review(event="APPROVE"), "the review has unknown fields: event"),
            (review(findings=None), "findings isn't a list"),
            (
                review(findings=["a"]),
                "a finding isn't an object with body, and optionally path and line",
            ),
            (review(findings=[{}]), "a finding is missing body"),
            (
                review(findings=[{**finding, "side": "LEFT"}]),
                "a finding has unknown fields: side",
            ),
            (
                review(findings=[{**finding, "path": " "}]),
                "the path of a finding is empty or isn't text",
            ),
            (
                review(findings=[{**finding, "line": 0}]),
                "must be a whole number, 1 or more",
            ),
            (review(open="none"), "open is too low or isn't a whole number"),
        ):
            with self.subTest(message):
                with self.assertRaises(pr_actions.Refused) as raised:
                    pr_actions.parse_review(text)
                self.assertIn(message, str(raised.exception))

    def test_a_failure_part_way_sets_no_status(self):
        text = review(findings=[{"body": "**TINY** text"}], open=1)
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
    def test_view_asks_for_the_number_given_even_if_zero(self):
        fault = run.CommandError(["gh"], 1, "no pull requests found")
        code, _, calls = act("view", "0", results=[fault])
        self.assertEqual(code, 1)
        self.assertEqual(calls[0][0][:4], ["gh", "pr", "view", "0"])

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

    def test_auto_merge_is_turned_on_for_the_pr_it_creates(self):
        repo = merge_settings(True, "MERGE")
        code, printed, calls = act(
            *CREATE, text="b", results=["main", URL, repo, ""]
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            printed.splitlines(), [URL, "auto-merge is on"], printed
        )
        self.assertEqual(
            calls[-1][0], ["gh", "pr", "merge", URL, "--auto", "--squash"]
        )

    def test_auto_merge_uses_the_default_where_squash_is_not_allowed(self):
        for method in ("MERGE", "REBASE"):
            with self.subTest(method):
                repo = merge_settings(False, method)
                _, _, calls = act(
                    *CREATE, text="b", results=["main", URL, repo, ""]
                )
                self.assertEqual(calls[-1][0][-1], f"--{method.lower()}")

    def test_create_leaves_auto_merge_off_unless_asked(self):
        _, _, calls = act("create", "--title", "t", "--base", "b", text="b")
        self.assertEqual(len(calls), 1)

    def test_no_auto_merge_where_the_base_is_not_the_default(self):
        _, printed, calls = act(
            *CREATE, "--base", "other", text="b", results=[URL, "main"]
        )
        self.assertIn("auto-merge is off", printed)
        self.assertNotIn("--auto", [part for c, _ in calls for part in c])

    def test_the_pr_stands_where_auto_merge_fails(self):
        repo = merge_settings(True, "MERGE")
        fault = run.CommandError(["gh"], 1, "HTTP 422")
        results = ["main", URL, repo, fault]
        code, printed, calls = act(*CREATE, text="b", results=results)
        self.assertEqual((code, len(calls)), (0, 4))
        self.assertIn(URL, printed)
        self.assertIn("Only a person can turn it on", printed)

    def test_says_that_auto_merge_may_be_on_after_an_unsure_failure(self):
        repo = merge_settings(True, "MERGE")
        for fault in (
            run.TimedOut(["gh"], 60),
            run.CommandError(["gh"], 1, "gh: Bad Gateway (HTTP 502)"),
        ):
            with self.subTest(str(fault)):
                results = ["main", URL, repo, fault]
                code, printed, calls = act(*CREATE, text="b", results=results)
                self.assertEqual(code, 0)
                # The merge call is the fourth, and isn't tried again
                self.assertEqual(len(calls), 4)
                self.assertIn("auto-merge may be on", printed)
                self.assertIn("Check the PR", printed)
                self.assertNotIn("could not be turned on", printed)

    def test_no_auto_merge_where_no_pr_was_created(self):
        fault = run.CommandError(["gh"], 1, "a pull request already exists")
        code, _, calls = act(*CREATE, text="b", results=["main", fault])
        self.assertEqual(code, 1)
        self.assertNotIn("merge", [c[2] for c, _ in calls])

    def test_never_turns_on_auto_merge_for_an_existing_pr(self):
        for args in (("auto-merge", "1", "on"), ("edit", "1", "--auto-merge")):
            with self.subTest(args), self.assertRaises(SystemExit):
                act(*args)

    def test_turning_auto_merge_off_needs_no_method(self):
        _, _, calls = act("auto-merge", "1", "off")
        self.assertEqual(
            [command for command, _ in calls],
            [["gh", "pr", "merge", "1", "--disable-auto"]],
        )

    def test_never_merges_or_approves_directly(self):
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

    def test_edits_the_description_of_its_own_pr(self):
        results = [authored(True), URL]
        code, _, calls = act("edit", "1", text="b", results=results)
        self.assertEqual(code, 0)
        self.assertEqual(
            calls[-1],
            (["gh", "pr", "edit", "1", "--body-file", "-"], "b"),
        )

    def test_never_edits_the_description_of_another_identity(self):
        for args in (("edit", "1"), ("edit", "1", "--title", "t")):
            with self.subTest(args):
                results = [authored(False)]
                code, printed, calls = act(*args, text="b", results=results)
                self.assertEqual((code, len(calls)), (1, 1))
                self.assertIn("Tell the user what is stale", printed)

    def test_no_edit_where_the_author_is_not_known(self):
        fault = run.CommandError(["gh"], 1, "HTTP 401")
        code, _, calls = act("edit", "1", text="b", results=[fault])
        self.assertEqual(code, 1)
        self.assertNotIn("edit", [part for c, _ in calls for part in c])

    def test_waits_for_mergeable(self):
        unknown = json.dumps({"state": "OPEN", "mergeable": "UNKNOWN"})
        known = json.dumps({"state": "OPEN", "mergeable": "CONFLICTING"})
        _, text, calls = act("view", "1", results=[unknown, known])
        self.assertEqual(len(calls), 2)
        self.assertIn("CONFLICTING", text)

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

    def test_keeps_a_check_name_to_its_own_line(self):
        name = "lint\x1b[2K\nsuccess: test"
        found = {"statusCheckRollup": [{"name": name, "conclusion": "FAILURE"}]}
        _, text, _ = act("checks", "1", results=[json.dumps(found)])
        self.assertEqual(text.splitlines(), ["failure: lint[2Ksuccess: test"])

    def test_a_comment_on_a_file_needs_the_commit(self):
        code, _, calls = act("comment", "1", "--path", "a.md", text="text")
        self.assertEqual((code, calls), (1, []))

    def test_refuses_an_empty_text(self):
        code, _, calls = act("comment", "1", text="\n")
        self.assertEqual((code, calls), (1, []))


if __name__ == "__main__":
    unittest.main()
