import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import agent, app_setup, run

APP = "gh: Resource not accessible by integration (HTTP 403)"
KEY = "credential.https://github.com.helper"
OURS = "!/home/you/.local/bin/stream-agent credential"


def config(*helpers):
    return "".join(f"{KEY}\n{helper}\0" for helper in helpers)


HELPERS = config("", OURS)
ON = "team_owners = true\n"
RULES = [
    {
        "type": "pull_request",
        "parameters": {
            "require_code_owner_review": True,
            "required_approving_review_count": 1,
        },
    }
]


def failure(message):
    return run.CommandError(["command"], 1, message)


def commands(**changed):
    """What each command gives when everything is set up."""
    results = {
        "user": failure(APP),
        "status": failure("You are not logged into any GitHub hosts."),
        "remote": "https://github.com/o/r.git",
        "config": HELPERS,
        "fill": failure("fatal: terminal prompts disabled"),
        "contents": "* @you",
        **changed,
    }

    def output(args, **options):
        for key, result in results.items():
            if any(key == arg or key in arg.split("/") for arg in args):
                if isinstance(result, Exception):
                    raise result
                return result
        raise AssertionError(args)

    return output


def report(rules=RULES, local=True, settings=None, **changed):
    with (
        tempfile.TemporaryDirectory() as temp,
        mock.patch.object(app_setup.run, "output", commands(**changed)),
        mock.patch.object(app_setup.agent, "real_gh", return_value="/gh"),
        mock.patch.object(
            app_setup.agent, "config_dir", return_value=Path(temp)
        ),
    ):
        if settings is not None:
            agent.config_file(Path(temp)).write_text(settings)
        return app_setup.report("o/r", rules, local)


def titles(lines, status):
    return [line[5:] for line in lines if line.startswith(status)]


class GetsAppTokenTest(unittest.TestCase):
    """With the real git, and only the config that each test sets."""

    def gets(self, helper=None, **environment):
        with tempfile.TemporaryDirectory() as temp:
            settings = Path(temp) / "config"
            settings.write_text(
                f'[credential]\n\thelper = "{helper}"\n' if helper else ""
            )
            repo = Path(temp) / "repo"
            subprocess.run(["git", "init", "-q", "--bare", repo], check=True)
            environment.update(
                GIT_CONFIG_GLOBAL=str(settings), GIT_DIR=str(repo)
            )
            with mock.patch.dict(os.environ, environment):
                return app_setup.gets_app_token("https://github.com/o/r.git")

    def test_judges_what_the_helper_gives(self):
        for token, expected in (("ghs_x", True), ("ghp_x", False)):
            with self.subTest(token):
                helper = (
                    f"!f() {{ echo username=u; echo password={token}; }}; f"
                )
                self.assertIs(self.gets(helper), expected)

    def test_nothing_is_asked_when_no_helper_answers(self):
        with tempfile.TemporaryDirectory() as temp:
            askpass = Path(temp) / "askpass"
            askpass.write_text("#!/bin/sh\necho ghs_x\n")
            askpass.chmod(0o700)
            for name in ("GIT_ASKPASS", "SSH_ASKPASS"):
                with self.subTest(name):
                    self.assertFalse(self.gets(**{name: str(askpass)}))


