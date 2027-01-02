"""What's particular to Claude Code, for isolate.py.

Another harness has a module of its own, with the same names, and a profile.
"""

import json
import os
import shutil
from pathlib import Path

from stream import isolate

TOOL = "claude"
# Added to isolate.py's help
HELP = """The agent is Claude Code, which gets your arguments. It runs in auto mode,
in place of Claude Code's sandbox.

It signs in with the access token in CLAUDE_CODE_OAUTH_TOKEN, and doesn't start
without one. claude setup-token makes a long-lived token, with a Claude
subscription. The agent can read the token, so disconnect GitHub from that
Claude account first.

Needs Claude Code."""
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


def sign_in():
    """The variables that sign the agent in, with your access token alone."""
    if token := os.environ.get(TOKEN):
        return {TOKEN: token}
    raise isolate.Refused(
        f"set {TOKEN} to a Claude access token, then retry.\n"
        "claude setup-token makes a long-lived one, with a Claude subscription"
    )


def link_installed():
    """Link your skills and agents into the agent's settings folder.

    Returns the grants to read what the links lead to.
    """
    # Where install.py puts them
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    config = Path(config).absolute()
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
