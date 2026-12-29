"""Where the worktrees of a repository go."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from stream import run

DESCRIPTION = """Print the folder for this repository's worktrees, once it's
known to be writable. It's named after the main checkout, in the folder that
STREAM_WORKTREES_DIR names, or in ~/.worktrees if that's unset or empty."""

# A harness sets this to a folder that its sandbox can write to. An instruction
# in its own guidance would compete with the skills, and scripts wouldn't see it.
VARIABLE = "STREAM_WORKTREES_DIR"


def folder():
    """Where this repository's worktrees go, which may not exist yet."""
    value = os.environ.get(VARIABLE)
    base = Path(value) if value else Path.home() / ".worktrees"
    if not base.is_absolute():
        raise ValueError(
            f"{VARIABLE} isn't an absolute path: {value}. "
            "Set it to an absolute path, or unset it."
        )
    listed = run.output(["git", "worktree", "list", "--porcelain"])
    # The first one listed is the main checkout
    main_checkout = Path(listed.splitlines()[0].removeprefix("worktree "))
    return base / main_checkout.name


def prepare():
    """Make the folder, and check that a file can be written in it. A sandbox
    can refuse what the permissions of a folder allow, so try it.

    There's no fallback to another folder, as that would hide a wrong setting.
    Nor is there a check of the main checkout's .git, which a sandbox also has to
    let us write to."""
    path = folder()
    try:
        path.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=path):
            pass
    except OSError as error:
        raise ValueError(
            f"can't write to the worktree folder {path}: {error.strerror}. "
            f"Set {VARIABLE} to a folder that can be written to."
        ) from error
    return path


def main(argv):
    parser = argparse.ArgumentParser(
        prog="worktrees.py", description=DESCRIPTION
    )
    parser.parse_args(argv)
    try:
        print(prepare())
    except (run.CommandError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0
