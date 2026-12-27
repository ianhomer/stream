"""The work left unfinished in a repository, in its checkout and on GitHub."""

import argparse
import functools
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from stream import pr_setup, run, status

DESCRIPTION = """Print the unfinished work in the current directory's
repository: uncommitted changes, commits that haven't merged, stashes and open
PRs. It changes nothing, so it reads origin as last fetched."""

# The most PRs to look through for one that a branch was merged by
PR_LIMIT = 1000
PR_FIELDS = "number,state,headRefName,headRefOid,isCrossRepository"


@functools.cache
def safe_env():
    """The environment for git. Kept for a whole report, as finding the hooks
    to turn off starts a process."""
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
    pr_setup.set_safe_config(env)
    return env


def git(*args, cwd=None, limit=run.LIMIT):
    """Run git with no hook or file system monitor, as either could run code
    from the checkout, and fetch nothing that a partial clone lacks."""
    return run.output(["git", *args], cwd=cwd, env=safe_env(), limit=limit)


def succeeds(*args):
    """Whether a git command that answers with its exit status says yes."""
    try:
        git(*args)
    except run.CommandError:
        return False
    return True


def contains(commit, tip):
    """Whether commit has tip in it, as it does if they are the same. False if
    they differ and either isn't here."""
    return commit == tip or succeeds("merge-base", "--is-ancestor", tip, commit)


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


def of_a_review(path):
    """Whether a worktree is one that a review made, which holds no work."""
    path = Path(path)
    parent = path.parent.name
    return (
        path.name == pr_setup.WORKTREE
        and parent.startswith(pr_setup.PREFIX)
        and parent.endswith(pr_setup.SUFFIX)
    )


def uncommitted(trees):
    """A line for each worktree with changes that aren't committed."""
    lines = []
    for path, head, branch in trees:
        if of_a_review(path):
            continue
        where = status.printable(f"{path} ({branch or 'detached'})")
        # Git doesn't mark a locked worktree as prunable when its folder is
        # gone, such as one on an unplugged drive
        if not os.path.isdir(path):
            lines.append(f"{where}: folder missing")
        else:
            # Without a lock, as another session may be using the worktree
            changed = git(
                "--no-optional-locks",
                "status",
                "--porcelain",
                "--untracked-files=normal",
                cwd=path,
            ).splitlines()
            if changed:
                lines.append(f"{where}: {plural(len(changed), 'file')}")
        # Commits on no branch are lost if the worktree goes
        if not branch and not git(
            "for-each-ref", "--count=1", "--contains", head
        ):
            lines.append(f"{where}: commits on no branch")
    return lines


def have(pull):
    """Whether the head of a PR is here."""
    return succeeds("cat-file", "-e", f"{pull['headRefOid']}^{{commit}}")


def verdict(tip, pulls):
    """Why a branch with commits of its own is unfinished, or None."""
    if any(tip == pull["headRefOid"] for pull in pulls):
        return None
    unknown = None
    for pull in sorted(pulls, key=lambda p: p["state"] != "OPEN"):
        if not have(pull):
            unknown = pull
        elif contains(pull["headRefOid"], tip):
            # On an open PR, merged, or closed by someone who chose to drop it
            return None
        elif pull["state"] == "OPEN":
            return f"has commits that open PR #{pull['number']} doesn't"
    if unknown:
        return f"can't tell whether PR #{unknown['number']} has its commits"
    if pulls:
        latest = max(pulls, key=lambda pull: pull["number"])
        return (
            f"has commits that PR #{latest['number']} "
            f"({latest['state'].lower()}) didn't"
        )
    return "no PR"


def refs(prefix):
    """The name, commit and upstream of each ref under a prefix."""
    listed = git(
        "for-each-ref",
        "--format=%(refname) %(objectname) %(upstream)",
        prefix,
    )
    for line in listed.splitlines():
        ref, tip, upstream = line.split(" ")
        yield ref.removeprefix(prefix), tip, upstream


def branches(default, pulls):
    """A line for each branch, here or on origin, with work that has no PR to
    finish it."""
    origin = "refs/remotes/origin/"
    base = origin + default
    remote = {name: tip for name, tip, _ in refs(origin)}
    remote.pop("HEAD", None)
    lines = []
    # Those on origin that a local branch has all of
    covered = {default}

    def add(shown, tip, names, pushed=None):
        ahead = commits(f"{base}..{tip}")
        if not ahead:
            return
        if shown == default:
            why = f"not on origin/{default}"
        else:
            why = verdict(tip, [p for p in pulls if p["headRefName"] in names])
        if why:
            found = [plural(ahead, "commit"), why, pushed]
            lines.append(
                f"{status.printable(shown)}: {'; '.join(filter(None, found))}"
            )

    for name, tip, upstream in refs("refs/heads/"):
        # The name it has on origin, which needn't be its own
        other = name
        if upstream.startswith(origin) and upstream != base:
            other = upstream.removeprefix(origin)
        if other not in remote:
            pushed = "not on origin"
        elif contains(remote[other], tip):
            pushed = "pushed"
        else:
            pushed = "not all pushed"
        for each in {name, other} & remote.keys():
            if contains(tip, remote[each]):
                covered.add(each)
        add(name, tip, {name, other}, pushed)
    for name, tip in remote.items():
        if name not in covered:
            add(f"origin/{name}", tip, {name})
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
    # The hooks may differ from those of an earlier report
    safe_env.cache_clear()
    name, open_pulls = status.fetch()
    default = run.repeatable(
        ["gh", "repo", "view", "--json", "defaultBranchRef"]
        + ["-q", ".defaultBranchRef.name"]
    )
    pulls = pull_requests()
    # A fork's branch can share the name of one here
    own = [p for p in pulls if not p["isCrossRepository"]]
    stashes = git("stash", "list", "--format=%gd: %gs").splitlines()

    lines = [
        f"Unfinished work in {name}",
        "Origin is as last fetched, so it may be out of date.",
    ]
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
