import unittest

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
        lines, code = branch_rules.report("o/r", "main", "url", ALL)
        self.assertEqual(code, 0)
        self.assertEqual(sum(line.startswith("OK") for line in lines), 5)

    def test_nothing_set_up(self):
        lines, code = branch_rules.report("o/r", "main", "url", [])
        self.assertEqual(code, 1)
        self.assertEqual(sum(line.startswith("FIX") for line in lines), 5)
        self.assertEqual(lines[-1], "url/settings/rules")


if __name__ == "__main__":
    unittest.main()
