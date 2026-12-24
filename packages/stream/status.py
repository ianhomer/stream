"""The work in flight in a repository: its open PRs and what each needs."""

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone

from stream import run

DESCRIPTION = """Print the open PRs of a repository, where each one's review and
findings stand, and what is needed next, from you or from the agent."""

QUERY = """
query($owner:String!,$repo:String!){
  repository(owner:$owner,name:$repo){
    pullRequests(states:OPEN,first:50,
        orderBy:{field:CREATED_AT,direction:ASC}){
      pageInfo{hasNextPage} nodes{
        number title url isDraft mergeable reviewDecision
        author{login} autoMergeRequest{enabledAt}
        reviewThreads(first:100){ pageInfo{hasNextPage} nodes{
          isResolved comments{totalCount} } }
        commits(last:1){ nodes{ commit{ statusCheckRollup{
          contexts(first:100){ nodes{
            ... on StatusContext{context state description createdAt}
            ... on CheckRun{name conclusion} } } } } } }
      }
    }
  }
}"""

# A review that has been pending for longer has most likely stopped
STALE = timedelta(hours=1)

FAILED = ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE",
          "ACTION_REQUIRED")
PASSED = ("SUCCESS", "NEUTRAL", "SKIPPED")


def contexts(pr):
    """The statuses and check runs of the head commit."""
    commits = pr["commits"]["nodes"]
    rollup = commits and commits[-1]["commit"]["statusCheckRollup"]
    return rollup["contexts"]["nodes"] if rollup else []


def review_state(pr, now):
    """The state of the review of the head commit, and its description."""
    for context in contexts(pr):
        if context.get("context") != "review":
            continue
        state = context["state"]
        if state == "SUCCESS":
            return "passed", ""
        if state == "PENDING":
            started = datetime.fromisoformat(
                context["createdAt"].replace("Z", "+00:00")
            )
            if now - started > STALE:
                return "due", "started over an hour ago and not finished"
            return "underway", ""
        return "findings", context.get("description") or ""
    return "due", ""


def checks(pr):
    """The names of the failed checks, and of those still running."""
    failed, running = [], []
    for context in contexts(pr):
        name = context.get("context") or context.get("name")
        if name == "review":
            continue
        # A check run has no conclusion until it completes
        result = context.get("state") or context.get("conclusion")
        if result in FAILED:
            failed.append(name)
        elif result not in PASSED:
            running.append(name)
    return failed, running


def assess(pr, now):
    """A PR's state, and what is needed from the user and from the agent."""
    review, detail = review_state(pr, now)
    threads = pr["reviewThreads"]["nodes"]
    unresolved = [t for t in threads if not t["isResolved"]]
    replied = [t for t in unresolved if t["comments"]["totalCount"] > 1]
    failed, running = checks(pr)
    decision = pr["reviewDecision"]
    conflicting = pr["mergeable"] == "CONFLICTING"
    findings = bool(unresolved) or review == "findings"

    user, agent = [], []
    if not pr["isDraft"]:
        if conflicting:
            agent.append("resolve the merge conflict")
        if failed:
            agent.append(f"fix the failed checks: {', '.join(failed)}")
        if decision == "CHANGES_REQUESTED":
            agent.append("address the requested changes")
        if findings and review != "underway":
            agent.append("address the findings")
        if review == "due":
            agent.append("review it")
        if replied:
            user.append(
                f"check {len(replied)} unresolved thread(s) with replies, "
                "which may be waiting on you"
            )
        ready = review == "passed" and not (conflicting or failed or unresolved)
        if ready and decision == "REVIEW_REQUIRED":
            user.append("approve it")
        elif ready and decision != "CHANGES_REQUESTED":
            if not (running or pr["autoMergeRequest"]):
                user.append("merge it")

    return {
        "review": review,
        "detail": detail,
        "unresolved": len(unresolved),
        "more_threads": pr["reviewThreads"]["pageInfo"]["hasNextPage"],
        "failed": failed,
        "running": running,
        "conflicting": conflicting,
        "user": user,
        "agent": agent,
    }


def describe(pr, found):
    """The lines about one PR."""
    author = (pr["author"] or {}).get("login") or "unknown"
    # A title is written by whoever opened the PR, so keep it to its line
    title = "".join(c for c in pr["title"] if c.isprintable())
    draft = " (draft)" if pr["isDraft"] else ""
    review = found["review"]
    if found["detail"]:
        review += f" ({found['detail']})"
    more = "+" if found["more_threads"] else ""
    state = [
        f"review: {review}",
        f"unresolved threads: {found['unresolved']}{more}",
    ]
    if found["failed"]:
        state.append(f"failed: {', '.join(found['failed'])}")
    if found["running"]:
        state.append(f"running: {', '.join(found['running'])}")
    if found["conflicting"]:
        state.append("merge conflict")
    state.append(f"auto-merge: {'on' if pr['autoMergeRequest'] else 'off'}")
    return [
        f"#{pr['number']} {title}{draft} by {author}",
        f"   {pr['url']}",
        f"   {'; '.join(state)}",
    ]


def report(name, pulls, now):
    """The lines to print."""
    nodes = pulls["nodes"]
    more = "+" if pulls["pageInfo"]["hasNextPage"] else ""
    lines = [f"Open PRs in {name}: {len(nodes)}{more}"]
    needed = {"user": [], "agent": []}
    for pr in nodes:
        found = assess(pr, now)
        lines += describe(pr, found)
        for who, actions in needed.items():
            actions += [f"#{pr['number']}: {what}" for what in found[who]]
    for who, title in (("user", "Needed from you"), ("agent", "For the agent")):
        lines += ["", f"{title}:"]
        lines += [f"- {action}" for action in needed[who]] or ["- nothing"]
    return lines


def fetch(repo=None):
    """The repository's name and its open PRs."""
    view = ["gh", "repo", "view"] + ([repo] if repo else [])
    name = run.output(view + ["--json", "nameWithOwner", "-q", ".nameWithOwner"])
    owner, short = name.split("/")
    found = run.output(
        ["gh", "api", "graphql", "-f", f"query={QUERY}"]
        + ["-f", f"owner={owner}", "-f", f"repo={short}"]
    )
    return name, json.loads(found)["data"]["repository"]["pullRequests"]


def main(argv):
    parser = argparse.ArgumentParser(prog="status.py", description=DESCRIPTION)
    parser.add_argument("repo", nargs="?", metavar="owner/repo")
    args = parser.parse_args(argv)
    try:
        name, pulls = fetch(args.repo)
    except run.CommandError as error:
        print(error, file=sys.stderr)
        return 2
    print("\n".join(report(name, pulls, datetime.now(timezone.utc))))
    return 0
