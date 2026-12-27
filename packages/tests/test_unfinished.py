import io
import json
import os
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

    def test_leaves_out_review_worktrees(self):
        review = self.root / "pr-1-review"
        self.git("worktree", "add", "--detach", str(review))
        (review / "new").write_text("new")
        self.assertEqual(self.section("Uncommitted"), ["- nothing"])

    def test_a_branch_with_no_pr_is_unfinished(self):
        self.branch("feat")
        self.assertEqual(
            self.section("Branches"),
            ["- feat: 1 commit; no PR; not on origin"],
        )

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


if __name__ == "__main__":
    unittest.main()
