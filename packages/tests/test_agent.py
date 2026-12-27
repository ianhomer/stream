import base64
import contextlib
import io
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import agent


def decode(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


class AgentTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.directory = self.root / ".config/stream-agent"
        self.directory.mkdir(parents=True)
        (self.directory / "app.env").write_text(
            "CLIENT_ID=abc\nINSTALLATION_ID=7\n"
        )
        # The real gh, or a stand-in for it
        (self.root / "gh").write_text("#!/bin/sh\n")
        (self.root / "gh").chmod(0o700)
        self.post = self.patch(agent, "post", return_value={"token": "ghs_a"})
        self.sign = self.patch(
            agent.run, "output_bytes", return_value=b"signature"
        )
        self.execve = self.patch(agent.os, "execve")
        self.patch(agent.Path, "home", return_value=self.root)
        environment = mock.patch.dict(os.environ, {"PATH": str(self.root)})
        environment.start()
        self.addCleanup(environment.stop)

    def patch(self, target, name, **kwargs):
        patcher = mock.patch.object(target, name, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def main(self, *argv, stdin=""):
        self.patch(agent.sys, "stdin", new=io.StringIO(stdin))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            with contextlib.redirect_stderr(io.StringIO()):
                code = agent.main(list(argv), Path("/clone/agent.py"))
        return code, out.getvalue()

    def test_signs_a_jwt_for_the_app(self):
        jwt = agent.app_jwt("abc", Path("key.pem"), 1000)
        header, claims, signature = jwt.split(".")
        self.assertEqual(json.loads(decode(header))["alg"], "RS256")
        self.assertEqual(
            json.loads(decode(claims)),
            {"iat": 940, "exp": 1540, "iss": "abc"},
        )
        self.assertEqual(decode(signature), b"signature")
        self.assertEqual(
            self.sign.call_args.kwargs["data"], f"{header}.{claims}".encode()
        )

    def test_makes_a_token_once_until_it_is_old(self):
        self.assertEqual(agent.token(self.directory), "ghs_a")
        self.assertEqual(agent.token(self.directory), "ghs_a")
        self.assertEqual(self.post.call_count, 1)
        self.assertIn("/installations/7/", self.post.call_args.args[0])
        cache = self.directory / "cache/token"
        self.assertEqual(cache.stat().st_mode & 0o777, 0o600)
        self.assertEqual(cache.parent.stat().st_mode & 0o777, 0o700)
        os.utime(cache, (0, 0))
        agent.token(self.directory)
        self.assertEqual(self.post.call_count, 2)

    def test_ignores_a_cache_dated_ahead(self):
        agent.cache_dir(self.directory)
        cache = self.directory / "cache/token"
        cache.write_text("ghs_b")
        later = cache.stat().st_mtime + 3600
        os.utime(cache, (later, later))
        self.assertEqual(agent.token(self.directory), "ghs_a")

    def test_env_keeps_an_old_shim_it_cannot_replace(self):
        self.main("env")
        gh = self.directory / "bin/gh"
        gh.write_text("#!/bin/sh\n# from an older clone\n")
        gh.parent.chmod(0o500)
        self.addCleanup(gh.parent.chmod, 0o700)
        code, out = self.main("env")
        self.assertEqual(code, 0)
        self.assertIn(str(gh.parent), out)
        self.assertIn("older clone", gh.read_text())

    def test_ignores_a_cache_that_is_not_one_word(self):
        agent.cache_dir(self.directory)
        (self.directory / "cache/token").write_text("ghs_b\nhost=example.com\n")
        self.assertEqual(agent.token(self.directory), "ghs_a")

    def test_works_with_only_the_cache_writable(self):
        self.main("env")
        for path in (self.directory / "bin", self.directory):
            path.chmod(0o500)
            self.addCleanup(path.chmod, 0o700)
        self.assertEqual(self.main("env")[0], 0)
        self.assertEqual(self.main("token"), (0, "ghs_a\n"))

    def test_gives_git_the_token(self):
        asked = "capability[]=authtype\nprotocol=https\nhost=github.com\n\n"
        self.assertEqual(
            self.main("credential", "get", stdin=asked),
            (0, "username=x-access-token\npassword=ghs_a\n"),
        )
        self.assertEqual(self.main("credential", "store", stdin=asked), (0, ""))

    def test_gives_no_token_for_anywhere_else(self):
        for asked in (
            "",
            "host=github.com\n",
            "protocol=https\n",
            "protocol=http\nhost=github.com\n",
            "protocol=https\nhost=example.com\n",
            "protocol=https\nhost=github.com.example.com\n",
            "protocol=https\nhost=gist.github.com\n",
            "protocol=https\n\nhost=github.com\n",
        ):
            with self.subTest(asked):
                self.assertEqual(
                    self.main("credential", "get", stdin=asked), (0, "")
                )
        self.post.assert_not_called()

    def test_runs_the_real_gh_with_the_token(self):
        agent.write_shim(self.directory, Path("/clone/agent.py"))
        shim = self.directory / "bin"
        os.environ["PATH"] = f"{shim}{os.pathsep}{self.root}"
        self.main("gh", "pr", "list")
        path, args, environment = self.execve.call_args.args
        self.assertEqual(path, str(self.root / "gh"))
        self.assertEqual(args[1:], ["pr", "list"])
        self.assertEqual(environment["GH_TOKEN"], "ghs_a")

    def test_never_runs_gh_without_a_token(self):
        self.post.side_effect = OSError("refused")
        self.assertEqual(self.main("gh", "pr", "list")[0], 1)
        self.execve.assert_not_called()

    def test_env_puts_the_apps_gh_first(self):
        code, out = self.main("env")
        self.assertEqual(code, 0)
        shim = self.directory / "bin"
        self.assertIn("/clone/agent.py gh", (shim / "gh").read_text())
        found = subprocess.run(
            ["/bin/sh", "-c", 'eval "$1"; echo "$PATH"', "sh", out],
            env={"PATH": "/usr/bin"},
            capture_output=True,
            text=True,
        )
        self.assertEqual(found.stdout, f"{shim}:/usr/bin\n")

    def test_env_replaces_the_shim_whole(self):
        self.main("env")
        gh = self.directory / "bin/gh"
        gh.write_text("#!/bin/sh\n# from an older clone\n")
        with gh.open() as running:
            before = gh.read_text()
            self.main("env")
            self.assertNotEqual(
                os.fstat(running.fileno()).st_ino, gh.stat().st_ino
            )
            self.assertEqual(running.read(), before)
        self.assertEqual(gh.stat().st_mode & 0o777, 0o700)
        self.assertEqual(list(gh.parent.iterdir()), [gh])

    def test_env_shims_gh_even_if_the_app_is_not_set_up(self):
        (self.directory / "app.env").unlink()
        self.assertEqual(self.main("env")[0], 0)
        self.assertTrue((self.directory / "bin/gh").exists())
        self.post.assert_not_called()

    def test_prints_a_token(self):
        self.assertEqual(self.main("token"), (0, "ghs_a\n"))

    def test_fails_if_the_app_is_not_set_up(self):
        (self.directory / "app.env").write_text("CLIENT_ID=abc\n")
        self.assertEqual(self.main("token"), (1, ""))

    def test_fails_if_the_reply_has_no_token(self):
        self.post.return_value = {}
        self.assertEqual(self.main("token"), (1, ""))

    def test_rejects_anything_else(self):
        for argv in ([], ["claude"], ["--model", "x"]):
            with self.subTest(argv):
                self.assertEqual(self.main(*argv), (2, ""))


if __name__ == "__main__":
    unittest.main()
