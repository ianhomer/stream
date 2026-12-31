import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import fetch_default, run


class FetchDefaultTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.origin = self.root / "origin"
        self.repo = self.root / "repo"
        self.git("init", "-b", "main", str(self.origin), cwd=self.root)
        self.configure(self.origin)
        self.first = self.commit("start")
        self.git("clone", str(self.origin), str(self.repo), cwd=self.root)
        self.configure(self.repo)
        self.latest = self.commit("fixed")
        before = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, before)

    def git(self, *args, cwd=None):
        return run.output(["git", *args], cwd=cwd or self.repo)

    def configure(self, repo):
        self.git("config", "user.name", "Test", cwd=repo)
        self.git("config", "user.email", "test@example.com", cwd=repo)
        self.git("config", "commit.gpgsign", "false", cwd=repo)

    def commit(self, name):
        """A commit on origin."""
        (self.origin / name).write_text(name)
        self.git("add", name, cwd=self.origin)
        self.git("commit", "-m", name, cwd=self.origin)
        return self.git("rev-parse", "HEAD", cwd=self.origin)

    def fetch(self):
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            code = fetch_default.main([])
        return code, out.getvalue()

    def refs(self):
        """Every ref here, with what each points at."""
        listed = self.git(
            "for-each-ref", "--format=%(refname) %(objectname) %(symref)"
        )
        return dict(line.split(" ", 1) for line in listed.splitlines())

    def assert_only_default_moved(self, before):
        after = self.refs()
        ref = "refs/remotes/origin/main"
        self.assertEqual(after[ref].strip(), self.latest)
        # origin/HEAD points at it, so shows the same commit
        for name in (ref, "refs/remotes/origin/HEAD"):
            before.pop(name, None)
            after.pop(name, None)
        self.assertEqual(after, before)

    def test_fetches_the_latest_default_branch(self):
        code, out = self.fetch()
        self.assertEqual(code, 0)
        self.assertIn(f"Judge origin/main, at {self.latest}.", out)
        self.assertEqual(self.git("show", "origin/main:fixed"), "fixed")

    def test_leaves_the_checkout_alone(self):
        (self.repo / "start").write_text("edited")
        before = self.refs()
        self.fetch()
        self.assert_only_default_moved(before)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.first)
        self.assertEqual((self.repo / "start").read_text(), "edited")
        self.assertFalse((self.repo / "fixed").exists())
        self.assertFalse((self.repo / ".git" / "FETCH_HEAD").exists())

    def test_writes_no_other_ref_whatever_the_config_says(self):
        self.git("tag", "v1", cwd=self.origin)
        self.git("branch", "other", cwd=self.origin)
        self.git("tag", "local-only")
        self.git("update-ref", "refs/remotes/origin/gone", self.first)
        self.git("config", "remote.origin.tagOpt", "--tags")
        self.git("config", "fetch.prune", "true")
        self.git("config", "fetch.pruneTags", "true")
        self.git("config", "remote.origin.followRemoteHEAD", "always")
        self.git("switch", "-c", "work")
        self.git(
            "config",
            "--add",
            "remote.origin.fetch",
            "+refs/heads/*:refs/heads/*",
        )
        before = self.refs()
        self.assertEqual(self.fetch()[0], 0)
        self.assert_only_default_moved(before)

    def test_runs_no_hook(self):
        ran = self.root / "ran"
        hook = self.repo / ".git" / "hooks" / "reference-transaction"
        hook.write_text(f"#!/bin/sh\ntouch '{ran}'\n")
        hook.chmod(0o755)
        self.assertEqual(self.fetch()[0], 0)
        self.assertFalse(ran.exists())

    def test_follows_a_default_branch_that_origin_renamed(self):
        self.git("branch", "-m", "trunk", cwd=self.origin)
        code, out = self.fetch()
        self.assertEqual(code, 0)
        self.assertIn(f"Judge origin/trunk, at {self.latest}.", out)

    def test_judges_what_was_last_fetched_if_origin_is_gone(self):
        shutil.rmtree(self.origin)
        code, out = self.fetch()
        self.assertEqual(code, 2)
        self.assertIn("Not fetched: ", out)
        self.assertIn(f"Judge origin/main, at {self.first}, as last", out)

    def lose_origin_and_its_head(self):
        """As where the remote was added, not cloned, and is now offline."""
        self.git("symbolic-ref", "--delete", "refs/remotes/origin/HEAD")
        shutil.rmtree(self.origin)

    def test_judges_main_if_nothing_records_the_default(self):
        self.lose_origin_and_its_head()
        code, out = self.fetch()
        self.assertEqual(code, 2)
        self.assertIn(f"Judge origin/main, at {self.first}, as last", out)

    def test_judges_master_if_nothing_records_the_default(self):
        self.git("update-ref", "refs/remotes/origin/master", self.first)
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        self.lose_origin_and_its_head()
        self.assertIn(f"Judge origin/master, at {self.first}", self.fetch()[1])

    def test_picks_neither_of_main_and_master(self):
        self.git("update-ref", "refs/remotes/origin/master", self.first)
        self.lose_origin_and_its_head()
        self.assertIn("Judge the checkout", self.fetch()[1])

    def test_judges_the_checkout_without_an_origin(self):
        self.git("remote", "remove", "origin")
        code, out = self.fetch()
        self.assertEqual(code, 2)
        self.assertIn("Judge the checkout", out)
