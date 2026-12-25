"""Who wrote the code that a PR's branch would run.

Running a branch's checks, or a pull or merge that sets off its hooks, runs its
code with the user's credentials. This only asks GitHub, so it runs none of it.
"""

import argparse
import json
import sys

from stream import pr_data, run
from stream.status import printable

DESCRIPTION = """Say whether the user wrote every commit of a PR, of the PRs it
is stacked on and of its base branch, leaving out what is on the default branch.
Only reads. Exits 0 if so, 1 if anyone else wrote one, 2 if it can't tell."""

QUERY = """
query($owner:String!,$repo:String!,$pr:Int!){
  repository(owner:$owner,name:$repo){
    defaultBranchRef{ name target{oid} }
    pullRequest(number:$pr){
      state headRefOid baseRefName baseRef{ target{oid} }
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
        # What git exits with when there is no such setting
        if error.code != 1:
            raise
        return ""


def fetch_refs(number):
    """The commits to look at, by what they are, and the default branch's."""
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
    return tips, default["target"]["oid"]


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


def why_not_the_users(commit, email, signs):
    """Why a commit can't be taken as the user's, or None if it can.

    Anyone can write the user's address on a commit. A signature shows who the
    committer is and not the author, so both have to be the user.
    """
    for role in ("author", "committer"):
        found = commit[role] or ""
        if found.lower() != email.lower():
            return f"{role} is {printable(found) or 'unknown'}"
    if signs and not commit["verified"]:
        return "has the user's address, but no verified signature"
    return None


def check(number):
    """The lines to print, and whether the user wrote every commit."""
    email = git_config("user.email")
    if not email:
        raise CantTell("git has no user.email to compare with")
    signs = git_config("--type=bool", "commit.gpgsign") == "true"
    tips, default = fetch_refs(number)
    lines, all_users = [], True
    for name, tip in tips.items():
        commits = fetch_commits(default, tip)
        lines.append(f"{name} at {tip}: {len(commits)} commits to check")
        for commit in commits:
            why = why_not_the_users(commit, email, signs)
            if why:
                all_users = False
                lines.append(f"ASK  {commit['sha'][:7]} {why}")
    if not signs:
        lines.append(
            "Signatures were not checked, as the user doesn't sign commits"
        )
    lines.append(
        "The user wrote every commit"
        if all_users
        else "Ask the user before running any of this"
    )
    return lines, all_users


def main(argv):
    parser = argparse.ArgumentParser(
        prog="who-wrote.py", description=DESCRIPTION
    )
    parser.add_argument("pr", type=pr_data.pr_number)
    args = parser.parse_args(argv)
    try:
        lines, all_users = check(args.pr)
    except (run.CommandError, CantTell) as error:
        print(f"Can't tell, so ask the user: {error}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0 if all_users else 1
