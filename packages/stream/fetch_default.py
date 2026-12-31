"""Fetch origin's default branch, for a check to judge."""

import argparse
import os
import sys

from stream import pr_setup, run, status

DESCRIPTION = """Fetch the default branch of origin for the current
directory's repository, so that a check judges the latest of it. It updates only
that branch's remote-tracking ref, and adds the Git objects behind it. Prints
the ref to judge. Exits 2 if it couldn't fetch."""

# Settings that would have a fetch write more than the one ref, where no option
# turns them off
CONFIG = {
    "fetch.bundleURI": "",
    "remote.origin.followRemoteHEAD": "never",
}

# What the default branch is taken to be where nothing records it
USUAL_NAMES = ("main", "master")

# What a fetch would otherwise write or run, whatever the config says
OPTIONS = (
    "--quiet",
    "--no-tags",
    "--no-prune",
    "--no-prune-tags",
    "--no-write-fetch-head",
    "--no-recurse-submodules",
    "--no-auto-maintenance",
    "--no-write-commit-graph",
    # Ignore the configured refspecs, which can write local branches
    "--refmap=",
)


def safe_env():
    """The environment for git, with no hook or file system monitor, as either
    could run code from the checkout."""
    env = dict(os.environ)
    pr_setup.set_safe_config(env, CONFIG)
    return env


def default_on_origin(env):
    """The name of origin's default branch, as origin has it now."""
    listed = run.repeatable(
        ["git", "ls-remote", "--symref", "origin", "HEAD"], env=env
    )
    for line in listed.splitlines():
        target, _, name = line.partition("\t")
        if name == "HEAD" and target.startswith("ref: refs/heads/"):
            return target.removeprefix("ref: refs/heads/")
    raise run.CommandError(["git"], 1, "origin doesn't name a default branch")


def default_here(env):
    """The name of origin's default branch, as far as this repository tells,
    or None. Without a record of it, as where the remote wasn't cloned, it's
    main or master if only one of them was fetched."""
    try:
        ref = run.output(
            ["git", "symbolic-ref", "refs/remotes/origin/HEAD"], env=env
        )
    except run.CommandError:
        found = [name for name in USUAL_NAMES if commit_of(name, env)]
        return found[0] if len(found) == 1 else None
    return ref.removeprefix("refs/remotes/origin/")


def commit_of(name, env):
    """The commit that origin's branch was at when last fetched, or None."""
    ref = f"refs/remotes/origin/{name}^{{commit}}"
    try:
        return run.output(["git", "rev-parse", "--verify", ref], env=env)
    except run.CommandError:
        return None


def fetch(name, env):
    refspec = f"+refs/heads/{name}:refs/remotes/origin/{name}"
    run.repeatable(
        ["git", "fetch", *OPTIONS, "origin", refspec],
        env=env,
        limit=run.TRANSFER_LIMIT,
    )


def report():
    """Fetch, and give the lines to print and whether it fetched."""
    env = safe_env()
    name = None
    try:
        name = default_on_origin(env)
        fetch(name, env)
        failed = None
    except run.CommandError as error:
        failed = str(error)
        name = name or default_here(env)
    commit = name and commit_of(name, env)
    ref = status.printable(f"origin/{name}")
    if not failed:
        return [f"Fetched. Judge {ref}, at {commit}."], True
    lines = [f"Not fetched: {failed}"]
    if commit:
        lines.append(
            f"Judge {ref}, at {commit}, as last fetched. Say that it may be "
            "out of date."
        )
    else:
        lines.append(
            "Found no default branch of origin to judge here. Judge the "
            "checkout, and say that it may be out of date."
        )
    return lines, False


def main(argv):
    parser = argparse.ArgumentParser(
        prog="fetch-default.py", description=DESCRIPTION
    )
    parser.parse_args(argv)
    try:
        lines, fetched = report()
    except run.CommandError as error:
        print(error, file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0 if fetched else 2
