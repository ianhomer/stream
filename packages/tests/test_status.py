import unittest
from datetime import datetime, timezone

from stream import status

NOW = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)


def review(state, created="2026-01-01T11:50:00Z", description=""):
    return {
        "context": "review",
        "state": state,
        "description": description,
        "createdAt": created,
    }


def pull_request(*contexts, threads=(), more=False, **fields):
    nodes = [
        {"isResolved": resolved, "comments": {"totalCount": count}}
        for resolved, count in threads
    ]
    rollup = {
        "contexts": {
            "pageInfo": {"hasNextPage": more},
            "nodes": list(contexts),
        }
    }
    return {
        "number": 1,
        "title": "title",
        "url": "url",
        "isDraft": False,
        "mergeable": "MERGEABLE",
        "reviewDecision": None,
        "author": None,
        "autoMergeRequest": None,
        "reviewThreads": {
            "pageInfo": {"hasNextPage": False},
            "nodes": nodes,
        },
        "commits": {"nodes": [{"commit": {"statusCheckRollup": rollup}}]},
        **fields,
    }


class AssessTest(unittest.TestCase):
    def assess(self, pr):
        return status.assess(pr, NOW)

    def test_a_commit_with_no_review_status_is_due(self):
        found = self.assess(pull_request())
        self.assertEqual(found["review"], "due")
        self.assertEqual(found["agent"], ["review it"])
        self.assertEqual(found["user"], [])

    def test_a_pending_review_is_underway(self):
        found = self.assess(pull_request(review("PENDING")))
        self.assertEqual(found["review"], "underway")
        self.assertEqual(found["agent"], [])

    def test_an_old_pending_review_is_due(self):
        pr = pull_request(review("PENDING", "2026-01-01T09:00:00Z"))
        self.assertEqual(self.assess(pr)["review"], "due")

    def test_findings_are_for_the_agent(self):
        pr = pull_request(
            review("FAILURE", description="2 findings remaining"),
            threads=[(False, 1), (True, 2)],
        )
        found = self.assess(pr)
        self.assertEqual(found["unresolved"], 1)
        self.assertEqual(found["detail"], "2 findings remaining")
        self.assertEqual(found["agent"], ["address the findings"])
        self.assertEqual(found["user"], [])

    def test_a_replied_thread_may_wait_on_the_user(self):
        pr = pull_request(review("FAILURE"), threads=[(False, 2)])
        self.assertEqual(len(self.assess(pr)["user"]), 1)

    def test_a_passed_review_waits_for_approval(self):
        pr = pull_request(review("SUCCESS"), reviewDecision="REVIEW_REQUIRED")
        self.assertEqual(self.assess(pr)["user"], ["approve it"])

    def test_a_ready_pr_without_auto_merge_waits_for_a_merge(self):
        pr = pull_request(review("SUCCESS"))
        self.assertEqual(self.assess(pr)["user"], ["merge it"])

    def test_a_pr_of_unknown_mergeability_is_not_ready(self):
        pr = pull_request(review("SUCCESS"), mergeable="UNKNOWN")
        found = self.assess(pr)
        self.assertEqual(found["user"], [])
        self.assertIn("not known yet", status.describe(pr, found)[-1])

    def test_a_failed_check_is_for_the_agent(self):
        pr = pull_request(
            review("SUCCESS"),
            {"name": "lint", "conclusion": "FAILURE"},
            {"name": "test", "conclusion": None},
        )
        found = self.assess(pr)
        self.assertEqual(found["agent"], ["fix the failed checks: lint"])
        self.assertEqual(found["running"], ["test"])
        self.assertEqual(found["user"], [])

    def test_a_pr_with_more_checks_than_fetched_is_not_ready(self):
        found = self.assess(pull_request(review("SUCCESS"), more=True))
        self.assertEqual(
            found["user"],
            ["look at it, as it has too much to fetch in full"],
        )

    def test_check_names_and_descriptions_keep_to_their_line(self):
        pr = pull_request(
            review("FAILURE", description="one\ntwo"),
            {"name": "li\nnt", "conclusion": "FAILURE"},
        )
        found = self.assess(pr)
        self.assertEqual(found["detail"], "onetwo")
        self.assertEqual(found["failed"], ["lint"])

    def test_nothing_is_needed_for_a_draft(self):
        found = self.assess(pull_request(isDraft=True))
        self.assertEqual((found["user"], found["agent"]), ([], []))


class ReportTest(unittest.TestCase):
    def test_lists_prs_and_actions(self):
        pulls = {
            "pageInfo": {"hasNextPage": False},
            "nodes": [pull_request(title="one\ntwo")],
        }
        lines = status.report("o/r", pulls, NOW)
        self.assertEqual(lines[0], "Open PRs in o/r: 1")
        self.assertEqual(lines[1], "#1 onetwo by unknown")
        self.assertEqual(lines[-2:], ["For the agent:", "- #1: review it"])
