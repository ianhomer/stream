import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import agent, pr_actions, run

SHA = "a" * 40
URL = "https://example.com/1"


def pr_with(reviews=(), threads=(), comments=()):
    """What the query for all of a PR gives."""

    def listed(nodes):
        return {"pageInfo": {}, "nodes": list(nodes)}

    pr = {
        "files": listed([]),
        "reviews": listed(reviews),
        "reviewThreads": listed(
            {"id": "T", "path": path, "comments": listed([node])}
            for path, node in threads
        ),
        "comments": listed(comments),
    }
    return json.dumps({"data": {"repository": {"pullRequest": pr}}})


def is_lookup(command):
    return any("reviewThreads(" in part for part in command)


@contextlib.contextmanager
def settings_in(root, settings=None, old=None):
    """Use settings under root, never the ones on this machine."""
    new_dir, old_dir = root / "settings", root / "old-settings"
    for directory, text in ((new_dir, settings), (old_dir, old)):
        if text is not None:
            directory.mkdir()
            agent.config_file(directory).write_text(text)
    with (
        mock.patch.object(agent, "settings_dir", lambda: new_dir),
        mock.patch.object(agent, "config_dir", lambda: old_dir),
    ):
        yield


def act(*args, text=None, results=None, settings=None, old=None):
    """The exit code, the output and each gh call with what it was sent.

    results are what gh gives in turn. The last one is given from then on.
    settings and old are the text of the new and old config.toml, if any.
    """
    results = list(results or [json.dumps({"html_url": URL})])
    calls = []

    def output(command, cwd=None, data=None, limit=None):
        # A PR with nothing on it yet. Not kept, as it posts nothing
        if is_lookup(command):
            return pr_with()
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
        settings_in(Path(temp), settings, old),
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
        self.assertEqual(
            payload["body"], pr_actions.marked("**Verdict:** Approve")
        )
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
            posted[0][1]["comments"],
            [
                {
                    **findings[0],
                    "body": pr_actions.marked(findings[0]["body"]),
                    "side": "RIGHT",
                }
            ],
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


TIMED_OUT = run.TimedOut(["gh", "api"], run.LIMIT)
REJECTED = run.CommandError(
    ["gh"], 1, "gh: Line could not be resolved (HTTP 422)"
)


class GitHub:
    """Holds what's posted to a PR, and can fail a post.

    faults maps the number of a post, from 1, to the error it gives, and
    whether it went through all the same.
    """

    def __init__(self, faults=None):
        self.faults = faults or {}
        self.posts = []
        self.reviews, self.threads, self.comments = [], [], []
        self.statuses = []
        self.tries = 0

    def node(self, body, **more):
        url = f"{URL}#{len(self.posts)}"
        self.posts.append(url)
        return {
            "url": url,
            "body": body,
            "viewerDidAuthor": True,
            "createdAt": "2026-01-01T00:00:00Z",
            **more,
        }

    def keep(self, path, payload):
        if path.startswith("statuses/"):
            self.statuses.append((path, payload["state"]))
            return {}
        node = self.node(payload["body"])
        if path.endswith("/reviews"):
            node["databaseId"] = len(self.posts)
            node["submittedAt"] = "2026-01-01T00:00:00Z"
            node["commit"] = {"oid": payload["commit_id"]}
            self.reviews.append(node)
            for c in payload["comments"]:
                # Made before the review that holds it was submitted
                inline = self.node(
                    c["body"],
                    createdAt="2025-12-31T23:59:59Z",
                    pullRequestReview={"databaseId": node["databaseId"]},
                )
                self.threads.append((c["path"], inline))
        elif path.startswith("pulls/"):
            self.threads.append((payload["path"], node))
        else:
            self.comments.append(node)
        return {"html_url": node["url"]}

    def output(self, command, cwd=None, data=None, limit=None):
        if is_lookup(command):
            return pr_with(self.reviews, self.threads, self.comments)
        path, payload = sent((command, data.decode()))
        self.tries += 1
        error, went_through = self.faults.pop(self.tries, (None, True))
        found = self.keep(path, payload) if went_through else None
        if error:
            raise error
        return json.dumps(found)

    def review(self, text):
        printed = io.StringIO()
        with (
            tempfile.TemporaryDirectory() as temp,
            mock.patch.object(run, "output", self.output),
            mock.patch.object(run.time, "sleep"),
            settings_in(Path(temp)),
            contextlib.redirect_stdout(printed),
            contextlib.redirect_stderr(printed),
        ):
            file = Path(temp) / "text"
            file.write_text(text)
            arguments = ["review", "1", SHA, "--file", str(file)]
            code = pr_actions.main(arguments)
        return code, printed.getvalue()

    def counts(self):
        return len(self.reviews), len(self.threads), len(self.comments)


