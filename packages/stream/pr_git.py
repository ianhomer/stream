"""The git commands that a reviewer runs in the worktree of a PR.

Git can run a program that config names by a relative path, from the worktree it
is working on, which here would run the PR's copy of it.
"""

import os
import sys

from stream import pr_setup, run

USAGE = """usage: pr-git.py <worktree> diff|grep|log|show [arguments]

Run a git command that only reads in the worktree of a PR, with hooks, the file
system monitor, diff drivers and signature checks turned off."""

# What each command needs so that config can't have it run a program
COMMANDS = {
    "diff": ["--no-ext-diff", "--no-textconv"],
    "grep": ["--no-textconv"],
    "log": ["--no-ext-diff", "--no-textconv", "--no-show-signature"],
    "show": ["--no-ext-diff", "--no-textconv", "--no-show-signature"],
}

# Options that would turn one of those back on, or run another program
FORBIDDEN = (
    "--ext-diff",
    "--textconv",
    "--show-signature",
    "--open-files-in-pager",
)


class Refused(Exception):
    pass


def check(command, arguments):
    if command not in COMMANDS:
        raise Refused(f"not a command this runs: {command}")
    for argument in arguments:
        if argument == "--":
            return
        name = argument.split("=")[0]
        # Git takes the start of a long option for all of it. --text is its own
        forbidden = (
            len(name) > 2
            and name != "--text"
            and any(option.startswith(name) for option in FORBIDDEN)
        )
        # grep's -O opens files in a program, and can follow other letters
        pager = (
            command == "grep"
            and not argument.startswith("--")
            and argument.startswith("-")
            and "O" in argument
        )
        # %G in a format checks signatures, with the program that config names
        if forbidden or pager or "%G" in argument:
            raise Refused(f"can run a program, so not allowed: {argument}")


def main(argv):
    if len(argv) < 2:
        print(USAGE, file=sys.stderr)
        return 2
    worktree, command, *arguments = argv
    environment = dict(os.environ)
    try:
        check(command, arguments)
        pr_setup.set_safe_config(environment)
        found = run.output_bytes(
            ["git", "-C", worktree, "--no-pager", command]
            + COMMANDS[command]
            + arguments,
            env=environment,
        )
    except Refused as error:
        print(error, file=sys.stderr)
        return 2
    except run.CommandError as error:
        # git grep exits with 1, and prints nothing, when nothing matches
        if command != "grep" or error.code != 1:
            print(error, file=sys.stderr)
        return error.code
    sys.stdout.buffer.write(found)
    return 0
