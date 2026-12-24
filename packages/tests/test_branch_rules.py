import json
import unittest
from unittest import mock

from stream import branch_rules

ALL = [
    {
        "type": "pull_request",
        "parameters": {
            "dismiss_stale_reviews_on_push": True,
            "require_last_push_approval": True,
        },
    },
    {
        "type": "required_status_checks",
        "parameters": {"required_status_checks": [{"context": "review"}, {"context": "lint"}]},
    },
    {"type": "required_signatures"},
]


RECOMMENDED = {
    "allow_auto_merge": True,
    "allow_squash_merge": True,
    "allow_merge_commit": False,
    "squash_merge_commit_title": "PR_TITLE",
    "squash_merge_commit_message": "BLANK",
}


class ReportTest(unittest.TestCase):
    def test_all_pass(self):
        lines, code = branch_rules.report("o/r", "main", "url", ALL, RECOMMENDED)
        self.assertEqual(code, 0)
        self.assertEqual(sum(line.startswith("OK") for line in lines), 10)

    def test_reports_a_missing_lint_check_on_its_own(self):
        checks = {"required_status_checks": [{"context": "review"}]}
        rules = [ALL[0], {**ALL[1], "parameters": checks}, ALL[2]]
        lines, code = branch_rules.report("o/r", "main", "url", rules, RECOMMENDED)
        self.assertEqual(code, 1)
        self.assertEqual(
            [line for line in lines if line.startswith("FIX")],
            ["FIX  Requires the lint check to pass"],
        )

    def test_nothing_set_up(self):
        lines, code = branch_rules.report("o/r", "main", "url", [], RECOMMENDED)
        self.assertEqual(code, 1)
        self.assertEqual(sum(line.startswith("FIX") for line in lines), 5)
        self.assertIn("url/settings/rules", lines)

    def test_last_push_approval_is_only_recommended(self):
        parameters = {"dismiss_stale_reviews_on_push": True}
        rules = [{**ALL[0], "parameters": parameters}, *ALL[1:]]
        lines, code = branch_rules.report(
            "o/r", "main", "url", rules, RECOMMENDED
        )
        self.assertEqual(code, 0)
        self.assertEqual(
            [line for line in lines if line.startswith("TIP")],
            ["TIP  Requires approval of the most recent push"],
        )

    def test_settings_are_only_recommended(self):
        settings = {
            "allow_auto_merge": False,
            "allow_squash_merge": False,
            "allow_merge_commit": True,
            "squash_merge_commit_title": "PR_TITLE",
            "squash_merge_commit_message": "COMMIT_MESSAGES",
        }
        lines, code = branch_rules.report("o/r", "main", "url", ALL, settings)
        self.assertEqual(code, 0)
        self.assertEqual(sum(line.startswith("TIP") for line in lines), 4)

    def test_settings_not_visible(self):
        lines, _ = branch_rules.report("o/r", "main", "url", ALL, {})
        self.assertEqual(sum(line.startswith("SKIP") for line in lines), 4)


class FetchTest(unittest.TestCase):
    def test_reads_the_settings(self):
        info = {
            "nameWithOwner": "o/r",
            "defaultBranchRef": {"name": "main"},
            "url": "url",
        }
        # What gh prints for the repository, its rules and its settings
        outputs = [json.dumps(info), "", json.dumps(RECOMMENDED)]
        with mock.patch.object(
            branch_rules.run, "output", side_effect=outputs
        ):
            self.assertEqual(branch_rules.fetch()[-1], RECOMMENDED)


if __name__ == "__main__":
    unittest.main()
