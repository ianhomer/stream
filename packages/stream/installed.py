"""Whether these skills are installed, and this machine can run them."""

import argparse
import os
import shutil
import sys
from pathlib import Path

from stream import install, run

DESCRIPTION = """Check that the skills and agents of this clone are linked into
Claude Code's user config, and that what they need is on this machine. Changes
nothing. Exits 1 if something needs fixing."""

COMMANDS = ("git", "gh")


def linked(source, directory):
    """The result of one skill or agent, and what is wrong with it."""
    target = directory / source.name
    if target.is_symlink() and target.exists() and target.samefile(source):
        return "OK", f"{target} is installed"
    if target.is_symlink():
        other = os.readlink(target)
        return "FIX", f"{target} isn't a link to this clone, but to {other}"
    if target.exists():
        return "FIX", f"{target} isn't a link to this clone"
    # Leaving it out is how you ask for each step yourself
    if (directory.name, source.name) == ("skills", "stream"):
        return "TIP", "the stream skill isn't installed, so ask for each step"
    return "FIX", f"{target} is missing: run install.py"


def left_behind(repo, directory):
    """Links into this clone to a skill or agent that it no longer has."""
    return [
        ("FIX", f"{target} links to nothing: delete it")
        for target in sorted(directory.glob("*"))
        if target.is_symlink()
        and not target.exists()
        and Path(os.readlink(target)).is_relative_to(repo)
    ]


def tools(repo):
    """The results for the programs the skills need."""
    found = [
        ("OK" if shutil.which(name) else "FIX", f"{name} is on PATH")
        for name in COMMANDS
    ]
    wanted = (repo / ".python-version").read_text().strip()
    running = "{}.{}".format(*sys.version_info[:2])
    old = sys.version_info[:2] < tuple(map(int, wanted.split(".")[:2]))
    found.append(
        ("FIX" if old else "OK", f"python3 is {running}, needs {wanted}")
    )
    return found


def clone(repo):
    """The results for the clone, whose checkout is what every session runs."""

    def git(*args):
        return run.output(
            ["git", "-c", "core.fsmonitor=false", "-C", str(repo), *args]
        )

    try:
        branch = git("branch", "--show-current")
        behind = git("rev-list", "--count", "HEAD..origin/main")
    except run.CommandError as error:
        return [("SKIP", f"couldn't check the clone: {error}")]
    found = []
    if branch != "main":
        found.append(("TIP", f"{repo} is on {branch or 'no branch'}, not main"))
    if behind != "0":
        found.append(
            ("TIP", f"{repo} is {behind} commits behind origin/main: pull")
        )
    return found or [("OK", f"{repo} is on main, as last fetched")]


def check(repo, config):
    """Every result, as (result, what it is about) pairs."""
    results = [
        linked(source, config / kind) for source, kind in install.sources(repo)
    ]
    for kind in ("skills", "agents"):
        results += left_behind(repo, config / kind)
    return results + tools(repo) + clone(repo)


def main(argv, repo):
    argparse.ArgumentParser(
        prog="installed.py", description=DESCRIPTION
    ).parse_args(argv)
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    results = check(repo, Path(config).absolute())
    for result, about in results:
        print(f"{result}: {about}")
    return 1 if any(result == "FIX" for result, _ in results) else 0
