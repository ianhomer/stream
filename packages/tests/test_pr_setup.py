import io
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from stream import pr_actions, pr_git, pr_setup, worktrees


class FilterCommandTest(unittest.TestCase):
    def check(self, command):
        found = f"filter.named.smudge\n{command}\0"
        with mock.patch.object(pr_setup, "matching_config", return_value=found):
            pr_setup.check_filters()

    def test_accepts_git_lfs(self):
        for command in (
            "git-lfs clean -- %f",
            "git-lfs smudge -- %f",
            "git-lfs smudge --skip -- %f",
            "git-lfs filter-process",
            "git-lfs filter-process --skip",
            "",
        ):
            with self.subTest(command):
                self.check(command)

    def test_refuses_everything_else(self):
        for command in (
            "./filter",
            "/usr/local/bin/filter %f",
            "cat",
            "git-lfs smudge -- %f; ./filter",
            "perl -I /opt/lib filter.pl",
            "python3 -mfilter",
            'sh -c "/opt/wrap ./filter"',
            "awk -f filter.awk",
            "java -jar filter.jar",
            "/opt/f a#b; ./x",
        ):
            with self.subTest(command):
                with self.assertRaisesRegex(ValueError, "filter.named.smudge"):
                    self.check(command)


class UnreviewedCodeTest(unittest.TestCase):
    """Set up a review with real git, in a repository that names programs by
    relative paths."""

    def test_runs_nothing_from_the_pr(self):
        root, ran, _, data = self.make_review()
        with (
            mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
            mock.patch.object(pr_setup.run, "repeatable"),
            mock.patch("sys.stdout", new_callable=io.StringIO) as printed,
        ):
            self.assertEqual(pr_setup.main(["1"]), 0)
            guides = printed.getvalue().split("== AGENTS.md on origin/main")[1]
            self.assertIn("rules on main", guides)
            self.assertNotIn("rules of the PR", guides)
            [made] = (root / ".worktrees" / "repo").iterdir()
            self.assertRegex(made.name, r"^pr-1-.+-review$")
            self.assertTrue((made / "wt-review" / "file.txt").exists())
            self.assertEqual(pr_setup.main(["--remove", str(made)]), 0)
            self.assertFalse(made.exists())
        self.assertEqual(ran.read_text() if ran.exists() else "", "")

    def test_checks_out_links_as_plain_files(self):
        root, _, git, data = self.make_review()
        target = str(root / "outside.txt")
        Path(target).write_text("outside")
        Path("link").symlink_to(target)
        git("add", "link")
        git("commit", "-qm", "commit")
        data["head"] = git("rev-parse", "HEAD")
        with (
            mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
            mock.patch.object(pr_setup.run, "repeatable"),
            mock.patch("sys.stdout", new_callable=io.StringIO),
        ):
            # main sets config in the environment, which would hide what
            # pr-git sets for itself
            with mock.patch.dict(os.environ):
                self.assertEqual(pr_setup.main(["1"]), 0)
        [made] = (root / ".worktrees" / "repo").iterdir()
        checked_out = made / pr_setup.WORKTREE / "link"
        self.assertFalse(checked_out.is_symlink())
        self.assertEqual(checked_out.read_text(), target)
        out = io.TextIOWrapper(io.BytesIO())
        with mock.patch("sys.stdout", out):
            worktree = str(made / pr_setup.WORKTREE)
            self.assertEqual(pr_git.main([worktree, "diff", "--", "link"]), 0)
        self.assertEqual(out.buffer.getvalue(), b"")

    def test_finds_git_lfs_in_no_relative_path_entry(self):
        root, ran, git, data = self.make_review()
        # A stand-in, so that it doesn't matter whether Git LFS is installed
        installed = root / "bin"
        installed.mkdir()
        (installed / "git-lfs").write_text("#!/bin/sh\nexec cat\n")
        (installed / "git-lfs").chmod(0o755)
        git("config", "filter.lfs.smudge", "git-lfs smudge -- %f")
        # Checked out after programs, so they're there for the filter to find
        Path("z.lfs").write_text("z")
        git("add", "z.lfs")
        git("commit", "-qm", "commit")
        data["head"] = git("rev-parse", "HEAD")
        Path(".git/info/attributes").write_text("*.lfs filter=lfs\n")
        entries = ["programs", str(installed), os.environ["PATH"]]
        with (
            mock.patch.dict(os.environ, {"PATH": os.pathsep.join(entries)}),
            mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
            mock.patch.object(pr_setup.run, "repeatable"),
            mock.patch("sys.stdout", new_callable=io.StringIO),
        ):
            self.assertEqual(pr_setup.main(["1"]), 0)
        self.assertEqual(ran.read_text() if ran.exists() else "", "")

    def test_doesnt_start_with_a_relative_filter(self):
        for kind in ("clean", "smudge", "process"):
            with self.subTest(kind):
                root, ran, git, data = self.make_review()
                git("config", f"filter.named.{kind}", "programs/external")
                with (
                    mock.patch.object(
                        pr_setup.pr_data, "fetch", return_value=data
                    ),
                    mock.patch.object(pr_setup.run, "repeatable") as fetched,
                    mock.patch("sys.stderr", new_callable=io.StringIO) as err,
                ):
                    self.assertEqual(pr_setup.main(["1"]), 1)
                self.assertIn(f"filter.named.{kind}", err.getvalue())
                fetched.assert_not_called()
                self.assertFalse((root / ".worktrees").exists())
                self.assertFalse(ran.exists())

    def make_review(self):
        """A repository that names programs by relative paths, as the current
        directory, and the data of a PR to review in it."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        repo, ran = root / "repo", root / "ran"
        repo.mkdir()
        # Review directories go under the home directory
        patched = mock.patch.dict(os.environ, {"HOME": str(root)})
        patched.start()
        self.addCleanup(patched.stop)
        os.environ.pop(worktrees.VARIABLE, None)

        def git(*args):
            config = ["user.name=test", "user.email=test@example.com"]
            config += ["commit.gpgsign=false"]
            options = [part for c in config for part in ("-c", c)]
            done = subprocess.run(
                ["git", *options, *args],
                cwd=repo,
                check=True,
                capture_output=True,
                text=True,
            )
            return done.stdout.strip()

        def commit():
            git("add", "-A")
            git("commit", "-qm", "commit")
            return git("rev-parse", "HEAD")

        git("init", "-q")
        (repo / "file.txt").write_text("base")
        (repo / "AGENTS.md").write_text("rules on main")
        git("update-ref", "refs/remotes/origin/main", commit())
        programs = repo / "programs"
        programs.mkdir()
        for name in (
            "post-checkout",
            "fsmonitor",
            "textconv",
            "external",
            "config-hook",
            "git-lfs",
        ):
            (programs / name).write_text(f'#!/bin/sh\necho {name} >>"{ran}"\n')
            (programs / name).chmod(0o755)
        (repo / ".gitattributes").write_text("*.txt diff=named\n")
        (repo / "file.txt").write_text("head")
        (repo / "AGENTS.md").write_text("rules of the PR")
        head = commit()
        git("config", "core.hooksPath", "programs")
        git("config", "hook.named.command", "programs/config-hook")
        git("config", "hook.named.event", "post-checkout")
        git("config", "core.fsmonitor", "programs/fsmonitor")
        git("config", "diff.external", "programs/external")
        git("config", "diff.named.textconv", "programs/textconv")

        data = {
            "state": "OPEN",
            "head": head,
            "base": "main",
            "defaultBranch": "main",
            "lastReview": None,
        }
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(repo)
        return root, ran, git, data

    def test_diffs_since_a_given_commit_only_if_usable(self):
        _, _, git, data = self.make_review()
        head = data["head"]
        base = git("rev-parse", "origin/main")
        cases = {
            base: f"== Diff since the last review ({base})",
            base[:8]: "== Diff of the whole PR",
            "origin/main": "== Diff of the whole PR",
            "0" * len(head): "== Diff of the whole PR",
        }
        for since, expected in cases.items():
            with (
                self.subTest(since),
                mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
                mock.patch.object(pr_setup.run, "repeatable"),
                mock.patch("sys.stdout", new_callable=io.StringIO) as printed,
            ):
                self.assertEqual(pr_setup.main(["1", "--since", since]), 0)
                self.assertIn(expected, printed.getvalue())


class RemovedNameTest(unittest.TestCase):
    def test_finds_lines_naming_non_ascii_files(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        repo = Path(temp.name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(repo)

        def git(*args):
            config = ["user.name=test", "user.email=test@example.com"]
            config += ["commit.gpgsign=false"]
            options = [part for c in config for part in ("-c", c)]
            subprocess.run(
                ["git", *options, *args], check=True, capture_output=True
            )

        def commit():
            git("add", "-A")
            git("commit", "-qm", "commit")

        git("init", "-q")
        (repo / "café.md").write_text("removed")
        (repo / "naïve.md").write_text("renamed")
        (repo / "links.md").write_text("café.md\nnaïve.md\n")
        commit()
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        (repo / "café.md").unlink()
        (repo / "naïve.md").rename(repo / "plain.md")
        commit()

        self.assertEqual(
            pr_setup.removed_name_lines(repo, "main", "HEAD"),
            ["links.md:1:café.md", "links.md:2:naïve.md"],
        )


class ReadOnlyTest(unittest.TestCase):
    """Set up a review, with git and GitHub stubbed."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = {
            "state": "OPEN",
            "head": "a" * 40,
            "base": "main",
            "defaultBranch": "main",
            "lastReview": None,
        }
        stubs = (
            (pr_setup.pr_data, "fetch", {"return_value": self.data}),
            (pr_setup.worktrees, "prepare", {"return_value": Path(temp.name)}),
            (pr_setup.run, "repeatable", {}),
            (pr_setup.run, "output", {"return_value": ""}),
            (pr_setup.run, "output_bytes", {"return_value": b""}),
            (pr_actions, "post", {}),
            (pr_setup.step_log, "record", {}),
        )
        mocks = {}
        for owner, name, options in stubs:
            patched = mock.patch.object(owner, name, **options)
            mocks[name] = patched.start()
            self.addCleanup(patched.stop)
        self.post = mocks["post"]

    def main(self, *args):
        with (
            mock.patch("sys.stdout", new_callable=io.StringIO) as out,
            mock.patch("sys.stderr", new_callable=io.StringIO) as err,
        ):
            self.assertEqual(pr_setup.main(list(args)), 0)
        return out.getvalue(), err.getvalue()

    def test_writes_nothing_to_github(self):
        self.main("1")
        self.post.assert_not_called()


class RemoveTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for name in ("folder", "prepare"):
            patched = mock.patch.object(
                pr_setup.worktrees, name, return_value=self.root
            )
            patched.start()
            self.addCleanup(patched.stop)

    def make(self):
        made = tempfile.mkdtemp(
            prefix=pr_setup.PREFIX, suffix=pr_setup.SUFFIX, dir=self.root
        )
        return Path(made)

    def test_removes_only_old_leftovers(self):
        old, new = self.make(), self.make()
        lookalike = self.root / "pr-setup-review"
        lookalike.mkdir()
        (lookalike / ".git").write_text("gitdir: elsewhere")
        past = time.time() - pr_setup.STALE_AFTER - 60
        for directory in (old, lookalike):
            os.utime(directory, (past, past))
        with mock.patch("sys.stderr"):
            pr_setup.remove_stale(self.root)
        self.assertEqual(
            [d.exists() for d in (old, new, lookalike)], [False, True, True]
        )

    def test_removes_what_setup_made(self):
        made = self.make()
        (made / "pr.diff").write_text("diff")
        (made / pr_setup.WORKTREE).mkdir()
        with mock.patch.object(pr_setup.run, "output") as output:
            self.assertEqual(pr_setup.main(["--remove", str(made)]), 0)
        self.assertEqual(
            output.call_args.args[0][:3], ["git", "worktree", "remove"]
        )
        self.assertFalse(made.exists())

    def test_a_failed_setup_leaves_nothing(self):
        data = {
            "state": "OPEN",
            "head": "head",
            "base": "main",
            "defaultBranch": "main",
            "lastReview": None,
        }
        made = self.make()
        failure = pr_setup.run.CommandError(["git"], 1, "failed")
        with (
            mock.patch.object(pr_setup.pr_data, "fetch", return_value=data),
            mock.patch.object(pr_setup.run, "repeatable"),
            mock.patch.object(pr_setup.run, "output", side_effect=failure),
            mock.patch.object(
                pr_setup.tempfile, "mkdtemp", return_value=str(made)
            ),
            mock.patch("sys.stdout"),
            mock.patch("sys.stderr"),
        ):
            self.assertEqual(pr_setup.main(["1"]), 1)
        self.assertFalse(made.exists())

    def test_leaves_any_other_directory(self):
        implementation = self.root / "docs-code-review"
        nested = implementation / "pr-1-x-review"
        nested.mkdir(parents=True)
        lookalike = self.root / "pr-setup-review"
        lookalike.mkdir()
        (lookalike / ".git").write_text("gitdir: elsewhere")
        for other in (self.root, implementation, nested, lookalike):
            with self.subTest(other), mock.patch("sys.stderr"):
                self.assertEqual(pr_setup.main(["--remove", str(other)]), 1)
                self.assertTrue(other.exists())


if __name__ == "__main__":
    unittest.main()
