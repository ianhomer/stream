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
OWNERS = ROOT / ".agents" / "skills" / "common" / "owners.md"
# The skills that G7 says stand alone, and their agent definitions
ALONE = {
    "implement-change": "change-implementer",
    "review-pr": "pr-reviewer",
    "address-findings": "findings-fixer",
}
TARGET = re.compile(r"\]\(([^)#\s]+)")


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

    def test_change_review_and_findings_skills_stand_alone(self):
        skills = ROOT / ".agents" / "skills"
        common = skills / "common"
        found = []
        for skill in [*ALONE, "common"]:
            files = [p for p in (skills / skill).rglob("*") if p.is_file()]
            agent = ALONE.get(skill)
            if agent:
                files.append(ROOT / ".claude" / "agents" / f"{agent}.md")
            others = [name for name in ALONE if name != skill]
            found += lines_with(re.compile("|".join(others)), files)
            # Every link stays in what you take when you take this skill
            for path in files:
                for to in TARGET.findall(path.read_text()):
                    target = (path.parent / to).resolve()
                    if "://" in to:
                        continue
                    kept = (skills / skill, common)
                    if not any(target.is_relative_to(d) for d in kept):
                        found.append(f"{path.relative_to(ROOT)}: {to}")
                    elif not target.exists():
                        found.append(f"{path.relative_to(ROOT)}: no {to}")
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
