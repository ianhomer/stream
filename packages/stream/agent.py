"""Make git and gh act as a GitHub App, for any agent.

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
import tomllib
import urllib.request
from pathlib import Path

from stream import run

# An installation token lasts 60 minutes
TOKEN_REUSE_SECONDS = 50 * 60


USAGE = """usage: agent.py <command>

  env               print shell code that puts the app's gh first on PATH
  gh [arguments]    run gh as the app
  credential get    the app's login, as a git credential helper,
                    only for https://github.com
  token             print an installation token

See docs/github-app.md for the setup."""


class AgentError(Exception):
    pass


def config_dir():
    return Path.home() / ".config" / "stream-agent"


def config_file(directory):
    """Your settings. install.py writes it."""
    return directory / "config.toml"


def config(directory):
    """The values in config.toml, none if there's no file.

    A file that can't be understood is an error, so that it's never taken to
    turn a setting off.
    """
    path = config_file(directory)
    try:
        found = tomllib.loads(path.read_bytes().decode())
    except FileNotFoundError:
        return {}
    except ValueError as error:
        raise AgentError(f"{path} isn't valid TOML: {error}") from error
    except OSError as error:
        raise AgentError(
            f"Can't read {path}: {error}. Check its permissions."
        ) from error
    for key in ("protect_workflows", "comment_for_accept", "team_owners"):
        if not isinstance(found.get(key, False), bool):
            raise AgentError(
                f"{key} isn't true or false in {path}. "
                "Set it to true or false, without quotes."
            )
    return found


def comment_for_accept(directory):
    """Whether an owner has to confirm on a PR, as well as approve it."""
    try:
        return config(directory).get("comment_for_accept", False)
    except AgentError as error:
        # It may have asked for it, so don't ask for less
        print(error, file=sys.stderr)
        return True


def team_owners(directory):
    """Whether to look up who is in a team that CODEOWNERS names."""
    try:
        return config(directory).get("team_owners", False)
    except AgentError as error:
        # Without the lookup, nobody more is trusted
        print(error, file=sys.stderr)
        return False


def settings(directory):
    """The values in app.env."""
    path = directory / "app.env"
    lines = path.read_text().splitlines()
    found = dict(line.split("=", 1) for line in lines if "=" in line)
    for key in ("CLIENT_ID", "INSTALLATION_ID"):
        if not found.get(key):
            raise AgentError(
                f"{key} isn't set in {path}. "
                f"Add a {key}= line, as docs/github-app.md says."
            )
    return found


def encode(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=")


def app_jwt(client_id, key, now):
    """A token that proves we're the app, signed with its private key."""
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


def cache_dir(directory):
    """Where the token is kept, made if need be.

    It's the only part of the directory that's written to for a token, so a
    sandbox can keep the rest read-only.
    """
    cache = directory / "cache"
    cache.mkdir(mode=0o700, exist_ok=True)
    return cache


def token(directory):
    """An installation token, cached until it's close to expiring."""
    cache = directory / "cache" / "token"
    try:
        # A sandbox can set the time too, and one ahead of now is never old
        if 0 <= time.time() - cache.stat().st_mtime < TOKEN_REUSE_SECONDS:
            cached = cache.read_text().strip()
            # A sandbox may write this file, so only one word is passed on, and
            # not extra lines for git to read
            if cached.split() == [cached]:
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
    ).get("token")
    if not made:
        raise AgentError("GitHub's reply had no token")
    # mkstemp's file is readable by this user only
    handle, temporary = tempfile.mkstemp(dir=cache_dir(directory))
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
        raise AgentError("gh isn't on PATH. Install it.")
    return found


def run_gh(args, directory):
    # Without a token gh would use any login it has, so fail before it runs
    environment = dict(os.environ, GH_TOKEN=token(directory))
    gh = real_gh(directory)
    os.execve(gh, [gh, *args], environment)


def write_shim(directory, script):
    """A gh that runs this script. Returns the directory it's in."""
    shim = directory / "bin"
    shim.mkdir(parents=True, exist_ok=True)
    gh = shim / "gh"
    command = shlex.join([sys.executable, str(script), "gh"])
    content = f'#!/bin/sh\nexec {command} "$@"\n'
    # A sandbox may keep the shim read-only, so only write it if it has changed
    if gh.is_file() and os.access(gh, os.X_OK) and gh.read_text() == content:
        return shim
    # Replaced whole, as a gh running meanwhile would find a part written file
    # and could succeed having done nothing
    try:
        handle, temporary = tempfile.mkstemp(dir=shim)
        with os.fdopen(handle, "w") as file:
            file.write(content)
        os.chmod(temporary, 0o700)
        os.replace(temporary, gh)
    except OSError as error:
        if not gh.is_file():
            raise
        # The old shim still comes before any other gh, so keep using it
        print(
            f"agent.py: couldn't update {gh}, so kept the old one. "
            f"Check {shim} is writable: {error}",
            file=sys.stderr,
        )
    return shim


def asks_for_github(lines):
    """Whether what git asks a credential for is https://github.com.

    git writes key=value lines, up to a blank line. It asks for any host the
    helper is configured for, so the token is for github.com over HTTPS only.
    """
    asked = {}
    for line in lines:
        line = line.rstrip("\n")
        if not line:
            break
        key, _, value = line.partition("=")
        asked[key] = value
    return (asked.get("protocol"), asked.get("host")) == ("https", "github.com")


def main(argv, script):
    directory = config_dir()
    try:
        if argv[:1] == ["gh"]:
            run_gh(argv[1:], directory)
        elif argv[:1] == ["credential"]:
            # git also asks to store and erase, which there's no need for
            if argv[1:] == ["get"] and asks_for_github(sys.stdin):
                print("username=x-access-token")
                print(f"password={token(directory)}")
        elif argv == ["env"]:
            # No token is needed here. If the app isn't set up, the shim
            # still comes first, so gh fails and doesn't use another login
            shim = write_shim(directory, script)
            print(f'export PATH={shlex.quote(str(shim))}:"$PATH"')
            # Made now, as a sandbox can't grant a directory that isn't there.
            # After the PATH line, which is needed even if this fails
            cache_dir(directory)
        elif argv == ["token"]:
            print(token(directory))
        else:
            print(USAGE, file=sys.stderr)
            return 2
    except (AgentError, KeyError, OSError, ValueError, run.CommandError) as e:
        print(f"agent.py: {e}", file=sys.stderr)
        if isinstance(e, FileNotFoundError):
            print("See docs/github-app.md for the setup.", file=sys.stderr)
        return 1
    return 0
