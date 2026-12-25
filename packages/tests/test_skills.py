import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# A gh command to run, and not the name of the tool
COMMAND = re.compile(r"\bgh (api|auth|issue|pr|release|repo|run|workflow)\b")


class SkillsTest(unittest.TestCase):
    def test_call_github_only_through_scripts(self):
        files = [
            *(ROOT / ".agents" / "skills").rglob("*.md"),
            *(ROOT / ".claude" / "agents").glob("*.md"),
        ]
        self.assertTrue(files)
        found = [
            f"{path.relative_to(ROOT)}:{number}: {line.strip()}"
            for path in files
            for number, line in enumerate(path.read_text().splitlines(), 1)
            if COMMAND.search(line)
        ]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
