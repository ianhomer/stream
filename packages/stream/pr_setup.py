"""Everything review-pr needs to start a review, in one step."""

import argparse
import os
import re
import shlex
import shutil
import sys
import tempfile
import time
from pathlib import Path

from stream import pr_actions, pr_data, run, step_log, worktrees

DESCRIPTION = """Print the PR data, add a worktree of the head commit and print
the diff, lines naming removed files, and AGENTS.md and REVIEW.md as on the
default branch. The diff is what changed since the last review-pr review, or
the whole PR if there is none. With --underway, also mark the head commit as
under review. Does nothing more if the PR isn't open, and fails if a filter in
Git config could run the PR's code. With --remove, take
away what an earlier run made, given the directory that it printed."""

# What the directories that this makes are called
# No implementation worktree starts with pr-, so these can't be mistaken
PREFIX = "pr-"
SUFFIX = "-review"

# The worktree in each of those directories, beside the diff
WORKTREE = "wt-review"

# Seconds before a review directory counts as left behind
STALE_AFTER = 24 * 60 * 60

# Printed as on the default branch, so that a PR can't change its own rules
GUIDES = ("AGENTS.md", "REVIEW.md")

# Larger diffs are only written to a file, so the output isn't cut off
MAX_DIFF_BYTES = 15000

# Git runs a relative path in these from the worktree it is working on, which
# here would run the PR's copy of the program
SAFE_CONFIG = {"core.hooksPath": os.devnull, "core.fsmonitor": "false"}

# Diff drivers run programs too, and only options turn them off
DIFF = ["git", "diff", "--no-ext-diff", "--no-textconv"]

# Filters can't be turned off, as Git LFS needs them, so a review doesn't start
# if one names a relative path. These begin a path that isn't relative
NOT_RELATIVE = ("/", "~/", "$HOME/", "${HOME}/")

# Programs that run a script or module named by their first argument
INTERPRETERS = re.compile(
    r"(ba|da|fi|k|z)?sh|(lua|node|perl|php|python|ruby)[\d.]*|source|\."
)

# Programs that run what the files of the folder they are in tell them to
RUNNERS = {"bundle", "make", "npm", "npx", "pnpm", "poetry", "uv", "yarn"}


def matching_config(*args):
    """What git config prints for what matches."""
    try:
        return run.output(["git", "config", *args])
    except run.CommandError as error:
        # git config exits with 1 when nothing matches
        if error.code != 1:
            raise
        return ""


def may_be_relative(command):
    """Whether a filter command may name a program or script by a relative
    path, or runs what the folder says. Errs towards yes."""
    if "`" in command or "$(" in command:
        return True
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        words = list(lexer)
    except ValueError:
        return True
    for number, word in enumerate(words):
        value = word.rpartition("=")[2]
        if "/" in value or "$" in value:
            if not value.startswith(NOT_RELATIVE):
                return True
        program = word.rsplit("/", 1)[-1]
        if program in RUNNERS:
            return True
        if INTERPRETERS.fullmatch(program):
            rest = words[number + 1 :]
            script = next((w for w in rest if not w.startswith("-")), None)
            if script and not script.startswith(NOT_RELATIVE):
                return True
    return False


def check_filters():
    """Refuse a filter that could run the PR's copy of a program."""
    found = matching_config(
        "-z", "--get-regexp", r"^filter\..*\.(clean|smudge|process)$"
    )
    for entry in found.split("\0"):
        key, _, command = entry.partition("\n")
        if may_be_relative(command):
            raise ValueError(
                f"Not reviewing: {key} in your Git config could run the PR's"
                f" code: {command}\n"
                "Name the program on PATH, or it and its scripts by absolute"
                " paths."
            )


def config_hooks():
    """The names of the hooks that Git config defines. core.hooksPath doesn't
    turn these off."""
    keys = matching_config(
        "--name-only", "--get-regexp", r"^hook\..*\.command$"
    ).splitlines()
    names = {k.removeprefix("hook.").removesuffix(".command") for k in keys}
    return sorted(names)


def set_safe_config(env, more=()):
    """Give SAFE_CONFIG, and more, to every git command started with this
    environment."""
    config = {**SAFE_CONFIG, **dict(more)}
    for name in config_hooks():
        config[f"hook.{name}.enabled"] = "false"
    count = int(env.get("GIT_CONFIG_COUNT") or 0)
    for number, (key, value) in enumerate(config.items(), count):
        env[f"GIT_CONFIG_KEY_{number}"] = key
        env[f"GIT_CONFIG_VALUE_{number}"] = value
    env["GIT_CONFIG_COUNT"] = str(count + len(config))


def on_branch(branch, path):
    try:
        run.output(["git", "cat-file", "-e", f"origin/{branch}:{path}"])
    except run.CommandError:
        return False
    return True


def removed_name_lines(worktree, base, head):
    """Lines naming a file that the PR removes or renames."""
    # -z, as Git otherwise quotes and escapes unusual names
    changes = run.output(
        [*DIFF, "--name-status", "-z", "--diff-filter=DR"]
        + [f"origin/{base}...{head}"]
    )
    fields = iter(changes.split("\0"))
    lines = []
    for status in filter(None, fields):
        name = next(fields).rsplit("/", 1)[-1]
        if status.startswith("R"):
            next(fields)  # the new path
        try:
            found = run.output(
                ["git", "-C", str(worktree), "grep", "-nIF", "-e", name]
                + ["--", ".", ":!*pnpm-lock.yaml", ":!*package-lock.json"]
            ).splitlines()
        except run.CommandError as error:
            # git grep exits with 1 when nothing matches
            if error.code != 1:
                raise
            found = []
        lines += found[:5]
        if len(found) > 5:
            lines.append(f"... {len(found) - 5} more lines name {name}")
    lines = [line[:200] for line in lines]
    if not lines:
        return ["none"]
    if len(lines) > 60:
        note = "... list cut: search for the other names with git grep"
        return lines[:60] + [note]
    return lines


