import contextlib
import hashlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import run, stack

BUILD = b"the pinned build"
REAL_OUTPUT = run.output


def pr(number, head, base, state="OPEN", fork=False):
    return {
        "number": number,
        "headRefName": head,
        "baseRefName": base,
        "state": state,
        "mergeable": "MERGEABLE",
        "isCrossRepository": fork,
    }


def branch(name, number, merged=False, queued=False):
    return {
        "name": name,
        "isMerged": merged,
        "isQueued": queued,
        "pr": {"number": number, "state": "MERGED" if merged else "OPEN"},
    }


class StackTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        manifest = self.temp / "gh-stack.json"
        digest = hashlib.sha256(BUILD).hexdigest()
        manifest.write_text(
            json.dumps(
                {
                    "repository": "o/gh-stack",
                    "version": "v1",
                    "sha256": {"a": digest},
                }
            )
        )
        identity = {
            f"GIT_{role}_{part}": value
            for role in ("AUTHOR", "COMMITTER")
            for part, value in (("NAME", "a"), ("EMAIL", "a@x.invalid"))
        }
        environment = dict(identity, XDG_DATA_HOME=str(self.temp / "data"))
        for patch in (
            mock.patch.object(stack, "MANIFEST", manifest),
            mock.patch.dict(os.environ, environment),
            mock.patch.object(run, "output", self.output),
            mock.patch.object(stack.step_log, "record"),
            mock.patch.object(stack.who_wrote, "check", self.who_wrote),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        # What gh was asked, and the environment it was given
        self.calls, self.envs = [], []
        self.prs, self.stacks, self.view = {}, [], []
        self.others, self.checked = set(), []
        self.failures = {}
        self.downloads = BUILD
        self.repo = None

    def output(self, args, cwd=None, data=None, limit=None, env=None):
        if args[0] == "git":
            return REAL_OUTPUT(args, cwd=self.repo, env=env)
        self.calls.append(args)
        self.envs.append(env)
        what = " ".join(args[1:3])
        if what in self.failures:
            raise self.failures[what]
        if what == "extension install":
            self.install(self.downloads)
        elif what.startswith("api "):
            return json.dumps(self.stacks)
        elif what == "pr view":
            return json.dumps(self.prs[int(args[3])])
        elif what == "repo view":
            return "main"
        elif args[1:3] == ["stack", "view"]:
            return json.dumps({"branches": self.view})
        return ""

    def who_wrote(self, number):
        self.checked.append(number)
        if number in self.others:
            return [f"ASK  PR {number} by someone else"], 1
        return [], 0

    def install(self, content=BUILD):
        stack.binary().parent.mkdir(parents=True, exist_ok=True)
        stack.binary().write_bytes(content)

    def act(self, *args):
        printed = io.StringIO()
        with (
            contextlib.redirect_stdout(printed),
            contextlib.redirect_stderr(printed),
        ):
            code = stack.main(list(args))
        return code, printed.getvalue()

    def extension_calls(self):
        return [call[2:] for call in self.calls if call[1] == "stack"]

    def git(self, *args):
        return REAL_OUTPUT(["git", *args], cwd=self.repo)

    def commit(self, message):
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def clone(self):
        """A clone with branches one and two, stacked and pushed."""
        self.remote = self.temp / "remote.git"
        self.repo = self.temp
        self.git("init", "-q", "--bare", "-b", "main", str(self.remote))
        self.git("clone", "-q", str(self.remote), "mine")
        self.repo = self.temp / "mine"
        self.git("checkout", "-q", "-b", "main")
        self.commit("base")
        for name in ("one", "two"):
            self.git("checkout", "-q", "-b", name)
            self.commit(name)
        self.git("push", "-q", "origin", "main", "one", "two")
        self.view = [branch("one", 1), branch("two", 2)]

    def push_as_someone_else(self, name):
        mine, self.repo = self.repo, self.temp
        self.git("clone", "-q", str(self.remote), "theirs")
        self.repo = self.temp / "theirs"
        self.git("checkout", "-q", name)
        self.commit("theirs")
        self.git("push", "-q", "origin", name)
        self.repo = mine

    def test_links_nothing_without_the_extension_and_does_not_fail(self):
        for command in (("link", "1", "2"), ("checkout", "1")):
            with self.subTest(command):
                code, text = self.act(*command)
                self.assertEqual(code, 0)
                self.assertIn("isn't installed", text)
                self.assertEqual(self.calls, [])

    def test_runs_no_other_build(self):
        self.install(b"another build")
        code, text = self.act("link", "1", "2")
        self.assertEqual(code, 0)
        self.assertIn("isn't the pinned", text)
        for command in ("rebase", "push"):
            self.assertEqual(self.act(command)[0], 1)
        self.assertEqual(self.calls, [])

    def test_installs_the_pinned_version(self):
        code, _ = self.act("install")
        self.assertEqual(code, 0)
        self.assertEqual(
            self.calls,
            [["gh", "extension", "install", "o/gh-stack", "--pin", "v1"]],
        )

    def test_removes_a_download_that_does_not_match(self):
        self.downloads = b"something else"
        code, _ = self.act("install")
        self.assertEqual(code, 1)
        self.assertEqual(self.calls[-1], ["gh", "extension", "remove", "stack"])

    def test_leaves_another_installed_build_alone(self):
        self.install(b"another build")
        self.assertEqual(self.act("install")[0], 1)
        self.assertEqual(self.calls, [])

    def test_shows_no_stack_where_the_repository_has_none(self):
        gone = run.CommandError(["gh"], 1, "gh: Not Found (HTTP 404)")
        self.failures["api repos/{owner}/{repo}/stacks?pull_request=1"] = gone
        self.assertEqual(self.act("show", "1"), (0, "[]\n"))
        self.install()
        code, text = self.act("link", "1", "2")
        self.assertEqual(code, 0)
        self.assertIn("no stacked PRs", text)

    def test_links_a_new_stack_from_the_bottom_up(self):
        self.install()
        self.prs = {1: pr(1, "one", "release"), 2: pr(2, "two", "one")}
        self.assertEqual(self.act("link", "1", "2")[0], 0)
        self.assertEqual(
            self.extension_calls(),
            [["link", "--remote", "origin", "--base", "release", "1", "2"]],
        )

    def test_adds_to_the_top_of_a_stack(self):
        self.install()
        self.prs = {2: pr(2, "two", "one"), 3: pr(3, "three", "two")}
        self.stacks = [
            {"number": 9, "pull_requests": [{"number": 1}, {"number": 2}]}
        ]
        self.assertEqual(self.act("link", "2", "3")[0], 0)
        self.assertEqual(
            self.extension_calls(),
            [["link", "--remote", "origin", "9", "3"]],
        )

    def test_does_not_branch_a_stack(self):
        self.install()
        self.prs = {1: pr(1, "one", "main"), 3: pr(3, "three", "one")}
        self.stacks = [
            {"number": 9, "pull_requests": [{"number": 1}, {"number": 2}]}
        ]
        self.assertEqual(self.act("link", "1", "3")[0], 1)
        self.assertEqual(self.extension_calls(), [])

    def test_never_points_a_pr_at_another_base(self):
        self.install()
        for upper in (
            pr(2, "two", "main"),
            pr(2, "two", "one", state="MERGED"),
            pr(2, "two", "one", fork=True),
        ):
            with self.subTest(upper):
                self.prs = {1: pr(1, "one", "main"), 2: upper}
                self.assertEqual(self.act("link", "1", "2")[0], 1)
        self.assertEqual(self.extension_calls(), [])

    def test_pushes_what_was_rewritten_here(self):
        self.install()
        self.clone()
        self.git("commit", "-q", "--amend", "--allow-empty", "-m", "amended")
        with mock.patch.dict(os.environ, {"GH_STACK_NO_ATOMIC": "1"}):
            code, text = self.act("push")
        self.assertEqual(code, 0, text)
        self.assertEqual(
            self.extension_calls()[-1], ["push", "--remote", "origin"]
        )
        self.assertNotIn("GH_STACK_NO_ATOMIC", self.envs[-1])
        self.assertEqual(self.envs[-1]["GH_STACK_NO_UPDATE_NOTIFIER"], "1")
        self.assertEqual(self.checked, [1, 2])

    def test_rewrites_no_commit_that_was_never_here(self):
        self.install()
        self.clone()
        self.push_as_someone_else("one")
        for command in ("push", "rebase"):
            with self.subTest(command):
                code, text = self.act(command, "--authors-agreed")
                self.assertEqual(code, 1)
                self.assertIn("origin/one has commits", text)
        self.assertEqual({call[0] for call in self.extension_calls()}, {"view"})

    def test_asks_before_rewriting_what_others_wrote(self):
        self.install()
        self.clone()
        self.others = {2}
        code, text = self.act("push")
        self.assertEqual(code, 1)
        self.assertIn("--authors-agreed", text)
        self.assertNotIn("push", [c[0] for c in self.extension_calls()])
        self.assertEqual(self.act("push", "--authors-agreed")[0], 0)

    def test_leaves_merged_and_queued_branches_out(self):
        self.install()
        self.clone()
        self.push_as_someone_else("one")
        for state in ({"merged": True}, {"queued": True}):
            self.view = [branch("one", 1, **state), branch("two", 2)]
            self.assertEqual(self.act("push")[0], 0)

    def test_never_rewrites_the_default_branch(self):
        self.install()
        self.view = [branch("main", 1), branch("two", 2)]
        for command in ("push", "rebase"):
            code, text = self.act(command)
            self.assertEqual(code, 1)
            self.assertIn("default branch", text)
        self.assertEqual({call[0] for call in self.extension_calls()}, {"view"})

    def test_rebases_only_what_is_asked(self):
        self.install()
        self.clone()
        self.assertEqual(self.act("rebase", "--upstack", "--no-trunk")[0], 0)
        self.assertEqual(
            self.extension_calls()[-1],
            ["rebase", "--remote", "origin", "--upstack", "--no-trunk"],
        )

    def test_continues_or_aborts_a_rebase(self):
        self.install()
        for flag in ("--continue", "--abort"):
            self.calls = []
            self.assertEqual(self.act("rebase", flag)[0], 0)
            self.assertEqual(self.extension_calls(), [["rebase", flag]])

    def test_says_when_a_rebase_stops_at_a_conflict(self):
        self.install()
        self.failures["stack rebase"] = run.CommandError(["gh"], 3, "conflict")
        self.assertEqual(self.act("rebase", "--continue")[0], 3)

    def test_checks_out_the_stack_as_github_has_it(self):
        self.install()
        self.assertEqual(self.act("checkout", "2")[0], 0)
        self.assertEqual(
            self.extension_calls(),
            [["unstack", "--local"], ["checkout", "2"]],
        )

    def test_cannot_merge_a_stack(self):
        for command in ("merge", "submit", "sync"):
            with (
                self.subTest(command),
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                stack.parse([command])


class ManifestTest(unittest.TestCase):
    def test_pins_a_version_and_a_checksum_for_each_build(self):
        pinned = json.loads(
            Path(stack.__file__).with_name("gh-stack.json").read_text()
        )
        self.assertRegex(pinned["version"], r"^v\d+\.\d+\.\d+$")
        self.assertTrue(pinned["sha256"])
        for digest in pinned["sha256"].values():
            self.assertRegex(digest, r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