class RecoveryTest(unittest.TestCase):
    """Posts 1 to 4 are the review, a file finding, a PR one and the status."""

    TEXT = review(
        findings=[
            {"path": "a.md", "line": 3, "body": "**TINY** inline"},
            {"path": "a.md", "body": "**TINY** on the file"},
            {"body": "**TINY** on the PR"},
        ],
        open=3,
    )

    def assert_complete(self, github):
        self.assertEqual(github.counts(), (1, 2, 1))
        self.assertEqual(github.statuses[-1], (f"statuses/{SHA}", "failure"))

    def test_posts_once_what_may_have_gone_through(self):
        for post in (1, 2, 3, 4):
            for went_through in (True, False):
                with self.subTest(post=post, went_through=went_through):
                    github = GitHub({post: (TIMED_OUT, went_through)})
                    code, printed = github.review(self.TEXT)
                    self.assertEqual(code, 0, printed)
                    self.assert_complete(github)

    def test_a_second_run_posts_only_what_is_missing(self):
        for post in (1, 2, 3, 4):
            with self.subTest(post=post):
                github = GitHub({post: (REJECTED, False)})
                code, printed = github.review(self.TEXT)
                self.assertEqual(code, 1)
                self.assertEqual(github.statuses, [])
                self.assertIn("run the same command again", printed)
                code, printed = github.review(self.TEXT)
                self.assertEqual(code, 0, printed)
                self.assert_complete(github)

    def test_an_older_comment_is_not_taken_for_a_finding(self):
        for post, body, path in (
            (2, "**TINY** on the file", "a.md"),
            (3, "**TINY** on the PR", None),
        ):
            with self.subTest(body):
                github = GitHub({post: (REJECTED, False)})
                older = github.node(body, createdAt="2025-01-01T00:00:00Z")
                if path:
                    github.threads.append((path, older))
                else:
                    github.comments.append(older)
                code, _ = github.review(self.TEXT)
                self.assertEqual(code, 1)
                code, printed = github.review(self.TEXT)
                self.assertEqual(code, 0, printed)
                self.assertNotIn(f"{older['url']} (already posted)", printed)
                threads = 3 if path else 2
                comments = 1 if path else 2
                self.assertEqual(github.counts(), (1, threads, comments))

    def test_says_what_was_and_was_not_posted(self):
        github = GitHub({3: (REJECTED, False)})
        code, printed = github.review(self.TEXT)
        self.assertEqual(code, 1)
        self.assertIn(f"Posted: the review, {URL}#0", printed)
        self.assertIn("- finding: **TINY** on the PR", printed)
        self.assertIn("- the review status", printed)
        self.assertNotIn("- finding: **TINY** on the file", printed)
        self.assertNotIn("- the review\n", printed)

    def test_a_rejected_review_posts_nothing(self):
        github = GitHub({1: (REJECTED, False)})
        code, printed = github.review(self.TEXT)
        self.assertEqual(code, 1)
        self.assertEqual(github.tries, 1)
        self.assertEqual(github.counts(), (0, 0, 0))
        self.assertIn("Posted: nothing", printed)
        self.assertIn("Fix the JSON", printed)

    def test_gives_up_when_it_keeps_failing(self):
        github = GitHub({1: (TIMED_OUT, False), 2: (TIMED_OUT, False)})
        code, printed = github.review(self.TEXT)
        self.assertEqual(code, 1)
        self.assertEqual(github.tries, 2)
        self.assertEqual(github.statuses, [])
        self.assertIn("- the review\n", printed)

    def test_posts_nothing_where_it_cannot_look(self):
        github = GitHub()
        github.output = mock.Mock(side_effect=TIMED_OUT)
        code, printed = github.review(self.TEXT)
        self.assertEqual(code, 1)
        self.assertIn("Posted: nothing", printed)
        for call in github.output.call_args_list:
            self.assertTrue(is_lookup(call.args[0]))

    def test_a_review_of_another_commit_or_author_does_not_count(self):
        for name, change in {
            "commit": {"commit": {"oid": "b" * 40}},
            "author": {"viewerDidAuthor": False},
            "draft": {"submittedAt": None},
        }.items():
            with self.subTest(name):
                github = GitHub()
                github.review(review())
                github.reviews[0].update(change)
                code, _ = github.review(review())
                self.assertEqual(code, 0)
                self.assertEqual(len(github.reviews), 2)

    def test_a_line_finding_that_a_posted_review_lacks_is_posted(self):
        github = GitHub()
        github.review(review())
        finding = {"path": "a.md", "line": 3, "body": "**TINY** new"}
        code, printed = github.review(review(findings=[finding], open=1))
        self.assertEqual(code, 0, printed)
        self.assertEqual(github.counts(), (1, 1, 0))

    def test_posts_each_of_two_findings_that_say_the_same(self):
        finding = {"body": "**TINY** same"}
        text = review(findings=[finding, finding], open=2)
        github = GitHub({3: (TIMED_OUT, False)})
        code, printed = github.review(text)
        self.assertEqual(code, 0, printed)
        self.assertEqual(github.counts(), (1, 0, 2))


