import os
import shutil
import subprocess
import tempfile
import unittest


class GitConfigTest(unittest.TestCase):
    def test_no_config_from_outside_the_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            done = subprocess.run(
                ["git", "config", "--list"],
                cwd=temp,
                env=dict(
                    os.environ, GIT_CEILING_DIRECTORIES=os.path.dirname(temp)
                ),
                check=True,
                capture_output=True,
                text=True,
            )
        self.assertEqual(done.stdout, "")


# Never have a test print a token: a wrapper for gh can hand it a real one
@unittest.skipUnless(shutil.which("gh"), "gh is not installed")
class GitHubTest(unittest.TestCase):
    def gh(self, **extra):
        return subprocess.run(
            ["gh", "api", "rate_limit"],
            env={**os.environ, **extra},
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_gh_doesnt_start(self):
        done = self.gh()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("failed to read configuration", done.stderr)

    def test_cant_reach_github_with_its_own_config(self):
        with tempfile.TemporaryDirectory() as temp:
            done = self.gh(GH_CONFIG_DIR=temp)
        self.assertNotEqual(done.returncode, 0)
        # Stopped at the proxy, whichever login it has
        self.assertIn("127.0.0.1:9", done.stderr)


if __name__ == "__main__":
    unittest.main()