class ReportTest(unittest.TestCase):
    def test_all_set_up(self):
        lines = report()
        self.assertEqual(len(titles(lines, "OK")), 4)
        self.assertEqual(titles(lines, "TIP"), [])

    def test_signed_in_as_a_user(self):
        lines = report(user="someone", status="Logged in")
        self.assertEqual(
            titles(lines, "TIP"),
            [
                "gh acts as a GitHub App, not as you",
                "gh keeps no login of yours",
            ],
        )

    def test_pushing_over_ssh_is_fine(self):
        lines = report(remote="git@github.com:o/r.git", config=failure(""))
        self.assertEqual(titles(lines, "TIP"), [])

    def test_every_form_of_ssh_url_is_fine(self):
        for url in (
            "ssh://git@github.com/o/r.git",
            "github.com:o/r.git",
            "github-work:o/r.git",
            "org-123@github.com:o/r.git",
        ):
            with self.subTest(url):
                lines = report(remote=url, config=failure(""))
                self.assertEqual(titles(lines, "TIP"), [])

    def test_other_push_urls_are_not_ssh(self):
        for url in (
            "http://github.com/o/r.git",
            "/tmp/r.git",
            "https://token@github.com/o/r.git",
        ):
            with self.subTest(url):
                self.assertEqual(len(titles(report(remote=url), "TIP")), 1)

    def test_https_without_the_app_sign_in(self):
        lines = report(config=failure(""))
        self.assertEqual(
            titles(lines, "TIP"),
            ["git signs in as the app, or pushes over SSH as you"],
        )

    def test_another_helper_comes_first(self):
        lines = report(config=config("", "osxkeychain", OURS))
        self.assertEqual(
            titles(lines, "TIP"),
            ["git signs in as the app, or pushes over SSH as you"],
        )

    def test_another_helper_that_gives_an_app_token(self):
        lines = report(
            config=config("", "!/session/bin/credential"),
            fill="username=x-access-token\npassword=ghs_123_a.b.c",
        )
        self.assertEqual(titles(lines, "TIP"), [])
        self.assertNotIn("ghs_", "\n".join(lines))

    def test_another_helper_that_gives_your_token(self):
        for token in ("ghp_x", "gho_x", "ghu_x", "github_pat_x", "unprefixed"):
            with self.subTest(token):
                lines = report(
                    config=config("", "!/session/bin/credential"),
                    fill=f"username=you\npassword={token}",
                )
                self.assertEqual(
                    titles(lines, "TIP"),
                    ["git signs in as the app, or pushes over SSH as you"],
                )
                self.assertNotIn(token, "\n".join(lines))

    def test_a_failing_helper_is_not_quoted(self):
        lines = report(
            config=config("", "!/session/bin/credential"),
            fill=failure("bad token ghp_secret"),
        )
        self.assertEqual(len(titles(lines, "TIP")), 1)
        self.assertNotIn("ghp_secret", "\n".join(lines))

    def test_another_helper_for_every_host_is_not_run(self):
        unscoped = "credential.helper\n!/session/bin/credential\0"
        lines = report(config=config("") + unscoped, fill=AssertionError("ran"))
        self.assertEqual(
            titles(lines, "TIP"),
            ["git signs in as the app, or pushes over SSH as you"],
        )

    def test_no_helper_is_run_unless_earlier_ones_are_dropped(self):
        for helpers in (config("osxkeychain"), config("osxkeychain", "")):
            with self.subTest(helpers):
                lines = report(config=helpers, fill=AssertionError("ran"))
                self.assertEqual(len(titles(lines, "TIP")), 1)

    def test_an_earlier_system_helper_is_dropped(self):
        lines = report(config=config("osxkeychain", "", OURS))
        self.assertEqual(titles(lines, "TIP"), [])

    def test_an_unscoped_helper_of_ours(self):
        unscoped = f"credential.helper\n{OURS}\0"
        for changed in (
            {"config": unscoped},
            {"config": unscoped + HELPERS},
            {"config": unscoped, "remote": "git@github.com:o/r.git"},
        ):
            with self.subTest(changed):
                lines = report(**changed)
                self.assertEqual(
                    titles(lines, "TIP"),
                    ["git signs in as the app, or pushes over SSH as you"],
                )
                self.assertIn(f"     {app_setup.SCOPE_HELPER}", lines)

    def test_another_unscoped_helper_is_fine(self):
        other = "credential.helper\nosxkeychain\0"
        lines = report(config=other + HELPERS)
        self.assertEqual(titles(lines, "TIP"), [])

    def test_a_stored_login_that_fails(self):
        lines = report(status=failure("X Failed to log in to github.com"))
        self.assertEqual(titles(lines, "TIP"), ["gh keeps no login of yours"])

    def test_a_login_from_a_variable_is_not_stored(self):
        app = "  ✓ Logged in to github.com account a[bot] (GH_TOKEN)"
        bad = "  X Failed to log in to github.com using token (GITHUB_TOKEN)"
        for status in (app, failure(bad)):
            with self.subTest(status):
                self.assertEqual(titles(report(status=status), "TIP"), [])

    def test_a_stored_login_beside_one_from_a_variable(self):
        status = (
            "  ✓ Logged in to github.com account a[bot] (GH_TOKEN)\n"
            "  ✓ Logged in to github.com account you (keyring)"
        )
        lines = report(status=status)
        self.assertEqual(titles(lines, "TIP"), ["gh keeps no login of yours"])

    def test_a_stored_login_that_times_out(self):
        status = (
            "  ✓ Logged in to github.com account a[bot] (GH_TOKEN)\n"
            "  X Timeout trying to log in to github.com account you (keyring)"
        )
        lines = report(status=status)
        self.assertEqual(titles(lines, "TIP"), ["gh keeps no login of yours"])

    def test_codeowners_must_cover_every_file(self):
        for text in ("", "docs/* @you", "* @app[bot]", "* @you\n/docs/"):
            with self.subTest(text):
                lines = report(contents=text)
                self.assertEqual(
                    titles(lines, "TIP"), ["Requires a code owner's approval"]
                )

    def test_an_email_address_is_no_owner(self):
        for text in ("* you@example.com", "* @you\n/docs/ you@example.com"):
            with self.subTest(text):
                lines = report(contents=text)
                self.assertEqual(
                    titles(lines, "TIP"), ["Requires a code owner's approval"]
                )

    def test_a_team_with_a_member_owns_its_files(self):
        lines = report(settings=ON, contents="* @o/team", members="ann")
        self.assertIn("Requires a code owner's approval", titles(lines, "OK"))

    def test_an_empty_team_is_no_owner(self):
        for text in ("* @o/team", "* @you\n/docs/ @o/team"):
            with self.subTest(text):
                lines = report(settings=ON, contents=text, members="")
                self.assertEqual(
                    titles(lines, "TIP"), ["Requires a code owner's approval"]
                )
                self.assertIn("nobody in @o/team.", "\n".join(lines))

    def test_an_empty_team_beside_a_user_is_fine(self):
        lines = report(settings=ON, contents="* @o/team @you", members="")
        self.assertIn("Requires a code owner's approval", titles(lines, "OK"))

    def test_a_team_that_cant_be_listed_is_not_checked(self):
        for text in ("* @o/team", "* @you @o/team", "* @you\n/docs/ @o/team"):
            with self.subTest(text):
                lines = report(settings=ON, contents=text, members=failure(APP))
                title = "Requires a code owner's approval"
                self.assertIn(title, titles(lines, "SKIP"))
                self.assertNotIn(title, titles(lines, "OK"))
                self.assertIn(f"@o/team: {APP}", "\n".join(lines))

    def test_a_team_that_cant_be_listed_still_asks_for_the_rule(self):
        lines = report(
            settings=ON, rules=[], contents="* @o/team", members=failure(APP)
        )
        self.assertIn("Requires a code owner's approval", titles(lines, "TIP"))
        self.assertIn("Require 1 approval and review", "\n".join(lines))

    def test_a_team_that_no_file_can_reach_is_not_asked_about(self):
        lines = report(
            settings=ON, contents="/docs/ @o/team\n* @you", members=failure(APP)
        )
        self.assertIn("Requires a code owner's approval", titles(lines, "OK"))

    def test_a_team_is_not_looked_up_unless_asked_for(self):
        title = "Requires a code owner's approval"
        for settings in (None, "team_owners = false\n", 'team_owners = "y"'):
            with self.subTest(settings=settings):
                # Asking for members would fail, and give a SKIP
                with contextlib.redirect_stderr(io.StringIO()):
                    lines = report(
                        settings=settings,
                        contents="* @o/team",
                        members=AssertionError("looked up a team"),
                    )
                self.assertIn(title, titles(lines, "SKIP"))
                self.assertNotIn(title, titles(lines, "OK"))
                self.assertIn("Didn't check @o/team,", "\n".join(lines))

    def test_a_team_beside_a_user_needs_no_lookup(self):
        lines = report(
            contents="* @o/team @you",
            members=AssertionError("looked up a team"),
        )
        self.assertIn("Requires a code owner's approval", titles(lines, "OK"))

    def test_an_unchecked_team_still_asks_for_the_rule(self):
        lines = report(rules=[], contents="* @you\n/docs/ @o/team")
        self.assertIn("Requires a code owner's approval", titles(lines, "TIP"))
        found = "\n".join(lines)
        self.assertIn("Didn't check @o/team,", found)
        self.assertIn("Require 1 approval and review", found)

    def test_flags_each_line_that_owners_cant_read(self):
        lines = report(contents="* @you\n!a @you\n# [b]\n[c] @you")
        self.assertEqual(
            titles(lines, "TIP"), ["Requires a code owner's approval"]
        )
        found = "\n".join(lines)
        self.assertIn("line 2: '!a @you'; line 4: '[c] @you'.", found)

    def test_comments_are_read_as_owners_reads_them(self):
        lines = report(contents="# [a]\n* @you # @app[bot]")
        self.assertIn("Requires a code owner's approval", titles(lines, "OK"))

    def test_needs_codeowners(self):
        lines = report(contents=failure("gh: Not Found (HTTP 404)"))
        self.assertEqual(
            titles(lines, "TIP"), ["Requires a code owner's approval"]
        )

    def test_another_repository_skips_the_sign_ins(self):
        lines = report(rules=[], local=False)
        self.assertEqual(titles(lines, "OK"), [])
        self.assertEqual(len(titles(lines, "TIP")), 1)
        skipped = titles(lines, "SKIP")
        self.assertIn("gh acts as a GitHub App, not as you", skipped)
        self.assertIn("gh keeps no login of yours", skipped)
        self.assertIn(
            "git signs in as the app, or pushes over SSH as you", skipped
        )

    def test_says_what_it_cannot_see(self):
        for local in (True, False):
            with self.subTest(local):
                by_hand = titles(report(local=local), "SKIP")[-1]
                for part in (
                    "no Administration permission",
                    "bypass list",
                    "Actions can't approve PRs",
                    "personal access token",
                ):
                    self.assertIn(part, by_hand)
                self.assertNotIn("Workflows", by_hand)

    def test_protected_workflows_are_checked_by_hand(self):
        lines = report(settings="protect_workflows = true\n")
        by_hand = titles(lines, "SKIP")[-1]
        self.assertIn("no Administration or Workflows permission", by_hand)

    def test_settings_that_cant_be_read_are_reported(self):
        lines = report(settings="[")
        self.assertIn("Your settings can be read", titles(lines, "TIP"))
        self.assertIn("isn't valid TOML", "\n".join(lines))
        by_hand = titles(lines, "SKIP")[-1]
        self.assertIn("no Administration or Workflows permission", by_hand)


class PermissionsTest(unittest.TestCase):
    def ask(self, *answers):
        with mock.patch.object(
            app_setup.run, "repeatable", side_effect=answers
        ) as found:
            return app_setup.app_permissions(), found

    def test_reads_those_of_the_app_that_gh_is(self):
        permissions, found = self.ask("my-app[bot]", '{"contents": "write"}')
        self.assertEqual(permissions, {"contents": "write"})
        self.assertIn("apps/my-app", found.call_args.args[0])

    def test_none_for_a_login_that_is_not_an_app(self):
        with self.assertRaisesRegex(agent.AgentError, "not as an app"):
            self.ask("someone")


if __name__ == "__main__":
    unittest.main()