class ModeTest(unittest.TestCase):
    COMMANDS = (
        (("review", "1", SHA), review()),
        (("underway", SHA), None),
        (("result", SHA, "--open", "0", "--url", URL), None),
    )

    def assert_refused(self, reason, **files):
        for args, text in self.COMMANDS:
            with self.subTest(args[0], **files):
                code, printed, calls = act(*args, text=text, **files)
                self.assertEqual((code, calls), (1, []))
                self.assertIn(f"{args[0]} refused", printed)
                self.assertIn(reason, printed)

    def test_manual_mode_posts_no_review(self):
        self.assert_refused("manual mode", settings='mode = "manual"\n')
        self.assert_refused("manual mode", old='mode = "manual"\n')

    def test_a_mode_that_cant_be_read_posts_no_review(self):
        for text in ("[", 'mode = "other"\n', "mode = 1\n"):
            self.assert_refused("can't be read", settings=text)
        self.assert_refused("can't be read", old="[")

    def test_posts_in_stream_mode_or_with_no_saved_mode(self):
        for files in (
            {},
            {"settings": 'mode = "stream"\n'},
            {"settings": "", "old": 'mode = "manual"\n'},
        ):
            with self.subTest(**files):
                code, _, calls = act("underway", SHA, **files)
                self.assertEqual((code, len(calls)), (0, 1))

    def test_manual_mode_still_replies_and_resolves(self):
        manual = 'mode = "manual"\n'
        for args, text in (
            (("reply", "1", "2"), "Fixed"),
            (("comment", "1"), "Done"),
            (("resolve", "T"), None),
        ):
            with self.subTest(args[0]):
                code, _, calls = act(*args, text=text, settings=manual)
                self.assertEqual((code, len(calls)), (0, 1))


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
            ("underway", SHA),
        ):
            with self.subTest(args):
                code, _, calls = act(*args, results=[fault, "{}"])
                self.assertEqual((code, len(calls)), (0, 2))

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
        self.assertEqual(data, pr_actions.marked("b"))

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
            (
                ["gh", "pr", "edit", "1", "--body-file", "-"],
                pr_actions.marked("b"),
            ),
        )

    def test_never_edits_the_description_of_another_identity(self):
        for args in (("edit", "1"), ("edit", "1", "--title", "t")):
            with self.subTest(args):
                results = [authored(False)]
                code, printed, calls = act(*args, text="b", results=results)
                self.assertEqual((code, len(calls)), (1, 1))
                self.assertIn("Tell the user what's stale", printed)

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


class MarkTest(unittest.TestCase):
    def test_marks_once(self):
        once = pr_actions.marked("Text\n")
        self.assertEqual(once, f"Text\n\n{pr_actions.MARK}")
        for body in (once, once.replace("\n", "\r\n"), f"{once}\n"):
            with self.subTest(body):
                self.assertEqual(pr_actions.marked(body), body)

    def test_only_a_mark_at_the_end_counts(self):
        mark = pr_actions.MARK
        for body in (
            f"```\n{mark}\n```",
            f"````md\n```\n{mark}\n```\n````",
            f"{mark}\n\nMore",
        ):
            with self.subTest(body):
                self.assertEqual(pr_actions.marked(body), f"{body}\n\n{mark}")

    def test_marks_all_that_is_posted(self):
        end = f"\n\n{pr_actions.MARK}"
        for args in (("comment", "1"), ("reply", "1", "2")):
            with self.subTest(args):
                code, printed, calls = act(*args, text="**Declined:** no")
                self.assertEqual(code, 0, printed)
                body = json.loads(calls[-1][1])["body"]
                self.assertEqual(body, f"**Declined:** no{end}")
        code, printed, calls = act(
            "create", "--title", "t", "--base", "main", text="Why"
        )
        self.assertEqual(code, 0, printed)
        self.assertEqual(calls[-1][1], f"Why{end}")


if __name__ == "__main__":
    unittest.main()
