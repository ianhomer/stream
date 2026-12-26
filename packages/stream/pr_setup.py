"""Everything review-pr needs to start a review, in one step."""

import argparse
import io
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

from stream import pr_data, run

DESCRIPTION = """Print the PR data, add a worktree of the head commit and print
the diff, mechanical checks and REVIEW.md. The diff is what changed since the
last review-pr review, or the whole PR if there is none. Does nothing more if
the PR isn't open. With --remove, take away what an earlier run made, given the
directory that it printed."""

# What the directories that this makes are called
# No implementation worktree starts with pr-, so these can't be mistaken
PREFIX = "pr-"
SUFFIX = "-review"

# The worktree in each of those directories, beside the diff
WORKTREE = "wt-review"

# Seconds before a review directory counts as left behind
STALE_AFTER = 24 * 60 * 60

# Seconds for the lint script, which only compiles files
CHECK_LIMIT = 120

# Larger diffs are only written to a file, so the output isn't cut off
MAX_DIFF_BYTES = 15000

# Git runs a relative path in these from the worktree it is working on, which
# here would run the PR's copy of the program
SAFE_CONFIG = {"core.hooksPath": os.devnull, "core.fsmonitor": "false"}

# Diff drivers run programs too, and only options turn them off
DIFF = ["git", "diff", "--no-ext-diff", "--no-textconv"]


def config_hooks():
    """The names of the hooks that Git config defines. core.hooksPath doesn't
    turn these off."""
    try:
        keys = run.output(
            ["git", "config", "--name-only", "--get-regexp"]
            + [r"^hook\..*\.command$"]
        ).splitlines()
    except run.CommandError as error:
        # git config exits with 1 when nothing matches
        if error.code != 1:
            raise
        return []
    names = {k.removeprefix("hook.").removesuffix(".command") for k in keys}
    return sorted(names)


def set_safe_config(env):
    """Give SAFE_CONFIG to every git command started with this environment."""
    config = dict(SAFE_CONFIG)
    for name in config_hooks():
        config[f"hook.{name}.enabled"] = "false"
    count = int(env.get("GIT_CONFIG_COUNT") or 0)
    for number, (key, value) in enumerate(config.items(), count):
        env[f"GIT_CONFIG_KEY_{number}"] = key
        env[f"GIT_CONFIG_VALUE_{number}"] = value
    env["GIT_CONFIG_COUNT"] = str(count + len(config))


def cut(lines, limit):
    """At most limit lines, keeping the last, which holds the result."""
    if len(lines) <= limit:
        return lines
    more = len(lines) - limit - 1
    note = [f"... {more} more lines cut"] if more else []
    return lines[:limit] + note + lines[-1:]


def on_branch(branch, path):
    try:
        run.output(["git", "cat-file", "-e", f"origin/{branch}:{path}"])
    except run.CommandError:
        return False
    return True


def lint_command(into, default):
    """The command for the lint script as on the default branch, or None.

    Never the PR's copy, as this runs outside review. Only the checks that run
    none of the PR's code or config.
    """
    if on_branch(default, "test/scripts/lint.py"):
        paths = ["test/scripts/lint.py"]
        if on_branch(default, "packages"):
            paths.append("packages")
        archive = run.output_bytes(
            ["git", "archive", f"origin/{default}", *paths]
        )
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(into)
        script = into / "test" / "scripts" / "lint.py"
        return [sys.executable, "-I", str(script), "syntax"]
    if on_branch(default, "test/scripts/lint.sh"):
        script = into / "lint.sh"
        script.write_bytes(
            run.output_bytes(
                ["git", "show", f"origin/{default}:test/scripts/lint.sh"]
            )
        )
        return ["bash", str(script), "shell"]
    return None


def script_checks(worktree, into, default):
    """The output of the lint script on the worktree."""
    command = lint_command(into, default)
    if command is None:
        return [f"Not run: origin/{default} has no lint script in test/scripts"]
    try:
        done = subprocess.run(
            command,
            cwd=worktree,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=CHECK_LIMIT,
        )
    except subprocess.TimeoutExpired:
        return [f"Not finished: stopped after {CHECK_LIMIT}s"]
    return cut(done.stdout.decode("utf-8", "replace").splitlines(), 40)


def removed_name_lines(worktree, base, head):
    """Lines naming a file that the PR removes or renames."""
    changes = run.output(
        [*DIFF, "--name-status", "--diff-filter=DR"]
        + [f"origin/{base}...{head}"]
    )
    lines = []
    for change in changes.splitlines():
        name = change.split("\t")[1].rsplit("/", 1)[-1]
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


def review_root():
    """Where review directories go: beside the implementation's worktrees."""
    listed = run.output(["git", "worktree", "list", "--porcelain"])
    # The first one listed is the main checkout
    main_checkout = Path(listed.splitlines()[0].removeprefix("worktree "))
    return Path.home() / ".worktrees" / main_checkout.name


def remove(directory):
    """Remove a directory that setup made, and its worktree."""
    directory = directory.resolve()
    made_here = review_root().resolve()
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


def setup(number):
    data = pr_data.fetch(number, only_new=True)
    if data["state"] != "OPEN":
        state = data["state"]
        print(f"PR {number} is {state}, not OPEN. Nothing to review.")
        return

    print("== PR data")
    print(pr_data.dumps(data))

    head, base = data["head"], data["base"]
    default = data["defaultBranch"]
    run.repeatable(
        ["git", "fetch", "-q", "origin", base, default, f"pull/{number}/head"],
        limit=run.TRANSFER_LIMIT,
    )
    root = review_root()
    root.mkdir(parents=True, exist_ok=True)
    remove_stale(root)
    prefix = f"{PREFIX}{number}-"
    directory = Path(tempfile.mkdtemp(prefix=prefix, suffix=SUFFIX, dir=root))
    try:
        show(directory, data)
    except BaseException:
        # Its path may not have been printed, so nobody else can remove it
        remove(directory)
        raise


def show(directory, data):
    """Add a worktree to the directory and print what a review needs."""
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
    print("== Script checks")
    with tempfile.TemporaryDirectory() as lint_dir:
        print("\n".join(script_checks(worktree, Path(lint_dir), default)))

    print()
    print("== Lines naming a file the PR removes or renames")
    print("\n".join(removed_name_lines(worktree, base, head)))

    print()
    print(f"== REVIEW.md on origin/{default}")
    if on_branch(default, "REVIEW.md"):
        print(run.output(["git", "show", f"origin/{default}:REVIEW.md"]))
    else:
        print("none")


def main(argv):
    parser = argparse.ArgumentParser(
        prog="pr-setup.py", description=DESCRIPTION
    )
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("pr", nargs="?", type=pr_data.pr_number)
    what.add_argument("--remove", type=Path, metavar="directory")
    args = parser.parse_args(argv)
    try:
        set_safe_config(os.environ)
        if args.remove:
            remove(args.remove)
        else:
            setup(args.pr)
    except (run.CommandError, pr_data.TooMuch, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0
