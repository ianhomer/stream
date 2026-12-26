import os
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


if __name__ == "__main__":
    unittest.main()
