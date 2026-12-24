"""Run Claude Code so that git and gh act as a GitHub App.

agent.py [claude options]   start Claude Code
agent.py gh [arguments]     run gh as the app
agent.py credential get     the app's login, for git

See docs/github-app.md for the setup.
"""

import base64
import json
import os
import shlex
import shutil
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from stream import run

# An installation token lasts 60 minutes
TOKEN_REUSE_SECONDS = 50 * 60


class AgentError(Exception):
    pass


def config_dir():
    return Path.home() / ".config" / "stream-agent"


def settings(directory):
    """The values in app.env."""
    path = directory / "app.env"
    lines = path.read_text().splitlines()
    found = dict(line.split("=", 1) for line in lines if "=" in line)
    for key in ("CLIENT_ID", "INSTALLATION_ID"):
        if not found.get(key):
            raise AgentError(f"{key} is not set in {path}")
    return found


def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=")


def app_jwt(client_id, key, now):
    """A token that proves we are the app, signed with its private key."""
    header = {"alg": "RS256", "typ": "JWT"}
    # Issued a minute ago, in case our clock is ahead of GitHub's
    claims = {"iat": now - 60, "exp": now + 540, "iss": client_id}
    unsigned = b".".join(
        encode(json.dumps(part).encode()) for part in (header, claims)
    )
    signature = run.output_bytes(
        ["openssl", "dgst", "-sha256", "-sign", str(key)], data=unsigned
    )
    return (unsigned + b"." + encode(signature)).decode()


def post(url, headers):
    request = urllib.request.Request(url, headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def token(directory):
    """An installation token, cached until it is close to expiring."""
    cache = directory / "token"
    try:
        if time.time() - cache.stat().st_mtime < TOKEN_REUSE_SECONDS:
            cached = cache.read_text().strip()
            if cached:
                return cached
    except FileNotFoundError:
        pass
    app = settings(directory)
    jwt = app_jwt(
        app["CLIENT_ID"], directory / "private-key.pem", int(time.time())
    )
    made = post(
        "https://api.github.com/app/installations/"
        f"{app['INSTALLATION_ID']}/access_tokens",
        {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {jwt}",
        },
    )["token"]
    # mkstemp's file is readable by this user only
    handle, temporary = tempfile.mkstemp(dir=directory)
    with os.fdopen(handle, "w") as file:
        file.write(made)
    os.replace(temporary, cache)
    return made


def real_gh(directory):
    """The gh on PATH, other than the one that calls this script."""
    shim = directory / "bin"
    path = os.pathsep.join(
        entry
        for entry in os.environ.get("PATH", "").split(os.pathsep)
        if Path(entry) != shim
    )
    found = shutil.which("gh", path=path)
    if not found:
        raise AgentError("gh is not on PATH")
    return found


def run_gh(args, directory):
    # Without a token gh would use any login it has, so fail before it runs
    environment = dict(os.environ, GH_TOKEN=token(directory))
    gh = real_gh(directory)
    os.execve(gh, [gh, *args], environment)


def write_shim(directory, script):
    """A gh that runs this script, and a file that puts it first on PATH."""
    shim = directory / "bin"
    shim.mkdir(parents=True, exist_ok=True)
    gh = shim / "gh"
    command = shlex.join([sys.executable, str(script), "gh"])
    gh.write_text(f'#!/bin/sh\nexec {command} "$@"\n')
    gh.chmod(0o700)
    env_file = directory / "env.sh"
    env_file.write_text(f'export PATH={shlex.quote(str(shim))}:"$PATH"\n')
    return shim, env_file


def start_claude(args, directory, script):
    # Stop now, not at the first push, if the app is not set up
    token(directory)
    shim, env_file = write_shim(directory, script)
    environment = dict(
        os.environ,
        PATH=f"{shim}{os.pathsep}{os.environ.get('PATH', '')}",
        # Claude Code runs this before each command, as a shell profile may
        # have reordered PATH
        CLAUDE_ENV_FILE=str(env_file),
    )
    os.execvpe("claude", ["claude", *args], environment)


def main(argv, script):
    directory = config_dir()
    try:
        if argv[:1] == ["gh"]:
            run_gh(argv[1:], directory)
        elif argv[:1] == ["credential"]:
            # git also asks to store and erase, which there is no need for
            if argv[1:] == ["get"]:
                print("username=x-access-token")
                print(f"password={token(directory)}")
        else:
            start_claude(argv, directory, script)
    except (AgentError, KeyError, OSError, ValueError, run.CommandError) as e:
        print(f"agent.py: {e}", file=sys.stderr)
        return 1
    return 0
