"""Link the skills and agents of a clone into Claude Code's user config."""

import argparse
import os
import sys
from pathlib import Path

from stream import run

DESCRIPTION = """Link the skills and agents of this clone into Claude Code's
user config, so they are available in every repository. Safe to run again. Never
replaces anything that is already there."""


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


def install(repo, config):
    """Install everything in repo into config. Returns the exit code."""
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
    skipped = False
    for source, kind in found:
        directory = config / kind
        directory.mkdir(parents=True, exist_ok=True)
        skipped = not link(source, directory) or skipped
    if skipped:
        print(
            "Not everything was installed. Move those aside and run again.",
            file=sys.stderr,
        )
        return 1
    print("Done. Start a new Claude Code session to pick them up.")
    return 0


def main(argv, repo):
    argparse.ArgumentParser(
        prog="install.py", description=DESCRIPTION
    ).parse_args(argv)
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    return install(repo, Path(config).absolute())
