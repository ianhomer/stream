"""Whether these skills are installed, and this machine can run them."""

import argparse
import os
import shutil
import sys
from pathlib import Path

from stream import agent, app_setup, install, run, step_log

DESCRIPTION = """Check that this clone's skills and agents are linked
into Claude Code's user config. Check that this machine has what they need, and
say which optional settings are on.

Changes nothing, and exits 1 if something needs fixing, which a setting that's
off doesn't."""

COMMANDS = ("git", "gh")

# install.py skips what's already there
REPLACE = "move or delete it, then run install.py"


def linked(source, directory):
    """The result of one skill or agent, and what's wrong with it."""
    target = directory / source.name
    if target.is_symlink() and target.exists() and target.samefile(source):
        return "OK", f"{target} is installed"
    if target.is_symlink():
        other = os.readlink(target)
        about = f"{target} isn't a link to this clone, but to {other}"
        return "FIX", f"{about}: {REPLACE}"
    if target.exists():
        return "FIX", f"{target} isn't a link to this clone: {REPLACE}"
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
        ("OK", f"{name} is on PATH")
        if shutil.which(name)
        else ("FIX", f"{name} isn't on PATH: install it")
        for name in COMMANDS
    ]
    wanted = (repo / ".python-version-min").read_text().strip()
    # Any patch release will do, so only compare and print major and minor
    needed = tuple(map(int, wanted.split(".")[:2]))
    about = "python3 is {}.{}, needs {}.{} or later".format(
        *sys.version_info[:2], *needed
    )
    if sys.version_info[:2] < needed:
        found.append(("FIX", f"{about}: install it"))
    else:
        found.append(("OK", about))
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
        commits = "commit" if behind == "1" else "commits"
        found.append(
            ("TIP", f"{repo} is {behind} {commits} behind origin/main: pull")
        )
    return found or [("OK", f"{repo} is on main, as last fetched")]


def stream_mode(repo, config):
    """Whether the stream skill is installed, rather than standalone mode."""
    source = repo / ".agents" / "skills" / install.CHAIN
    target = config / "skills" / install.CHAIN
    if target.is_symlink() and target.exists() and target.samefile(source):
        return "ON", f"stream mode: {target} is installed"
    if target.is_symlink() or target.exists():
        return "SKIP", f"stream mode: {target} isn't a link to this clone"
    return "OFF", f"stream mode: {target} isn't there, as in standalone mode"


def app_changes_workflows():
    """Whether the app's permissions let it change workflow files, or None with
    why that couldn't be found out."""
    try:
        found = app_setup.app_permissions()
        # A push needs Contents, and one to a workflow needs Workflows too
        return all(
            found.get(name) == "write" for name in ("contents", "workflows")
        ), None
    except (agent.AgentError, run.CommandError, ValueError) as error:
        return None, str(error)


def workflow_protection(app_config):
    """Whether your settings ask for workflows to be protected, and whether the
    app's permissions let it change them, which is what enforces it."""
    try:
        on = agent.config(app_config).get("protect_workflows", False)
    except agent.AgentError as error:
        on, state, setting = None, "SKIP", str(error)
    else:
        state = "ON" if on else "OFF"
        path = agent.config_file(app_config)
        setting = f"{'set' if on else 'not set'} in {path}"
    can, why = app_changes_workflows()
    if can is None:
        allowed = f"Couldn't check whether the app can change workflows: {why}"
    elif can:
        allowed = (
            "The app's permissions let it change workflow files, with Contents "
            "and Workflows write, unless its installation has yet to accept one"
        )
    else:
        allowed = (
            "The app can't change workflow files, as it lacks Contents or "
            "Workflows write. That doesn't limit a push over SSH, which is as "
            "you"
        )
    found = [(state, f"protect workflows: {setting}. {allowed}")]
    if on and can:
        found.append(
            (
                "TIP",
                "workflows may not be protected, though you asked: remove the "
                "app's Workflows permission, as docs/github-app.md says",
            )
        )
    return found


def comment_for_accept(app_config):
    """Whether your settings ask an owner to confirm on a PR."""
    try:
        on = agent.config(app_config).get("comment_for_accept", False)
    except agent.AgentError as error:
        return "SKIP", f"comment for accept: {error}"
    path = agent.config_file(app_config)
    state = "ON" if on else "OFF"
    return state, f"comment for accept: {'set' if on else 'not set'} in {path}"


def team_owners(app_config):
    """Whether your settings ask for team members to be looked up."""
    try:
        on = agent.config(app_config).get("team_owners", False)
    except agent.AgentError as error:
        return "SKIP", f"team owners: {error}"
    path = agent.config_file(app_config)
    state = "ON" if on else "OFF"
    return state, f"team owners: {'set' if on else 'not set'} in {path}"


def step_logging():
    """Whether the skills' steps are logged, from this process's environment."""
    level = step_log.threshold()
    about = f"step log: level is {level} ({step_log.LEVEL})"
    value = os.environ.get(step_log.LEVEL, "")
    if value and value.lower() != level:
        ignored = f"{step_log.LEVEL}={step_log.clean(value)}"
        about = f"step log: level is {level}, as {ignored} isn't a level"
    if step_log.enabled("info"):
        return "ON", f"{about}, so info steps are logged"
    return "OFF", f"{about}, so info steps aren't logged"


def settings(repo, config, app_config):
    """Which optional settings are on. Neither on nor off is a fault."""
    return [
        stream_mode(repo, config),
        *workflow_protection(app_config),
        comment_for_accept(app_config),
        team_owners(app_config),
        step_logging(),
    ]


def check(repo, config):
    """Every result, as (result, what it's about) pairs."""
    results = [
        linked(source, config / kind) for source, kind in install.sources(repo)
    ]
    for kind in ("skills", "agents"):
        results += left_behind(repo, config / kind)
    return results + tools(repo) + clone(repo)


def main(argv, repo):
    argparse.ArgumentParser(
        prog="installed.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    ).parse_args(argv)
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    config = Path(config).absolute()
    results = check(repo, config) + settings(repo, config, agent.config_dir())
    for result, about in results:
        print(f"{result}: {about}")
    return 1 if any(result == "FIX" for result, _ in results) else 0
