"""What's particular to Claude Code, for isolate.py.

Another harness has a module of its own, with the same names, and a profile.
"""

import hashlib
import json
import os
import shutil
import time
from pathlib import Path

from stream import isolate, run

TOOL = "claude"
# Added to isolate.py's help
HELP = """The agent is Claude Code, which gets your arguments. It signs in with
your Claude access token, which expires within hours. Start it again when it
does. It runs in auto mode, in place of Claude Code's sandbox.

The agent gets your Claude account's access, connectors included, so disconnect
GitHub from that account first.

Needs Claude Code, signed in."""
PROFILE = Path("packages/stream/profiles/stream-agent-claude-code.json")
# The folders it needs in the sandbox's folder
FOLDERS = ("claude", "claude/skills", "claude/agents")
# The profile does what Claude Code's sandbox would, so turn that off and use
# auto mode, which still screens commands
ARGS = (
    "--settings",
    json.dumps(
        {
            "sandbox": {"enabled": False},
            "permissions": {"defaultMode": "auto"},
        }
    ),
)
# The variable that Claude Code reads an access token from
TOKEN = "CLAUDE_CODE_OAUTH_TOKEN"
# macOS's own, whatever is on your PATH
SECURITY = "/usr/bin/security"
# Seconds that a token must have left
LEAST_LEFT = 300


def config_folder():
    """Where your own Claude Code keeps its settings."""
    named = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(named or Path.home() / ".claude").absolute()


def saved_logins(failures):
    """What Claude Code has saved of your login: in the keychain, or a file.

    Why the keychain couldn't be read is added to failures.
    """
    service = "Claude Code-credentials"
    # Claude Code has an item for each settings folder that's named
    if named := os.environ.get("CLAUDE_CONFIG_DIR"):
        service += "-" + hashlib.sha256(named.encode()).hexdigest()[:8]
    try:
        yield run.output(
            [SECURITY, "find-generic-password", "-s", service, "-w"]
        )
    except run.CommandError as error:
        # 44 is that there's no item. A failed read prints no token
        if error.code != 44:
            failures.append(f"couldn't read the keychain: {error}")
    try:
        yield (config_folder() / ".credentials.json").read_text()
    except OSError:
        pass


def access_token(login):
    """The access token in a saved login, if it's still current."""
    try:
        found = json.loads(login)["claudeAiOauth"]
        if found["expiresAt"] / 1000 > time.time() + LEAST_LEFT:
            return found["accessToken"]
    except (ValueError, KeyError, TypeError):
        # Nothing of it is said, as it holds your tokens
        pass
    return None


def sign_in():
    """The variables that sign the agent in, with your access token alone.

    The one your shell has set, or else that of your Claude Code login. Its
    refresh token stays outside the sandbox.
    """
    if token := os.environ.get(TOKEN):
        return {TOKEN: token}
    failures = []
    for login in saved_logins(failures):
        if token := access_token(login):
            return {TOKEN: token}
    refusal = (
        "no current Claude login: run claude (and /login if asked), then retry"
    )
    raise isolate.Refused("\n".join([refusal, *failures]))


def link_installed():
    """Link your skills and agents into the agent's settings folder.

    Returns the grants to read what the links lead to.
    """
    # Where install.py puts them
    config = config_folder()
    grants = []
    for kind in ("skills", "agents"):
        links = isolate.sandbox() / "claude" / kind
        shutil.rmtree(links)
        links.mkdir()
        for entry in sorted((config / kind).glob("*")):
            if not entry.exists():
                continue
            target = Path(os.path.realpath(entry))
            if isolate.agent_can_write(target):
                raise isolate.Refused(
                    f"{entry} leads to where the agent can write"
                )
            (links / entry.name).symlink_to(target)
            grants += [
                "--read" if target.is_dir() else "--read-file",
                str(target),
            ]
    return grants
