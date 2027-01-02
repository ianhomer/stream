import json
import re
import unittest
from pathlib import Path

from stream import agent, step_log, worktrees

PROFILES = Path(__file__).resolve().parents[1] / "stream" / "profiles"
COMMON = "stream-agent"
CLAUDE_CODE = "stream-agent-claude-code"
OPT_INS = ("stream-agent-signing", "stream-agent-containers")


def load(name):
    text = (PROFILES / f"{name}.json").read_text()
    # nono allows comments. Ours are each on their own line
    return json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.MULTILINE))


def variables(profile):
    environment = profile["environment"]
    return {*environment.get("allow_vars", []), *environment["set_vars"]}


class AccessTest(unittest.TestCase):
    def test_each_profile_has_the_name_of_its_file(self):
        found = {path.stem for path in PROFILES.glob("*.json")}
        self.assertEqual(found, {COMMON, CLAUDE_CODE, *OPT_INS})
        for name in found:
            with self.subTest(name=name):
                self.assertEqual(load(name)["meta"]["name"], name)

    def test_claude_code_builds_on_the_common_profile(self):
        self.assertEqual(load(CLAUDE_CODE)["extends"], COMMON)

    def test_the_other_profiles_name_no_harness(self):
        for name in (COMMON, *OPT_INS):
            text = (PROFILES / f"{name}.json").read_text().lower()
            for harness in ("claude", "anthropic", "codex"):
                with self.subTest(name=name, harness=harness):
                    self.assertNotIn(harness, text)

    def test_what_may_be_read_is_listed_by_hand(self):
        groups = load(COMMON)["groups"]
        self.assertEqual(groups["include"], ["git_config"])
        for group in ("system_read_macos", "system_write_macos", "user_tools"):
            with self.subTest(group=group):
                self.assertIn(group, groups["exclude"])

    def test_no_folder_that_holds_others_data_is_granted_whole(self):
        broad = {"/", "/Library", "/private", "/var", "/private/var"}
        broad |= {"/System/Volumes", "/opt", "/Applications", "$HOME"}
        broad |= {"$HOME/Library", "$HOME/.local", "$HOME/.local/share"}
        for name in (COMMON, CLAUDE_CODE, *OPT_INS):
            filesystem = load(name)["filesystem"]
            for key in ("allow", "read", "write"):
                with self.subTest(name=name, key=key):
                    self.assertFalse(broad & set(filesystem.get(key, [])))

    def test_what_is_opted_in_to_isnt_granted_otherwise(self):
        for name in (COMMON, CLAUDE_CODE):
            profile = load(name)
            with self.subTest(name=name):
                self.assertNotIn("unix_socket", profile["filesystem"])
                self.assertNotIn("bypass_protection", profile["filesystem"])
                hosts = profile["network"]["allow_domain"]
                self.assertNotIn("auth.docker.io", hosts)

    def test_the_variables_that_the_scripts_read_are_declared(self):
        declared = variables(load(COMMON))
        for variable in (worktrees.VARIABLE, step_log.VARIABLE, step_log.LEVEL):
            with self.subTest(variable=variable):
                self.assertIn(variable, declared)
        self.assertIn("CLAUDE_CONFIG_DIR", variables(load(CLAUDE_CODE)))

    def test_keys_and_shared_temporary_folders_are_denied(self):
        key = agent.config_dir().relative_to(Path.home()) / "private-key.pem"
        denied = load(COMMON)["filesystem"]["deny"]
        for path in (f"$HOME/{key}", "/private/tmp", "/private/var/folders"):
            with self.subTest(path=path):
                self.assertIn(path, denied)

    def test_the_installed_skills_and_agents_cant_be_written(self):
        profile = load(CLAUDE_CODE)
        config = profile["environment"]["set_vars"]["CLAUDE_CONFIG_DIR"]
        (rule,) = profile["unsafe_macos_seatbelt_rules"]
        pattern = re.search(r'\(deny file-write\* \(regex #"(.*)"\)\)', rule)[1]
        folder = config.replace("$HOME", "/Users/someone")
        for name in ("skills", "agents", "skills/a/SKILL.md"):
            with self.subTest(name=name):
                self.assertRegex(f"{folder}/{name}", pattern)
        self.assertNotRegex(f"{folder}/projects", pattern)


if __name__ == "__main__":
    unittest.main()
