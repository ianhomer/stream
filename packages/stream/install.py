"""Link the skills and agents of a clone into Claude Code's user config."""

import argparse
import os
import re
import sys
import tomllib
from pathlib import Path

from stream import agent, run

DESCRIPTION = """Link the skills and agents of this clone into Claude Code's
user config, so they are available in every repository. Safe to run again. Never
replaces anything that is already there."""

# Only the stream mode has this skill, which runs the others in turn
CHAIN = "stream"
MODES = (CHAIN, "standalone")
MODE_HELP = """stream (the default) installs the stream skill, which takes a
change to a ready PR. standalone leaves it out, and removes its link, so that
you ask for each step."""
PROTECT_HELP = """Keep the agent's GitHub App from changing CI workflows, or
stop doing so. Off unless you turn it on, and remembered until you turn it off.
You also have to leave the app's Workflows permission out, as GitHub is what
enforces it."""


def in_worktree(repo):
    """Whether repo is a linked worktree rather than the main checkout."""

    def git_path(option):
        try:
            return run.output(["git", "-C", str(repo), "rev-parse", option])
        except run.CommandError:
            return ""

    return git_path("--git-dir") != git_path("--git-common-dir")


def sources(repo):
    """What to install, as (source, directory name in the config) pairs."""
    skills = sorted((repo / ".agents" / "skills").glob("[!.]*"))
    agents = sorted((repo / ".claude" / "agents").glob("[!.]*.md"))
    return [(s, "skills") for s in skills] + [(a, "agents") for a in agents]


def link(source, directory):
    """Link source into directory. False if something else is in the way."""
    target = directory / source.name
    if target.is_symlink() and target.exists() and target.samefile(source):
        print(f"Already installed: {target}")
    elif target.exists() or target.is_symlink():
        print(f"Skipped, something else is there: {target}", file=sys.stderr)
        return False
    else:
        target.symlink_to(source)
        print(f"Installed: {target}")
    return True


def unlink(source, directory):
    """Remove the link to source. False if something else has its name."""
    target = directory / source.name
    if target.is_symlink() and target.exists() and target.samefile(source):
        target.unlink()
        print(f"Removed: {target}")
    elif target.exists() or target.is_symlink():
        print(
            f"Not removed, as it isn't a link to this clone: {target}",
            file=sys.stderr,
        )
        return False
    return True


# The line that sets it, up to its value
PROTECT_LINE = re.compile(
    r"""^([ \t]*(["']?)protect_workflows\2[ \t]*=[ \t]*)(?:true|false)""",
    re.MULTILINE,
)


def with_protection(text, protect):
    """The TOML text with the top-level protect_workflows set to protect, and
    all else as it was. None if that can't be done.

    The standard library can't write TOML, so this edits the text.
    """
    found = tomllib.loads(text)
    value = "true" if protect else "false"
    if "protect_workflows" not in found:
        # First, as a key after a [table] would belong to the table
        edits = [f"protect_workflows = {value}\n{text}"]
    else:
        # A table or a string can hold a line like it, so try each
        edits = [
            text[: line.end(1)] + value + text[line.end() :]
            for line in PROTECT_LINE.finditer(text)
        ]
    expected = found | {"protect_workflows": protect}
    for edit in edits:
        try:
            if tomllib.loads(edit) == expected:
                return edit
        except tomllib.TOMLDecodeError:
            pass
    return None


def save_protection(directory, protect):
    """Set protect_workflows in the settings file, making it if need be."""
    path = agent.config_file(directory)
    # As bytes, to keep its line endings
    text = path.read_bytes().decode() if path.exists() else ""
    edited = with_protection(text, protect)
    if edited is None:
        value = "true" if protect else "false"
        raise agent.AgentError(
            f"Can't change protect_workflows in {path}. Set it to {value} by hand."
        )
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_bytes(edited.encode())


def set_protection(directory, protect, guide):
    """Turn workflow protection on or off, or leave it where protect is None,
    and say what there is to do on GitHub."""
    on = agent.config(directory).get("protect_workflows", False)
    if protect is not None and protect != on:
        save_protection(directory, protect)
        on = protect
    if protect is False:
        print(
            "Workflow protection is off. To let the app change CI workflows, "
            f"grant it the Workflows permission: {guide}"
        )
    if on:
        print(
            "Workflow protection is on. Remove the app's Workflows permission, "
            f"or don't grant it: {guide}"
        )


def install(repo, config, mode=CHAIN, app_config=None, protect=None):
    """Install what mode has of repo into config. Returns the exit code."""
    # A worktree holds unmerged work, and its links break once it is removed
    if in_worktree(repo):
        print(
            "Not installed: run this from the main checkout, not a worktree.",
            file=sys.stderr,
        )
        return 1
    found = sources(repo)
    if not found:
        print(f"Not installed, nothing to install in: {repo}", file=sys.stderr)
        return 1
    try:
        set_protection(
            app_config or agent.config_dir(),
            protect,
            repo / "docs" / "github-app.md",
        )
    except (agent.AgentError, OSError) as error:
        print(f"Not installed: {error}", file=sys.stderr)
        return 1
    skipped = left = False
    for source, kind in found:
        directory = config / kind
        directory.mkdir(parents=True, exist_ok=True)
        if mode != CHAIN and (kind, source.name) == ("skills", CHAIN):
            left = not unlink(source, directory)
        else:
            skipped = not link(source, directory) or skipped
    if left:
        print(
            f"The {CHAIN} skill may still be installed. Move that aside.",
            file=sys.stderr,
        )
    if skipped:
        print(
            "Not everything was installed. Move those aside and run again.",
            file=sys.stderr,
        )
    if skipped or left:
        return 1
    print(f"Done, in {mode} mode. Start a new Claude Code session.")
    return 0


def main(argv, repo):
    parser = argparse.ArgumentParser(prog="install.py", description=DESCRIPTION)
    parser.add_argument("--mode", choices=MODES, default=CHAIN, help=MODE_HELP)
    parser.add_argument(
        "--protect-workflows",
        action=argparse.BooleanOptionalAction,
        help=PROTECT_HELP,
    )
    args = parser.parse_args(argv)
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    return install(
        repo,
        Path(config).absolute(),
        args.mode,
        protect=args.protect_workflows,
    )
