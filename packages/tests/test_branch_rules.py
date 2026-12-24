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
        "parameters": {"required_status_checks": [{"context": "review"}, {"context": "lint"}]},
    },
    {"type": "required_signatures"},
]


class ReportTest(unittest.TestCase):
    def test_all_pass(self):
        lines, code = branch_rules.report("o/r", "main", "url", ALL, True)
        self.assertEqual(code, 0)
        self.assertEqual(sum(line.startswith("OK") for line in lines), 6)

    def test_reports_a_missing_lint_check_on_its_own(self):
        checks = {"required_status_checks": [{"context": "review"}]}
        rules = [ALL[0], {**ALL[1], "parameters": checks}, ALL[2]]
        lines, code = branch_rules.report("o/r", "main", "url", rules, True)
        self.assertEqual(code, 1)
        self.assertEqual(
            [line for line in lines if line.startswith("FIX")],
            ["FIX  Requires the lint check to pass"],
        )

    def test_nothing_set_up(self):
        lines, code = branch_rules.report("o/r", "main", "url", [], True)
        self.assertEqual(code, 1)
        self.assertEqual(sum(line.startswith("FIX") for line in lines), 5)
        self.assertIn("url/settings/rules", lines)

    def test_auto_merge_is_only_recommended(self):
        lines, code = branch_rules.report("o/r", "main", "url", ALL, False)
        self.assertEqual(code, 0)
        self.assertIn("TIP  Allows auto-merge", lines)

    def test_auto_merge_not_visible(self):
        lines, _ = branch_rules.report("o/r", "main", "url", ALL, None)
        self.assertTrue(lines[-1].startswith("SKIP"))


class FetchTest(unittest.TestCase):
    def auto_merge(self, printed):
        info = {
            "nameWithOwner": "o/r",
            "defaultBranchRef": {"name": "main"},
            "url": "url",
        }
        # What gh prints for the repository, its rules and the setting
        outputs = [json.dumps(info), "", printed]
        with mock.patch.object(
            branch_rules.run, "output", side_effect=outputs
        ):
            return branch_rules.fetch()[-1]

    def test_reads_auto_merge(self):
        self.assertIs(self.auto_merge("true"), True)
        self.assertIs(self.auto_merge("false"), False)
        # A setting that is left out prints as an empty line
        self.assertIsNone(self.auto_merge(""))


if __name__ == "__main__":
    unittest.main()
