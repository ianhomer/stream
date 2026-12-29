"""Link the skills and agents of a clone into Claude Code's user config."""

import argparse
import json
import os
import re
import sys
import tomllib
from pathlib import Path

from stream import agent, run

DESCRIPTION = """Link the skills and agents of this clone into Claude Code's
user config, so they're available in every repository. Safe to run again. Never
replaces anything that's already there."""

# Only the stream mode has this skill, which runs the others in turn
CHAIN = "stream"
# manual is for those who want to take each step themselves. If they only
# deleted the link, the next install would add it back.
#
# The mode is saved in config.toml, so that a later run keeps it, and so that
# pr.py can post no review in manual mode. The links alone don't tell it, as they
# can be in any Claude config directory, or lead to another clone.
MODE_HELP = """stream, the default, installs the stream skill, which takes a
change to a ready PR. manual leaves it out, and removes its link, so that
you ask for each step, such as implement, review and address findings, and
no review is posted to a PR. The mode is remembered until you give another."""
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
    # This takes in common, which the skills share, as a copy in each would drift
    # apart. It's beside them, not in .agents/common, as the path there from an
    # installed skill depends on whether the skill's link is followed first.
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


def with_setting(text, key, value):
    """The TOML text with the top-level key set to value, and all else as it was.
    None if that can't be done.

    The standard library can't write TOML, so this edits the text.
    """
    found = tomllib.loads(text)
    # JSON writes a boolean, and a plain string such as a mode, as TOML does
    written = json.dumps(value)
    if key not in found:
        # First, as a key after a [table] would belong to the table
        edits = [f"{key} = {written}\n{text}"]
    else:
        # The line that sets it, up to its value
        lines = re.finditer(
            rf"""^([ \t]*(["']?){key}\2[ \t]*=[ \t]*)"""
            r"""(?:true|false|"[^"\\\n]*"|'[^'\n]*')""",
            text,
            re.MULTILINE,
        )
        # A table or a string can hold a line like it, so try each
        edits = [
            text[: line.end(1)] + written + text[line.end() :] for line in lines
        ]
    expected = found | {key: value}
    for edit in edits:
        try:
            if tomllib.loads(edit) == expected:
                return edit
        except tomllib.TOMLDecodeError:
            pass
    return None


def save_setting(directory, key, value):
    """Set key in the settings file, making it if need be."""
    path = agent.config_file(directory)
    # As bytes, to keep its line endings
    text = path.read_bytes().decode() if path.exists() else ""
    edited = with_setting(text, key, value)
    if edited is None:
        raise agent.AgentError(
            f"Can't change {key} in {path}. "
            f"Set it to {json.dumps(value)} by hand."
        )
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    path.write_bytes(edited.encode())


def move_settings(directory, old):
    """Copy the settings from where they were to directory, if not yet there.

    The old file is left, as an older clone still reads it.
    """
    path, data = agent.config_source(directory, old)
    target = agent.config_file(directory)
    if path is None or path == target:
        return
    # Only copy what can be understood
    agent.config(directory, old)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    target.write_bytes(data)
    print(
        f"Copied your settings from {path} to {target}. "
        "The old file isn't read now, so change the new one."
    )


def set_mode(directory, mode):
    """Save mode, or keep the saved one where it's None. The mode to install."""
    saved = agent.config(directory).get("mode")
    if mode is not None and mode != saved:
        save_setting(directory, "mode", mode)
    return mode or saved or CHAIN


def set_protection(directory, protect, guide):
    """Turn workflow protection on or off, or leave it where protect is None,
    and say what there is to do on GitHub."""
    on = agent.config(directory).get("protect_workflows", False)
    if protect is not None and protect != on:
        save_setting(directory, "protect_workflows", protect)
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


def install(
    repo,
    config,
    mode=None,
    settings=None,
    protect=None,
    old_settings=None,
):
    """Install what mode has of repo into config. Returns the exit code.

    Without a mode, the saved one is kept. The settings are in the settings
    directory, and were once in old_settings.
    """
    # A worktree holds unmerged work, and its links break once it's removed
    if in_worktree(repo):
        print(
            "Not installed: run this from the main checkout, not a worktree.",
            file=sys.stderr,
        )
        return 1
    found = sources(repo)
    if not found:
        print(
            f"Not installed, nothing to install in: {repo}. "
            "Run install.py from a clone of stream.",
            file=sys.stderr,
        )
        return 1
    try:
        if settings is None:
            settings, old_settings = agent.settings_dir(), agent.config_dir()
        move_settings(settings, old_settings)
        mode = set_mode(settings, mode)
        guide = repo / "docs" / "github-app.md"
        set_protection(settings, protect, guide)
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
    parser.add_argument("--mode", choices=agent.MODES, help=MODE_HELP)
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