def is_ancestor(commit, head):
    try:
        run.output(["git", "merge-base", "--is-ancestor", commit, head])
    except run.CommandError:
        return False
    return True


def remove(directory):
    """Remove a directory that setup made, and its worktree."""
    directory = directory.resolve()
    made_here = worktrees.folder().resolve()
    name = directory.name
    ours = name.startswith(PREFIX) and name.endswith(SUFFIX)
    # A branch's name can look like ours, but only a worktree has .git in it
    worktree_itself = (directory / ".git").exists()
    if directory.parent != made_here or not ours or worktree_itself:
        raise ValueError(f"not made by this script: {directory}")
    worktree = directory / WORKTREE
    if worktree.exists():
        run.output(
            ["git", "worktree", "remove", "--force", str(worktree)],
            limit=run.TRANSFER_LIMIT,
        )
    if directory.exists():
        shutil.rmtree(directory)


def remove_stale(root):
    """Remove what interrupted reviews left behind."""
    for directory in root.glob(f"{PREFIX}*{SUFFIX}"):
        try:
            if time.time() - directory.stat().st_mtime > STALE_AFTER:
                remove(directory)
        except (run.CommandError, OSError, ValueError) as error:
            # A leftover is no reason to stop this review
            print(f"Not removed: {directory}: {error}", file=sys.stderr)


def setup(number, underway=False):
    data = pr_data.fetch(number, only_new=True)
    if data["state"] != "OPEN":
        state = data["state"]
        print(f"PR {number} is {state}, not OPEN. Nothing to review.")
        return

    check_filters()
    print("== PR data")
    print(pr_data.dumps(data))

    head, base = data["head"], data["base"]
    default = data["defaultBranch"]
    run.repeatable(
        ["git", "fetch", "-q", "origin", base, default, f"pull/{number}/head"],
        limit=run.TRANSFER_LIMIT,
    )
    root = worktrees.prepare()
    remove_stale(root)
    prefix = f"{PREFIX}{number}-"
    directory = Path(tempfile.mkdtemp(prefix=prefix, suffix=SUFFIX, dir=root))
    try:
        show(directory, data, number if underway else None)
    except BaseException:
        # Its path may not have been printed, so nobody else can remove it
        remove(directory)
        raise


def show(directory, data, underway=None):
    """Add a worktree to the directory and print what a review needs. underway
    is the number of a PR to mark as under review."""
    head, base = data["head"], data["base"]
    default = data["defaultBranch"]
    last = (data["lastReview"] or {}).get("commit")
    worktree = directory / WORKTREE
    run.output(
        ["git", "worktree", "add", "-q", "--detach", str(worktree), head],
        limit=run.TRANSFER_LIMIT,
    )

    # Only what is new since the last review, unless that commit is gone or the
    # branch was rebased
    if last and is_ancestor(last, head):
        since = f"since the last review ({last})"
        commits = [last, head]
    else:
        since = "of the whole PR"
        commits = [f"origin/{base}...{head}"]
    diff = run.output_bytes([*DIFF, *commits])
    diff_file = directory / "pr.diff"
    diff_file.write_bytes(diff)

    print()
    print(f"== Reviewed commit: {head}")
    print(f"== Worktree: {worktree}")
    print(f"When done, remove it all with: pr-setup.py --remove {directory}")
    print()
    print(f"== Diff {since}: {diff_file}")
    if len(diff) <= MAX_DIFF_BYTES:
        print(diff.decode("utf-8", "replace"), end="")
    else:
        count = diff.count(b"\n")
        print(f"Too big to print ({count} lines). Read the file.")

    print()
    print("== Lines naming a file the PR removes or renames")
    print("\n".join(removed_name_lines(worktree, base, head)))

    # Before the guides, which end the output. A failure is printed, and
    # doesn't stop the review
    if underway is not None:
        print()
        pr_actions.main(["underway", head, "--pr", str(underway)])

    for guide in GUIDES:
        print()
        print(f"== {guide} on origin/{default}")
        if on_branch(default, guide):
            print(run.output(["git", "show", f"origin/{default}:{guide}"]))
        else:
            print("none")


def log_setup(number, status):
    """Log a setup. Removing one isn't a step of its own."""
    if number is not None:
        step_log.record("review-setup", status, number, branch="")


def main(argv):
    parser = argparse.ArgumentParser(
        prog="pr-setup.py", description=DESCRIPTION
    )
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("pr", nargs="?", type=pr_data.pr_number)
    what.add_argument("--remove", type=Path, metavar="directory")
    parser.add_argument(
        "--underway",
        action="store_true",
        help="mark the head commit of an open PR as under review",
    )
    args = parser.parse_args(argv)
    try:
        set_safe_config(os.environ)
        if args.remove:
            remove(args.remove)
        else:
            setup(args.pr, args.underway)
    except (run.CommandError, pr_data.TooMuch, ValueError) as error:
        print(error, file=sys.stderr)
        log_setup(args.pr, "failed")
        return 1
    log_setup(args.pr, "done")
    return 0
