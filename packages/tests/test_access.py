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


def denied_patterns(profile, operations):
    """The paths of the raw rules that deny the operations."""
    rule = re.compile(rf'\(deny {re.escape(operations)} \(regex #"(.*)"\)\)')
    found = map(rule.fullmatch, profile["unsafe_macos_seatbelt_rules"])
    return [match[1] for match in found if match]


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

    def test_no_tooling_is_granted(self):
        profile = load(COMMON)
        self.assertEqual(profile["groups"]["include"], ["git_config"])
        excluded = profile["groups"]["exclude"]
        for group in ("homebrew_macos", "homebrew_linux", "user_tools"):
            with self.subTest(group=group):
                self.assertIn(group, excluded)
        for key in ("read", "read_file", "bypass_protection"):
            with self.subTest(key=key):
                self.assertNotIn(key, profile["filesystem"])
        for path in ("/Applications", "/opt", "/usr/local"):
            with self.subTest(path=path):
                self.assertIn(path, profile["filesystem"]["deny"])

    def test_only_claude_code_is_let_into_a_denied_folder(self):
        filesystem = load(CLAUDE_CODE)["filesystem"]
        granted = {*filesystem["read"], *filesystem["read_file"]}
        for path in filesystem["bypass_protection"]:
            with self.subTest(path=path):
                self.assertIn(path, granted)
                self.assertIn("claude", path)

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
        folder = config.replace("$HOME", "/Users/someone")
        (pattern,) = denied_patterns(profile, "file-write*")
        for name in ("skills", "agents", "skills/a/SKILL.md"):
            with self.subTest(name=name):
                self.assertRegex(f"{folder}/{name}", pattern)
        self.assertNotRegex(f"{folder}/projects", pattern)

    def test_the_writable_folders_cant_be_replaced(self):
        patterns = []
        for name in (COMMON, CLAUDE_CODE):
            profile = load(name)
            patterns += denied_patterns(
                profile, "file-write-unlink file-write-create"
            )
        # The clone and its worktrees are granted at run time, by --allow-cwd
        # and --allow, so no profile lists them
        paths = [
            "$HOME/.local/share/stream-sandbox/clones/a",
            "$HOME/.local/share/stream-sandbox/worktrees/a",
        ]
        for name in (COMMON, CLAUDE_CODE):
            paths += load(name)["filesystem"]["allow"]
        paths.remove("/dev")
        for path in paths:
            folder = path.replace("$HOME", "/Users/someone")
            with self.subTest(path=path):
                self.assertTrue(any(re.search(p, folder) for p in patterns))
                inside = f"{folder}/b/c"
                self.assertFalse(any(re.search(p, inside) for p in patterns))

    def test_no_profile_grants_every_clones_worktrees(self):
        profile = load(COMMON)
        folder = profile["environment"]["set_vars"][worktrees.VARIABLE]
        for name in (COMMON, CLAUDE_CODE, *OPT_INS):
            with self.subTest(name=name):
                allowed = load(name)["filesystem"].get("allow", [])
                self.assertNotIn(folder, allowed)


if __name__ == "__main__":
    unittest.main()
