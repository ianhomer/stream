"""The git commands that a reviewer runs in the worktree of a PR.

Config can name a program by a relative path. Git would then run the PR's copy
of it from the worktree.
"""

import os
import sys

from stream import pr_setup, run

USAGE = """usage: pr-git.py <worktree> diff|grep|log|show [arguments]

Run a read-only git command in a PR's worktree, with hooks, the file system
monitor, diff drivers and signature checks turned off."""

# What each command needs so that config can't have it run a program
COMMANDS = {
    "diff": ["--no-ext-diff", "--no-textconv"],
    "grep": ["--no-textconv"],
    "log": ["--no-ext-diff", "--no-textconv", "--no-show-signature"],
    "show": ["--no-ext-diff", "--no-textconv", "--no-show-signature"],
}

# Options that would turn one of those back on, run another program, such as a
# merge driver, or write a file
FORBIDDEN = (
    "--diff-merges",
    "--ext-diff",
    "--open-files-in-pager",
    "--output",
    "--remerge-diff",
    "--show-signature",
    "--textconv",
)

# A format can check signatures in too many ways to refuse each, so there's no
# program to check them with. log.diffMerges can ask for a merge driver
CONFIG = {
    **pr_setup.REVIEW_CONFIG,
    "gpg.program": os.devnull,
    "gpg.openpgp.program": os.devnull,
    "gpg.ssh.program": os.devnull,
    "gpg.x509.program": os.devnull,
    "log.diffMerges": "separate",
}


class Refused(Exception):
    pass


def check(command, arguments):
    if command not in COMMANDS:
        raise Refused(
            f"not a command this runs: {command}. Use diff, grep, log or show."
        )
    # Those after -- too, as it can be the pattern that grep's -e takes
    for argument in arguments:
        # A pattern attached to grep's -e is nothing else
        if command == "grep" and argument.startswith("-e"):
            continue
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
        if forbidden or pager:
            hint = ". To search for it, use -e<text>"
            raise Refused(
                f"not allowed, as it can do more than read: {argument}"
                + (hint if command == "grep" else "")
            )


def main(argv):
    if len(argv) < 2:
        print(USAGE, file=sys.stderr)
        return 2
    worktree, command, *arguments = argv
    environment = dict(os.environ)
    try:
        check(command, arguments)
        pr_setup.set_safe_config(environment, CONFIG)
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
        # 1 is grep finding nothing, or diff --exit-code finding a difference
        if error.code != 1:
            print(error, file=sys.stderr)
        # Such as diff --check, which exits with 2 and lists what it found
        sys.stdout.buffer.write(error.output)
        return error.code
    sys.stdout.buffer.write(found)
    return 0
