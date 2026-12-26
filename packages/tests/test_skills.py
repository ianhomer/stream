import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# A gh command to run, and not the name of the tool
COMMAND = re.compile(r"\bgh (api|auth|issue|pr|release|repo|run|workflow)\b")
# How ownership is worked out, which only the owners page says
OWNERSHIP = re.compile(r"byOwner|CODEOWNERS")
# What needs an owner
APPROVAL = re.compile(r"(?i)\bdeclin|\bexempt")
LINK = re.compile(r"\]\(([^)#]*owners\.md)[)#]")
OWNERS = ROOT / ".agents" / "skills" / "implement-change" / "owners.md"


def instructions():
    """The files of the skills and agents."""
    return [
        *(ROOT / ".agents" / "skills").rglob("*.md"),
        *(ROOT / ".claude" / "agents").glob("*.md"),
    ]


def lines_with(pattern, files):
    return [
        f"{path.relative_to(ROOT)}:{number}: {line.strip()}"
        for path in files
        for number, line in enumerate(path.read_text().splitlines(), 1)
        if pattern.search(line)
    ]


class SkillsTest(unittest.TestCase):
    def test_call_github_only_through_scripts(self):
        files = instructions()
        self.assertTrue(files)
        self.assertEqual(lines_with(COMMAND, files), [])

    def test_only_the_owners_page_says_who_owns(self):
        others = [path for path in instructions() if path != OWNERS]
        self.assertEqual(lines_with(OWNERSHIP, others), [])

    def test_what_needs_an_owner_links_to_the_owners_page(self):
        missing = []
        for path in instructions():
            text = path.read_text()
            if path == OWNERS or not APPROVAL.search(text):
                continue
            targets = [
                (path.parent / to).resolve() for to in LINK.findall(text)
            ]
            if OWNERS not in targets:
                missing.append(str(path.relative_to(ROOT)))
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
