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


# Never have a test print a token: a wrapper for gh can hand it a real one, so
# no failure shows what gh printed. A wrapper, such as agent.py's, may ask
# GitHub for a token before it starts gh, and fail at the proxy itself, in
# urllib's words
@unittest.skipUnless(shutil.which("gh"), "gh is not installed")
class GitHubTest(unittest.TestCase):
    def assert_stopped(self, reasons, **extra):
        done = subprocess.run(
            ["gh", "api", "rate_limit"],
            env={**os.environ, **extra},
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertNotEqual(done.returncode, 0)
        error = done.stderr.lower()
        self.assertTrue(
            any(reason in error for reason in reasons),
            f"gh failed for none of: {reasons}",
        )

    def test_gh_doesnt_start(self):
        self.assert_stopped(("failed to read configuration", "urlopen error"))

    def test_cant_reach_github_with_its_own_config(self):
        with tempfile.TemporaryDirectory() as temp:
            # Stopped at the proxy, whichever login it has
            self.assert_stopped(
                ("127.0.0.1:9", "urlopen error"), GH_CONFIG_DIR=temp
            )


if __name__ == "__main__":
    unittest.main()
