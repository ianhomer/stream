"""Everything review-pr needs to start a review, in one step."""

import argparse
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

from stream import pr_data, run, step_log, worktrees

DESCRIPTION = """Print the PR data and add a worktree of the head
commit. Then print the diff, lines naming removed files, AGENTS.md and
REVIEW.md. The two guides are as on the default branch.

The diff is what changed since the last review-pr review, or the whole PR if
there's none. With --since, it's what changed since that commit, which is for a
review that isn't on the PR. If it isn't a full ID of a commit that the head
follows from, the diff is of the whole PR.

Does nothing more if the PR isn't open. Fails if Git config has a filter other
than Git LFS.

With --remove, take away what an earlier run made, given the directory that it
printed."""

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

# A commit's full ID, as nothing shorter or symbolic says which was reviewed
FULL_ID = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")

# Larger diffs are only written to a file, so the output isn't cut off
MAX_DIFF_BYTES = 15000

# Git runs a relative path in these from the worktree it's working on, which
# here would run the PR's copy of the program
SAFE_CONFIG = {"core.hooksPath": os.devnull, "core.fsmonitor": "false"}

# Added for a review's worktree. A link in the PR is checked out as a plain file
# that holds its target, so reading it stays in the worktree. A command run
# there without this would take that file for a change of type
REVIEW_CONFIG = {"core.symlinks": "false"}

# Diff drivers run programs too, and only options turn them off
DIFF = ["git", "diff", "--no-ext-diff", "--no-textconv"]

# Filters can't be turned off, as Git LFS needs them. A filter can run the PR's
# code in too many ways to refuse each. So a review starts only with none, or
# with what git lfs install writes, with or without --skip-smudge
SAFE_FILTERS = {
    "",
    "git-lfs clean -- %f",
    "git-lfs smudge -- %f",
    "git-lfs smudge --skip -- %f",
    "git-lfs filter-process",
    "git-lfs filter-process --skip",
}


def matching_config(*args):
    """What git config prints for what matches."""
    try:
        return run.output(["git", "config", *args])
    except run.CommandError as error:
        # git config exits with 1 when nothing matches
        if error.code != 1:
            raise
        return ""


def check_filters():
    """Refuse a filter that could run the PR's code."""
    found = matching_config(
        "-z", "--get-regexp", r"^filter\..*\.(clean|smudge|process)$"
    )
    for entry in found.split("\0"):
        key, _, command = entry.partition("\n")
        if command not in SAFE_FILTERS:
            raise ValueError(
                f"Not reviewing: {key} in your Git config isn't Git LFS, so it"
                f" could run the PR's code: {command}\n"
                "Take it out of your Git config to review."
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
    environment, and take the relative entries out of its PATH."""
    if "PATH" in env:
        # One is looked up from the worktree, so would find the PR's programs
        entries = env["PATH"].split(os.pathsep)
        env["PATH"] = os.pathsep.join(filter(os.path.isabs, entries))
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
        raise ValueError(
            f"not made by this script: {directory}. "
            "Pass the directory that pr-setup.py printed."
        )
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


def setup(number, since=None):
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
        show(directory, data, since)
    except BaseException:
        # Its path may not have been printed, so nobody else can remove it
        remove(directory)
        raise


def show(directory, data, since=None):
    """Add a worktree to the directory and print what a review needs."""
    head, base = data["head"], data["base"]
    default = data["defaultBranch"]
    last = since or (data["lastReview"] or {}).get("commit")
    worktree = directory / WORKTREE
    run.output(
        ["git", "worktree", "add", "-q", "--detach", str(worktree), head],
        limit=run.TRANSFER_LIMIT,
    )

    # Only what's new since the last review, unless that commit is gone or the
    # branch was rebased
    if last and FULL_ID.fullmatch(last) and is_ancestor(last, head):
        scope = f"since the last review ({last})"
        commits = [last, head]
    else:
        scope = "of the whole PR"
        commits = [f"origin/{base}...{head}"]
    diff = run.output_bytes([*DIFF, *commits])
    diff_file = directory / "pr.diff"
    diff_file.write_bytes(diff)

    print()
    print(f"== Reviewed commit: {head}")
    print(f"== Worktree: {worktree}")
    print(f"When done, remove it all with: pr-setup.py --remove {directory}")
    print()
    print(f"== Diff {scope}: {diff_file}")
    if len(diff) <= MAX_DIFF_BYTES:
        print(diff.decode("utf-8", "replace"), end="")
    else:
        count = diff.count(b"\n")
        print(f"Too big to print ({count} lines). Read the file.")

    print()
    print("== Lines naming a file the PR removes or renames")
    print("\n".join(removed_name_lines(worktree, base, head)))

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
        step_log.record("review-setup", status, number, branch="", level="info")


def main(argv):
    parser = argparse.ArgumentParser(
        prog="pr-setup.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("pr", nargs="?", type=pr_data.pr_number)
    what.add_argument("--remove", type=Path, metavar="directory")
    parser.add_argument("--since", metavar="commit")
    args = parser.parse_args(argv)
    try:
        set_safe_config(os.environ, REVIEW_CONFIG)
        if args.remove:
            remove(args.remove)
        else:
            setup(args.pr, args.since)
    except (run.CommandError, pr_data.TooMuch, ValueError) as error:
        print(error, file=sys.stderr)
        log_setup(args.pr, "failed")
        return 1
    log_setup(args.pr, "done")
    return 0
