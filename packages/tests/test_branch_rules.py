import json
import unittest
from unittest import mock

from stream import branch_rules

ALL = [
    {
        "type": "pull_request",
        "parameters": {"dismiss_stale_reviews_on_push": True},
    },
    {
        "type": "required_status_checks",
        "parameters": {
            "required_status_checks": [
                {"context": "review"},
                {"context": "lint"},
                {"context": "test"},
            ],
            "strict_required_status_checks_policy": True,
        },
    },
    {"type": "required_signatures"},
]


RECOMMENDED = {
    "allow_auto_merge": True,
    "allow_squash_merge": True,
    "allow_merge_commit": False,
    "squash_merge_commit_title": "PR_TITLE",
    "squash_merge_commit_message": "BLANK",
    "delete_branch_on_merge": True,
}


class ReportTest(unittest.TestCase):
    def test_all_pass(self):
        lines, code = branch_rules.report(
            "o/r", "main", "url", ALL, RECOMMENDED
        )
        self.assertEqual(code, 0)
        self.assertEqual(sum(line.startswith("OK") for line in lines), 13)

    def test_reports_a_missing_lint_check_on_its_own(self):
        contexts = [{"context": "review"}, {"context": "test"}]
        checks = {"required_status_checks": contexts}
        rules = [ALL[0], {**ALL[1], "parameters": checks}, ALL[2]]
        lines, code = branch_rules.report(
            "o/r", "main", "url", rules, RECOMMENDED
        )
        self.assertEqual(code, 1)
        self.assertEqual(
            [line for line in lines if line.startswith("FIX")],
            ["FIX  Requires the lint check to pass"],
        )

    def test_reports_a_missing_test_check_on_its_own(self):
        contexts = [{"context": "review"}, {"context": "lint"}]
        checks = {"required_status_checks": contexts}
        rules = [ALL[0], {**ALL[1], "parameters": checks}, ALL[2]]
        lines, code = branch_rules.report(
            "o/r", "main", "url", rules, RECOMMENDED
        )
        self.assertEqual(code, 1)
        self.assertEqual(
            [line for line in lines if line.startswith("FIX")],
            ["FIX  Requires the test check to pass"],
        )

    def test_nothing_set_up(self):
        lines, code = branch_rules.report("o/r", "main", "url", [], RECOMMENDED)
        self.assertEqual(code, 1)
        self.assertEqual(sum(line.startswith("FIX") for line in lines), 7)
        self.assertIn("url/settings/rules", lines)

    def test_any_check_or_approval_holds_back_merges(self):
        checks = {"required_status_checks": [{"context": "ci"}]}
        approval = {"required_approving_review_count": 1}
        for rule in (
            {"type": "required_status_checks", "parameters": checks},
            {"type": "pull_request", "parameters": approval},
            {"type": "workflows"},
            {"type": "code_quality"},
            {"type": "code_scanning"},
            {"type": "required_deployments"},
        ):
            with self.subTest(rule=rule["type"]):
                self.assertTrue(branch_rules.holds_back_merges([rule]))

    def test_a_pull_request_alone_holds_back_nothing(self):
        parameters = {"required_approving_review_count": 0}
        rules = [{"type": "pull_request", "parameters": parameters}]
        self.assertFalse(branch_rules.holds_back_merges(rules))

    def test_up_to_date_branches_are_only_recommended(self):
        parameters = {
            **ALL[1]["parameters"],
            "strict_required_status_checks_policy": False,
        }
        rules = [ALL[0], {**ALL[1], "parameters": parameters}, ALL[2]]
        lines, code = branch_rules.report(
            "o/r", "main", "url", rules, RECOMMENDED
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            [line for line in lines if line.startswith("TIP")],
            ["TIP  Requires checks to pass with the latest base"],
        )

    def test_settings_are_only_recommended(self):
        settings = {
            "allow_auto_merge": False,
            "allow_squash_merge": False,
            "allow_merge_commit": True,
            "squash_merge_commit_title": "PR_TITLE",
            "squash_merge_commit_message": "COMMIT_MESSAGES",
            "delete_branch_on_merge": False,
        }
        lines, code = branch_rules.report("o/r", "main", "url", ALL, settings)
        self.assertEqual(code, 0)
        self.assertEqual(sum(line.startswith("TIP") for line in lines), 5)

    def test_settings_not_visible(self):
        lines, _ = branch_rules.report("o/r", "main", "url", ALL, {})
        self.assertEqual(sum(line.startswith("SKIP") for line in lines), 5)


class FetchTest(unittest.TestCase):
    def test_reads_the_settings(self):
        info = {
            "nameWithOwner": "o/r",
            "defaultBranchRef": {"name": "main"},
            "url": "url",
        }
        # What gh prints for the repository, its rules and its settings
        outputs = [json.dumps(info), "", json.dumps(RECOMMENDED)]
        with mock.patch.object(branch_rules.run, "output", side_effect=outputs):
            self.assertEqual(branch_rules.fetch()[-1], RECOMMENDED)


if __name__ == "__main__":
    unittest.main()
