"""Start Claude Code under nono, in a clone of its own."""

import os
import re
import shutil
import sys
from pathlib import Path

from stream import run

DESCRIPTION = """Usage: isolate.py [claude arguments]

Start Claude Code in a nono sandbox, with only what the profiles in
packages/stream/profiles/ declare. Run it from your checkout of a GitHub
repository. The agent works in its own clone, in
~/.local/share/stream-sandbox/clones/, and can't write to your checkout. Don't
run git or scripts in that clone, or its worktrees, outside the sandbox.

Needs macOS, nono and Claude Code."""

# The profiles name this folder
SANDBOX = Path(".local/share/stream-sandbox")
# What's in it that every session shares
FOLDERS = (
    "tmp",
    "installs",
    "gh",
    "state",
    "claude",
    "claude/skills",
    "claude/agents",
    "clones",
    "worktrees",
)
PROFILE = Path("packages/stream/profiles/stream-agent-claude-code.json")
# Apple's git. The profiles deny where Homebrew's is
GIT_FOLDER = Path("/Library/Developer/CommandLineTools/usr/bin")

NAME = r"([A-Za-z0-9_][A-Za-z0-9._-]*)"
# github.com as the host, of a URL or of git's user@host:path
ORIGIN = re.compile(
    r"^(?:(?:https?|ssh|git)://(?:[^/@]*@)?github\.com/"
    r"|(?:[^/@:]+@)?github\.com:)"
    rf"{NAME}/{NAME}/?$"
)
VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")


class Refused(Exception):
    """Why the agent doesn't start."""


def sandbox():
    return Path.home() / SANDBOX


def agent_can_write(path):
    return Path(os.path.realpath(path)).is_relative_to(
        os.path.realpath(sandbox())
    )


def find(tool):
    """The tool to run outside the sandbox."""
    found = shutil.which(tool)
    if not found:
        raise Refused(f"{tool} isn't installed, or isn't on your PATH")
    if agent_can_write(found):
        raise Refused(f"{found} is in a folder that the agent can write")
    return found


def check_version(nono, repo):
    oldest = (repo / ".nono-version-min").read_text().strip()
    printed = run.output([nono, "--version"])
    found = VERSION.search(printed)
    wanted = tuple(map(int, oldest.split(".")))
    if not found or tuple(map(int, found.groups())) < wanted:
        raise Refused(f"needs nono {oldest} or later, not: {printed}")


def repository():
    """The owner and name of the repository on GitHub that we're run in."""
    url = run.output(["git", "remote", "get-url", "origin"])
    found = ORIGIN.search(url)
    if not found:
        # Not the URL, which can hold a token
        raise Refused("origin isn't a repository on GitHub")
    return found[1], found[2].removesuffix(".git")


def make_folders(name):
    """Make the agent's folders, none of which may be, or be under, a link.

    A link would widen what's granted, and get round the profiles' rules.
    """
    own = [f"clones/{name}", f"worktrees/{name}"]
    home = os.path.realpath(Path.home())
    for folder in (*FOLDERS, *own):
        path = SANDBOX / folder
        if os.path.realpath(Path.home() / path) != os.path.join(home, path):
            raise Refused(f"~/{path} is a link, or is under one. Remove it")
    # git makes the clone
    for folder in (*FOLDERS, own[1]):
        (sandbox() / folder).mkdir(parents=True, exist_ok=True)


def link_installed():
    """Link the user's skills and agents into the agent's settings folder.

    Returns the grants to read what the links lead to.
    """
    # Where install.py puts them
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    config = Path(config).absolute()
    grants = []
    for kind in ("skills", "agents"):
        links = sandbox() / "claude" / kind
        shutil.rmtree(links)
        links.mkdir()
        for entry in sorted((config / kind).glob("*")):
            if not entry.exists():
                continue
            target = Path(os.path.realpath(entry))
            if agent_can_write(target):
                raise Refused(f"{entry} leads to where the agent can write")
            (links / entry.name).symlink_to(target)
            grants += [
                "--read" if target.is_dir() else "--read-file",
                str(target),
            ]
    return grants


def prepare(args, repo):
    """Get ready, and return the agent's clone and the command to run in it."""
    if sys.platform != "darwin":
        raise Refused(
            "the sandbox only runs on macOS. The skills work here without it"
        )
    if agent_can_write(Path.cwd()) or agent_can_write(repo):
        raise Refused(
            "run this from your own checkouts, not from where the agent writes"
        )
    find("git")
    nono = find("nono")
    claude = find("claude")
    check_version(nono, repo)
    if not (GIT_FOLDER / "git").exists():
        raise Refused(
            "needs Apple's Command Line Tools: run xcode-select --install"
        )

    owner, repo_name = repository()
    # Owner names can't contain _, so no two repositories share a folder
    name = f"{owner}_{repo_name}"
    make_folders(name)
    clone = sandbox() / "clones" / name
    worktrees = sandbox() / "worktrees" / name
    # Only ever run git here to make it. Its config, which the agent can write,
    # can name commands to run
    if not (clone / ".git").exists():
        print(f"Cloning {owner}/{repo_name} into {clone}", file=sys.stderr)
        url = f"https://github.com/{owner}/{repo_name}.git"
        try:
            run.output(
                ["git", "clone", url, str(clone)], limit=run.TRANSFER_LIMIT
            )
        except run.CommandError as error:
            raise Refused(
                f"{error}\nIf Git couldn't sign in, run: gh auth setup-git"
            ) from error

    command = [nono, "run", "--profile", str(repo / PROFILE), "--allow-cwd"]
    command += ["--allow", str(worktrees), "--read", str(repo)]
    command += link_installed()
    return clone, [*command, "--", claude, *args]


def main(argv, repo):
    if argv[:1] in (["-h"], ["--help"]):
        print(DESCRIPTION)
        return 0
    # A relative entry would be looked for in the agent's clone
    entries = os.environ.get("PATH", "").split(os.pathsep)
    path = [entry for entry in entries if os.path.isabs(entry)]
    os.environ["PATH"] = os.pathsep.join(path)
    try:
        clone, command = prepare(argv, repo)
        os.chdir(clone)
        os.environ["PATH"] = os.pathsep.join([str(GIT_FOLDER), *path])
        # nono passes on only the variables that the profiles declare
        os.execv(command[0], command)
    except (Refused, run.CommandError, OSError) as error:
        print(f"isolate.py: {error}", file=sys.stderr)
        return 1
