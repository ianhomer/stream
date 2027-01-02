import re
import tomllib
import unittest
from pathlib import Path

from stream import agent, step_log, worktrees

PACKAGE = Path(__file__).resolve().parents[1] / "stream"
COMMON = "access.toml"
CLAUDE_CODE = "access-claude-code.toml"

# The keys that each entry of a section has, besides why and when
SECTIONS = {
    "files": {"path", "access"},
    "hosts": {"host"},
    "tools": {"name"},
    "services": {"name", "socket"},
    "credentials": {"name"},
    "environment": {"name"},
}
OPTIONAL = {"environment": {"value"}}
WHEN = {"signed-commits", "containers"}


def load(name):
    return tomllib.loads((PACKAGE / name).read_text())


def comments(name):
    text = (PACKAGE / name).read_text()
    return "".join(re.findall(r"^#.*", text, re.MULTILINE))


def names(declared):
    return {entry["name"] for entry in declared["environment"]}


class AccessTest(unittest.TestCase):
    def test_every_entry_has_its_keys(self):
        for file in (COMMON, CLAUDE_CODE):
            for section, entries in load(file).items():
                for entry in entries:
                    with self.subTest(file=file, entry=entry):
                        if section == "never":
                            self.assertEqual(set(entry), {"what", "access"})
                            self.assertIn(entry["access"], ("none", "read"))
                            continue
                        needed = SECTIONS[section] | {"why"}
                        allowed = {"when"} | OPTIONAL.get(section, set())
                        self.assertLessEqual(needed, set(entry))
                        self.assertLessEqual(set(entry), needed | allowed)
                        if "when" in entry:
                            self.assertIn(entry["when"], WHEN)
                        if section == "files":
                            self.assertIn(entry["access"], ("read", "write"))

    def test_everything_needed_is_declared(self):
        self.assertEqual(set(load(COMMON)), {*SECTIONS, "never"})

    def test_placeholders_are_explained(self):
        for file in (COMMON, CLAUDE_CODE):
            explained = comments(COMMON) + comments(file)
            for entries in load(file).values():
                for entry in entries:
                    for key in ("path", "value"):
                        for used in re.findall(
                            r"<[a-z-]+>", entry.get(key, "")
                        ):
                            with self.subTest(file=file, used=used):
                                self.assertIn(used, explained)

    def test_the_common_file_names_no_harness_or_isolation_tool(self):
        # .claude is Claude Code's, so that's covered too
        text = (PACKAGE / COMMON).read_text().lower()
        for name in ("claude", "anthropic", "codex", "nono"):
            with self.subTest(name=name):
                self.assertNotIn(name, text)

    def test_the_variables_that_the_scripts_read_are_declared(self):
        declared = names(load(COMMON))
        for variable in (worktrees.VARIABLE, step_log.VARIABLE, step_log.LEVEL):
            with self.subTest(variable=variable):
                self.assertIn(variable, declared)
        self.assertIn("CLAUDE_CONFIG_DIR", names(load(CLAUDE_CODE)))

    def test_the_apps_private_key_is_never_allowed(self):
        key = f"~/{agent.config_dir().relative_to(Path.home())}/private-key.pem"
        never = [entry["what"] for entry in load(COMMON)["never"]]
        self.assertTrue(any(key in what for what in never))
        for entry in load(COMMON)["files"]:
            self.assertNotIn("stream-agent", entry["path"])


if __name__ == "__main__":
    unittest.main()
