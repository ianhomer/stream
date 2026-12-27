import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import run, unfinished

real_output = run.output


class UnfinishedTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        origin = self.root / "origin.git"
        self.repo = self.root / "repo"
        self.git("init", "--bare", "-b", "main", str(origin), cwd=self.root)
        self.git("clone", str(origin), str(self.repo), cwd=self.root)
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "commit.gpgsign", "false")
        self.git("switch", "-c", "main")
        self.commit("start")
        self.git("push", "-u", "origin", "main")
        self.pulls = []
        self.ran = []
        before = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, before)
        patches = (
            mock.patch.object(run, "output", self.output),
            mock.patch.object(
                unfinished.status,
                "fetch",
                return_value=(
                    "o/r",
                    {"pageInfo": {"hasNextPage": False}, "nodes": []},
                ),
            ),
        )
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def output(self, args, **options):
        """Run git for real, and stand in for gh."""
        if args[0] == "git":
            self.ran.append((args, options.get("env")))
            return real_output(args, **options)
        if args[1:3] == ["pr", "list"]:
            return json.dumps(self.pulls)
        return "main"

    def git(self, *args, cwd=None):
        return real_output(["git", *args], cwd=cwd or self.repo)

    def commit(self, name):
        (self.repo / name).write_text(name)
        self.git("add", name)
        self.git("commit", "-m", name)
        return self.git("rev-parse", "HEAD")

    def branch(self, name):
        self.git("switch", "-c", name, "main")
        tip = self.commit(name)
        self.git("switch", "main")
        return tip

    def pull(self, name, head, state="MERGED", number=1):
        self.pulls.append(
            {
                "number": number,
                "state": state,
                "headRefName": name,
                "headRefOid": head,
                "isCrossRepository": False,
            }
        )

    def section(self, title):
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(unfinished.main([]), 0)
        found = out.getvalue().split(f"\n{title}:\n")[1].split("\n\n")[0]
        return found.strip().splitlines()

    def test_a_clean_checkout_has_nothing(self):
        for title in ("Uncommitted", "Branches", "Stashes"):
            self.assertEqual(self.section(title), ["- nothing"])

    def test_lists_uncommitted_files_of_each_worktree(self):
        linked = self.root / "linked"
        self.git("worktree", "add", "-b", "side", str(linked))
        (linked / "new").write_text("new")
        self.assertEqual(
            self.section("Uncommitted"), [f"- {linked} (side): 1 file"]
        )

    def test_says_that_a_locked_worktree_folder_is_missing(self):
        linked = self.root / "linked"
        self.git("worktree", "add", "-b", "side", str(linked))
        self.git("worktree", "lock", str(linked))
        shutil.rmtree(linked)
        self.assertEqual(
            self.section("Uncommitted"), [f"- {linked} (side): folder missing"]
        )

    def test_leaves_out_review_worktrees(self):
        review = self.root / "pr-1-abc-review" / "wt-review"
        self.git("worktree", "add", "--detach", str(review))
        (review / "new").write_text("new")
        self.assertEqual(self.section("Uncommitted"), ["- nothing"])

    def test_a_branch_with_no_pr_is_unfinished(self):
        self.branch("feat")
        self.assertEqual(
            self.section("Branches"),
            ["- feat: 1 commit; no PR; not on origin"],
        )

    def test_a_branch_level_with_origin_needs_no_ancestry_check(self):
        self.branch("feat")
        self.git("push", "origin", "feat")
        self.assertEqual(
            self.section("Branches"), ["- feat: 1 commit; no PR; pushed"]
        )
        self.assertFalse([args for args, _ in self.ran if "merge-base" in args])

    def test_a_merged_or_open_branch_is_not(self):
        self.pull("merged", self.branch("merged"))
        self.pull("open", self.branch("open"), "OPEN", 2)
        self.assertEqual(self.section("Branches"), ["- nothing"])

    def test_commits_that_missed_the_merge_are_unfinished(self):
        self.pull("feat", self.branch("feat"))
        self.git("switch", "feat")
        self.commit("late")
        self.git("push", "origin", "feat")
        self.assertEqual(
            self.section("Branches"),
            [
                "- feat: 2 commits; has commits that PR #1 (merged) didn't; "
                "pushed"
            ],
        )

    def test_commits_that_an_open_pr_lacks_are_unfinished(self):
        self.pull("feat", self.branch("feat"), "OPEN")
        self.git("switch", "feat")
        self.commit("late")
        self.assertIn("open PR #1 doesn't", self.section("Branches")[0])

    def push_from_elsewhere(self, ref):
        """A commit that another clone pushes, which this one doesn't have."""
        other = self.root / "other"
        origin = str(self.root / "origin.git")
        self.git("clone", origin, str(other), cwd=self.root)
        for key, value in (
            ("user.name", "Test"),
            ("user.email", "test@example.com"),
            ("commit.gpgsign", "false"),
        ):
            self.git("config", key, value, cwd=other)
        self.git("commit", "--allow-empty", "-m", "elsewhere", cwd=other)
        self.git("push", "origin", f"HEAD:{ref}", cwd=other)
        # As someone would have before, since the script doesn't
        if ref.startswith("refs/heads/"):
            self.git("fetch", "origin")
        return self.git("rev-parse", "HEAD", cwd=other)

    def test_commits_only_on_origin_are_unfinished(self):
        self.push_from_elsewhere("refs/heads/theirs")
        self.assertEqual(
            self.section("Branches"), ["- origin/theirs: 1 commit; no PR"]
        )

    def test_says_when_it_cannot_tell(self):
        self.branch("feat")
        self.pull("feat", "0" * 40)
        self.assertIn("can't tell", self.section("Branches")[0])

    def test_a_branch_pushed_under_another_name(self):
        tip = self.branch("here")
        self.git("push", "-u", "origin", "here:there")
        self.pull("there", tip, "OPEN")
        self.assertEqual(self.section("Branches"), ["- nothing"])

    def test_lists_untracked_files_whatever_the_config_says(self):
        self.git("config", "status.showUntrackedFiles", "no")
        (self.repo / "new").write_text("new")
        self.assertIn("1 file", self.section("Uncommitted")[0])

    def test_changes_no_ref(self):
        self.branch("feat")
        self.git("push", "origin", "feat")
        self.push_from_elsewhere("refs/pull/1/head")
        self.git("push", "origin", "--delete", "feat")
        self.pull("feat", "0" * 40)
        refs = self.git("for-each-ref")
        self.section("Branches")
        self.assertEqual(self.git("for-each-ref"), refs)

    def test_a_partial_clone_fetches_nothing(self):
        origin = self.root / "origin.git"
        self.git("config", "uploadpack.allowFilter", "true", cwd=origin)
        self.git("config", "remote.origin.promisor", "true")
        self.git("config", "remote.origin.partialclonefilter", "blob:none")
        self.branch("feat")
        head = self.push_from_elsewhere("refs/pull/1/head")
        self.pull("feat", head)
        self.assertIn("can't tell", self.section("Branches")[0])
        with mock.patch.dict(os.environ, GIT_NO_LAZY_FETCH="1"):
            with self.assertRaises(run.CommandError):
                self.git("cat-file", "-e", head)

    def test_commits_on_the_default_branch_are_unfinished(self):
        self.commit("local")
        self.assertEqual(
            self.section("Branches"),
            ["- main: 1 commit; not on origin/main; not all pushed"],
        )

    def test_lists_stashes(self):
        (self.repo / "start").write_text("changed")
        self.git("stash")
        self.assertIn("stash@{0}", self.section("Stashes")[0])

    def test_finds_hooks_once_a_report_and_disables_them_for_all_of_it(self):
        self.branch("one")
        self.branch("two")
        for hook in ("first", "second"):
            # The second report must see the hook added since the first
            self.git("config", f"hook.{hook}.command", "false")
            self.ran.clear()
            self.section("Branches")
            finds = [args for args, _ in self.ran if args[1] == "config"]
            self.assertEqual(len(finds), 1)
            envs = [env for args, env in self.ran if args[1] != "config"]
            self.assertGreater(len(envs), 1)
            for env in envs:
                config = {
                    env[f"GIT_CONFIG_KEY_{n}"]: env[f"GIT_CONFIG_VALUE_{n}"]
                    for n in range(int(env["GIT_CONFIG_COUNT"]))
                }
                self.assertEqual(config[f"hook.{hook}.enabled"], "false")
                self.assertEqual(config["core.hooksPath"], os.devnull)
                self.assertEqual(config["core.fsmonitor"], "false")
                self.assertEqual(env["GIT_NO_LAZY_FETCH"], "1")


if __name__ == "__main__":
    unittest.main()
