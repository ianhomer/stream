"""Who wrote the code that a PR's branch would run.

Running a branch's checks, or a pull or merge that sets off its hooks, runs its
code with the user's credentials. This only asks GitHub, so it runs none of it.
"""

import argparse
import json
import sys

from stream import pr_data, run, step_log
from stream.status import printable

DESCRIPTION = """Say whether the user wrote every commit of a PR, of
the PRs it's stacked on and of its base branch. Commits on the default branch
are left out. Only reads.

Exit codes:
  0  the user wrote them all
  1  someone else wrote one, or the PR is from a fork
  2  it can't tell, such as when a commit has no verified signature"""

QUERY = """
query($owner:String!,$repo:String!,$pr:Int!){
  repository(owner:$owner,name:$repo){
    defaultBranchRef{ name target{oid} }
    pullRequest(number:$pr){
      state isCrossRepository headRefOid baseRefName baseRef{ target{oid} }
    }
  }
}"""

# A line with the total, then one for each commit, for every page
FIELDS = """.total_commits, (.commits[] | {
  sha, author: .commit.author.email, committer: .commit.committer.email,
  verified: .commit.verification.verified})"""


class CantTell(Exception):
    pass


def git_config(*args):
    """A git setting, or nothing if it isn't set."""
    try:
        return run.output(["git", "config", *args])
    except run.CommandError as error:
        # What git exits with when there's no such setting
        if error.code != 1:
            raise
        return ""


def fetch_refs(number):
    """The tip commits to check, keyed by what each is, the default branch's
    commit and whether the PR is from a fork.
    """
    response = run.repeatable(
        ["gh", "api", "graphql", "-F", "owner={owner}", "-F", "repo={repo}"]
        + ["-F", f"pr={number}", "-f", f"query={QUERY}"]
    )
    repository = json.loads(response)["data"]["repository"]
    pr, default = repository["pullRequest"], repository["defaultBranchRef"]
    if pr["state"] != "OPEN":
        raise CantTell(f"PR {number} is {pr['state']}, not OPEN")
    tips = {f"PR {number}": pr["headRefOid"]}
    if pr["baseRefName"] != default["name"]:
        # It can have commits that the PR doesn't have yet
        base = printable(pr["baseRefName"])
        if not pr["baseRef"]:
            raise CantTell(f"the base branch, {base}, is gone")
        tips[f"base branch {base}"] = pr["baseRef"]["target"]["oid"]
    return tips, default["target"]["oid"], pr["isCrossRepository"]


def fetch_commits(default, tip):
    """Every commit of tip that isn't on the default branch."""
    found = run.repeatable(
        ["gh", "api", "--paginate", "-q", FIELDS]
        + [f"repos/{{owner}}/{{repo}}/compare/{default}...{tip}?per_page=100"]
    )
    lines = [json.loads(line) for line in found.splitlines()]
    totals = {line for line in lines if isinstance(line, int)}
    commits = {c["sha"]: c for c in lines if isinstance(c, dict)}
    if totals != {len(commits)}:
        raise CantTell("GitHub didn't list every commit")
    return list(commits.values())


def why_not_the_users(commit, email):
    """Why a commit is someone else's, or None if it has the user's address."""
    for role in ("author", "committer"):
        found = commit[role] or ""
        if found.lower() != email.lower():
            return f"{role} is {printable(found) or 'unknown'}"
    return None


def why_unproven(commit, signs):
    """Why the user's address on a commit doesn't show they wrote it, or None.

    Anyone can write the user's address on a commit. Only a signature that
    GitHub has verified shows who the committer is.
    """
    if not signs:
        return "has the user's address, but the user doesn't sign commits"
    if not commit["verified"]:
        return "has the user's address, but no verified signature"
    return None


def check(number):
    """The lines to print, and the exit code."""
    email = git_config("user.email")
    if not email:
        raise CantTell(
            "git has no user.email to compare with. "
            "Run: git config user.email <address>"
        )
    signs = git_config("--type=bool", "commit.gpgsign") == "true"
    tips, default, fork = fetch_refs(number)
    lines, others, unproven = [], fork, False
    if fork:
        lines.append(f"ASK  PR {number} is from a fork")
    for name, tip in tips.items():
        commits = fetch_commits(default, tip)
        lines.append(f"{name} at {tip}: {len(commits)} commits to check")
        for commit in commits:
            other = why_not_the_users(commit, email)
            why = other or why_unproven(commit, signs)
            if why:
                others = others or bool(other)
                unproven = True
                lines.append(f"ASK  {commit['sha'][:7]} {why}")
    if others:
        lines.append("Ask the user before running any of this")
        return lines, 1
    if unproven:
        lines.append("Can't tell, so ask the user before running any of this")
        return lines, 2
    lines.append("The user wrote every commit")
    return lines, 0


def main(argv):
    parser = argparse.ArgumentParser(
        prog="who-wrote.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("pr", type=pr_data.pr_number)
    args = parser.parse_args(argv)
    try:
        lines, code = check(args.pr)
    except (run.CommandError, CantTell) as error:
        print(f"Can't tell, so ask the user: {error}", file=sys.stderr)
        step_log.record("who-wrote", "failed", args.pr, branch="", level="info")
        return 2
    print("\n".join(lines))
    note = f"exit={code}"
    step_log.record(
        "who-wrote", "done", args.pr, note=note, branch="", level="info"
    )
    return code
