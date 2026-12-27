"""The work left unfinished in a repository, in its checkout and on GitHub."""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from stream import run, status

DESCRIPTION = """Print the unfinished work in the current directory's
repository: uncommitted changes, commits that haven't merged, stashes and open
PRs. It fetches from origin, and changes nothing else."""

# Neither a hook nor a file system monitor runs, as either could run code from
# the checkout
GIT = ["git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false"]

# The worktrees of reviews, which hold nobody's work
REVIEW = re.compile(r"pr-\d+-review")

# The most PRs to look through for one that a branch was merged by
PR_LIMIT = 1000
PR_FIELDS = "number,state,headRefName,headRefOid,isCrossRepository"


def git(*args, cwd=None):
    return run.output([*GIT, *args], cwd=cwd)


def succeeds(*args):
    """Whether a git command that answers with its exit status says yes."""
    try:
        git(*args)
    except run.CommandError:
        return False
    return True


def contains(commit, tip):
    """Whether commit has tip in it. False too if commit isn't here."""
    return succeeds("merge-base", "--is-ancestor", tip, commit)


def commits(rev_range):
    return int(git("rev-list", "--count", rev_range))


def plural(number, thing):
    return f"{number} {thing}{'' if number == 1 else 's'}"


def worktrees():
    """Each worktree's path, commit and branch, which is None if detached."""
    found = []
    for block in git("worktree", "list", "--porcelain").split("\n\n"):
        fields = dict(
            line.partition(" ")[::2] for line in block.splitlines() if line
        )
        if "HEAD" not in fields or "prunable" in fields:
            continue
        branch = fields.get("branch")
        if branch:
            branch = branch.removeprefix("refs/heads/")
        found.append((fields["worktree"], fields["HEAD"], branch))
    return found


def uncommitted(trees):
    """A line for each worktree with changes that aren't committed."""
    lines = []
    for path, head, branch in trees:
        if REVIEW.fullmatch(Path(path).name):
            continue
        changed = git("status", "--porcelain", cwd=path).splitlines()
        where = status.printable(f"{path} ({branch or 'detached'})")
        if changed:
            lines.append(f"{where}: {plural(len(changed), 'file')}")
        # Commits on no branch are lost if the worktree goes
        if not branch and not git(
            "for-each-ref", "--count=1", "--contains", head
        ):
            lines.append(f"{where}: commits on no branch")
    return lines


def verdict(tip, pulls):
    """Why a branch with commits of its own is unfinished, or None."""
    for pull in pulls:
        if pull["state"] == "OPEN":
            if contains(pull["headRefOid"], tip):
                # It is listed with the open PRs
                return None
            return f"has commits that open PR #{pull['number']} doesn't"
    for pull in pulls:
        if tip == pull["headRefOid"] or contains(pull["headRefOid"], tip):
            # Merged, or closed by someone who chose to drop it
            return None
    if pulls:
        latest = max(pulls, key=lambda pull: pull["number"])
        return (
            f"has commits that PR #{latest['number']} "
            f"({latest['state'].lower()}) didn't"
        )
    return "no PR"


def branches(default, pulls):
    """A line for each branch with work that has no PR to finish it."""
    base = f"refs/remotes/origin/{default}"
    listed = git(
        "for-each-ref",
        "--format=%(refname:short) %(objectname) %(upstream:short)",
        "refs/heads",
    )
    lines = []
    for line in listed.splitlines():
        name, tip, *upstream = line.split(" ")
        ahead = commits(f"{base}..{tip}")
        if not ahead:
            continue
        if name == default:
            why = f"not on origin/{default}"
        else:
            own = [p for p in pulls if p["headRefName"] == name]
            why = verdict(tip, own)
        if not why:
            continue
        remote = f"refs/remotes/origin/{name}"
        if not succeeds("rev-parse", "--verify", "--quiet", remote):
            pushed = "not on origin"
        elif contains(remote, tip):
            pushed = "pushed"
        else:
            pushed = "not all pushed"
        lines.append(
            f"{status.printable(name)}: "
            f"{plural(ahead, 'commit')}; {why}; {pushed}"
        )
    return lines


def pull_requests():
    """Every PR of a branch in this repository, newest first."""
    return json.loads(
        run.repeatable(
            ["gh", "pr", "list", "--state", "all", "--limit", str(PR_LIMIT)]
            + ["--json", PR_FIELDS],
            limit=run.TRANSFER_LIMIT,
        )
    )


def section(title, lines):
    return ["", f"{title}:", *([f"- {x}" for x in lines] or ["- nothing"])]


def report():
    """The lines to print."""
    git(
        "fetch",
        "--quiet",
        "--prune",
        "--no-recurse-submodules",
        "origin",
    )
    name, open_pulls = status.fetch()
    default = run.repeatable(
        ["gh", "repo", "view", "--json", "defaultBranchRef"]
        + ["-q", ".defaultBranchRef.name"]
    )
    pulls = pull_requests()
    # A fork's branch can share the name of one here
    own = [p for p in pulls if not p["isCrossRepository"]]
    stashes = git("stash", "list", "--format=%gd: %gs").splitlines()

    lines = [f"Unfinished work in {name}"]
    lines += section("Uncommitted", uncommitted(worktrees()))
    lines += section("Branches", branches(default, own))
    lines += section("Stashes", [status.printable(x) for x in stashes])
    if len(pulls) >= PR_LIMIT:
        lines += [
            "",
            f"Only the newest {PR_LIMIT} PRs were looked at, so a branch with "
            "an older one shows as having none.",
        ]
    lines.append("")
    return lines + status.report(name, open_pulls, datetime.now(timezone.utc))


def main(argv):
    parser = argparse.ArgumentParser(
        prog="unfinished.py", description=DESCRIPTION
    )
    parser.parse_args(argv)
    try:
        print("\n".join(report()))
    except run.CommandError as error:
        print(error, file=sys.stderr)
        return 2
    return 0
