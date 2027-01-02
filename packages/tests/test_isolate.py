import contextlib
import hashlib
import io
import json
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from stream import isolate, isolate_claude_code

ROOT = Path(__file__).resolve().parents[2]


def login(token, left=3600):
    """A saved login, as Claude Code keeps it."""
    return json.dumps(
        {
            "claudeAiOauth": {
                "accessToken": token,
                "expiresAt": (time.time() + left) * 1000,
            }
        }
    )


class IsolateTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(os.path.realpath(temp.name))
        self.home = self.temp / "home"
        self.repo = self.temp / "stream"
        self.sandbox = self.home / ".local/share/stream-sandbox"
        (self.home / ".claude/skills").mkdir(parents=True)
        (self.repo / "skill").mkdir(parents=True)
        (self.repo / ".nono-version-min").write_text("1.2.0\n")
        (self.home / ".claude/skills/a").symlink_to(self.repo / "skill")
        git = self.temp / "git"
        git.mkdir()
        (git / "git").touch()
        self.version = "nono 1.2.0"
        self.origin = "git@github.com:me/thing.git"
        self.commands = []
        self.keychain = login("stand-in-token")
        for patch in (
            mock.patch.dict(
                os.environ, {"HOME": str(self.home), "CLAUDE_CONFIG_DIR": ""}
            ),
            mock.patch.object(isolate.sys, "platform", "darwin"),
            mock.patch.object(isolate, "GIT_FOLDER", git),
            mock.patch.object(isolate.shutil, "which", "/bin/{}".format),
            mock.patch.object(isolate.run, "output", self.output),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        os.environ.pop(isolate_claude_code.TOKEN, None)

    def output(self, args, **options):
        self.commands.append(args)
        if "find-generic-password" in args:
            if self.keychain is None:
                raise isolate.run.CommandError(args, 44, "not found")
            return self.keychain
        if "--version" in args:
            return self.version
        if "get-url" in args:
            return self.origin
        if "clone" in args:
            Path(args[-1], ".git").mkdir(parents=True)
        return ""

    def prepare(self, *args):
        with contextlib.redirect_stderr(io.StringIO()):
            return isolate.prepare(list(args), self.repo, isolate_claude_code)

    def assert_refused(self, reason):
        with self.assertRaisesRegex(isolate.Refused, reason):
            self.prepare()

    def test_runs_claude_under_nono_in_a_clone_of_its_own(self):
        clone, command, variables = self.prepare("--resume")
        self.assertEqual(clone, self.sandbox / "clones/me_thing")
        self.assertEqual(
            command,
            [
                "/bin/nono",
                "run",
                "--profile",
                str(self.repo / isolate_claude_code.PROFILE),
                "--allow-cwd",
                "--allow",
                str(self.sandbox / "worktrees/me_thing"),
                "--read",
                str(self.repo),
                "--read",
                str(self.repo / "skill"),
                "--",
                "/bin/claude",
                *isolate_claude_code.ARGS,
                "--resume",
            ],
        )
        self.assertEqual(
            variables, {"CLAUDE_CODE_OAUTH_TOKEN": "stand-in-token"}
        )
        link = self.sandbox / "claude/skills/a"
        self.assertEqual(link.readlink(), self.repo / "skill")
        self.assertTrue((self.sandbox / "worktrees/me_thing").is_dir())
        self.assertTrue((self.sandbox / "tmp").is_dir())

    def test_links_the_skills_in_claude_config_dir(self):
        config = self.temp / "config"
        (config / "skills").mkdir(parents=True)
        (config / "skills/b").symlink_to(self.repo / "skill")
        os.environ["CLAUDE_CONFIG_DIR"] = str(config)
        self.prepare()
        links = self.sandbox / "claude/skills"
        self.assertEqual([link.name for link in links.iterdir()], ["b"])

    def main(self):
        error = io.StringIO()
        with (
            mock.patch.object(isolate.os, "chdir") as chdir,
            mock.patch.object(isolate.os, "execv") as execv,
            contextlib.redirect_stderr(error),
        ):
            code = isolate.main([], self.repo, isolate_claude_code)
        return code, chdir, execv, error.getvalue()

    def test_main_runs_the_command_in_the_clone(self):
        os.environ["PATH"] = os.pathsep.join(["bin", "/usr/bin", ""])
        _, chdir, execv, _ = self.main()
        chdir.assert_called_once_with(self.sandbox / "clones/me_thing")
        self.assertEqual(execv.call_args.args[0], "/bin/nono")
        self.assertEqual(
            os.environ["PATH"].split(os.pathsep),
            [str(isolate.GIT_FOLDER), "/usr/bin"],
        )

    def test_main_passes_the_token_in_the_environment_alone(self):
        _, _, execv, error = self.main()
        self.assertEqual(
            os.environ["CLAUDE_CODE_OAUTH_TOKEN"], "stand-in-token"
        )
        self.assertNotIn("stand-in-token", str(execv.call_args))
        self.assertNotIn("stand-in-token", error)
        for path in self.sandbox.rglob("*"):
            if path.is_file() and not path.is_symlink():
                self.assertNotIn("stand-in-token", path.read_text())

    def test_starts_claude_in_auto_mode_without_its_sandbox(self):
        option, settings = isolate_claude_code.ARGS
        self.assertEqual(option, "--settings")
        self.assertEqual(
            json.loads(settings),
            {
                "sandbox": {"enabled": False},
                "permissions": {"defaultMode": "auto"},
            },
        )

    def test_keeps_a_token_that_your_shell_has_set(self):
        os.environ["CLAUDE_CODE_OAUTH_TOKEN"] = "set-token"
        _, _, variables = self.prepare()
        self.assertEqual(variables, {"CLAUDE_CODE_OAUTH_TOKEN": "set-token"})
        self.assertFalse(
            [c for c in self.commands if "find-generic-password" in c]
        )

    def test_reads_the_credentials_file_without_a_keychain_item(self):
        self.keychain = None
        saved = self.home / ".claude/.credentials.json"
        saved.write_text(login("file-token"))
        _, _, variables = self.prepare()
        self.assertEqual(variables, {"CLAUDE_CODE_OAUTH_TOKEN": "file-token"})

    def test_reads_the_keychain_item_of_claude_config_dir(self):
        config = str(self.temp / "config")
        os.environ["CLAUDE_CONFIG_DIR"] = config
        self.prepare()
        suffix = hashlib.sha256(config.encode()).hexdigest()[:8]
        self.assertIn(
            f"Claude Code-credentials-{suffix}",
            next(c for c in self.commands if "find-generic-password" in c),
        )

    def test_refuses_without_a_current_login(self):
        for saved in (
            None,
            "not JSON",
            "[]",
            "{}",
            login("old-token", left=60),
        ):
            with self.subTest(saved=saved):
                self.keychain = saved
                self.assert_refused("no current Claude login")
        self.assertFalse([c for c in self.commands if "clone" in c])

    def test_says_why_the_keychain_could_not_be_read(self):
        def output(args, **options):
            if "find-generic-password" in args:
                raise isolate.run.CommandError(args, 36, "not allowed")
            return self.output(args, **options)

        with mock.patch.object(isolate.run, "output", output):
            self.assert_refused("no current Claude login.*\n.*not allowed")

    def test_help_ends_with_that_of_the_harness(self):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            isolate.main(["--help"], self.repo, isolate_claude_code)
        self.assertIn(isolate_claude_code.HELP, printed.getvalue())

    def test_main_says_why_it_does_not_start(self):
        self.version = "nono 1.1.9"
        code, _, execv, error = self.main()
        self.assertEqual(code, 1)
        self.assertIn("isolate.py: needs nono", error)
        execv.assert_not_called()

    def test_says_how_to_sign_in_when_the_clone_fails(self):
        def output(args, **options):
            if "clone" in args:
                raise isolate.run.CommandError(args, 128, "no Username")
            return self.output(args, **options)

        with mock.patch.object(isolate.run, "output", output):
            self.assert_refused("no Username\n.*gh auth setup-git")

    def test_refuses_to_run_from_where_the_agent_writes(self):
        self.repo = self.sandbox / "clones/me_stream"
        self.assert_refused("from your own checkouts")

    def test_refuses_without_the_command_line_tools(self):
        (isolate.GIT_FOLDER / "git").unlink()
        self.assert_refused("Command Line Tools")

    def test_runs_no_git_in_a_clone_that_is_there(self):
        self.prepare()
        self.commands.clear()
        self.prepare()
        self.assertFalse([c for c in self.commands if "clone" in c])

    def test_the_profile_it_names_exists(self):
        self.assertTrue((ROOT / isolate_claude_code.PROFILE).is_file())

    def general_profile(self):
        path = ROOT / isolate_claude_code.PROFILE.parent / "stream-agent.json"
        # Comments are on lines of their own
        lines = path.read_text().splitlines()
        return json.loads(
            "\n".join(x for x in lines if not x.lstrip().startswith("//"))
        )

    def test_the_profile_denies_the_agent_dns(self):
        rules = self.general_profile()["unsafe_macos_seatbelt_rules"]
        for folder in ("/private/var/run", "/var/run"):
            self.assertIn(
                f'(deny network-outbound (path "{folder}/mDNSResponder"))',
                rules,
            )
        self.assertIn(
            '(deny mach-lookup (global-name "com.apple.dnssd.service"))', rules
        )

    def test_the_profile_denies_the_agent_the_keychain(self):
        profile = self.general_profile()
        self.assertIn("/usr/bin/security", profile["filesystem"]["deny"])
        rules = profile["unsafe_macos_seatbelt_rules"]
        self.assertIn(
            '(deny process-exec* (literal "/usr/bin/security"))', rules
        )
        for service in (
            "SecurityServer",
            "securityd",
            "secd",
            "security.keychaind",
            "security.agent",
        ):
            self.assertIn(
                f'(deny mach-lookup (global-name "com.apple.{service}"))', rules
            )

    def test_the_oldest_nono_is_listed(self):
        oldest = (ROOT / ".nono-version-min").read_text().strip()
        self.assertRegex(oldest, f"^{isolate.VERSION.pattern}$")

    def test_refuses_an_older_nono(self):
        self.version = "nono 1.1.9"
        self.assert_refused("1.2.0 or later")

    def test_refuses_a_missing_tool(self):
        with mock.patch.object(isolate.shutil, "which", return_value=None):
            self.assert_refused("isn't installed")

    def test_refuses_a_tool_that_the_agent_can_write(self):
        found = str(self.sandbox / "installs/git")
        with mock.patch.object(isolate.shutil, "which", return_value=found):
            self.assert_refused("agent can write")

    def test_refuses_off_macos(self):
        with mock.patch.object(isolate.sys, "platform", "linux"):
            self.assert_refused("only runs on macOS")

    def test_refuses_an_origin_elsewhere(self):
        for origin in (
            "https://example.com/github.com.evil/thing",
            "https://example.com/github.com/me/thing",
            "git@example.com:x/github.com/me/thing",
        ):
            with self.subTest(origin=origin):
                self.origin = origin
                self.assert_refused("isn't a repository on GitHub")

    def test_reads_each_form_of_a_github_origin(self):
        for origin in (
            "https://github.com/me/thing.git",
            "https://token@github.com/me/thing",
            "ssh://git@github.com/me/thing.git",
            "git@github.com:me/thing.git",
        ):
            with self.subTest(origin=origin):
                self.origin = origin
                self.assertEqual(isolate.repository(), ("me", "thing"))

    def test_refuses_a_link_in_place_of_a_folder(self):
        for folder in ("tmp", "claude/skills", "clones/me_thing"):
            with self.subTest(folder=folder):
                path = self.sandbox / folder
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.is_dir():
                    path.rmdir()
                path.symlink_to(self.temp)
                self.assert_refused("is a link")
                path.unlink()

    def test_refuses_a_skill_that_the_agent_can_write(self):
        target = self.sandbox / "installs/skill"
        target.mkdir(parents=True)
        (self.home / ".claude/skills/b").symlink_to(target)
        self.assert_refused("where the agent can write")


if __name__ == "__main__":
    unittest.main()
