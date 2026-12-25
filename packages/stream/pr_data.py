"""What an agent needs to know about a PR, as compact JSON in one request.

GitHub's REST output is mostly user objects and URLs, which cost tokens.
"""

import argparse
import json
import re
import sys

from stream import run

DESCRIPTION = """Print what an agent needs to know about a PR, as compact JSON.
With --new, if the PR has a review from review-pr, print only what a re-review
needs: unresolved threads, threads from or commented on since that review, and
later review bodies. PR comments are all printed."""

QUERY = """
query($owner:String!,$repo:String!,$pr:Int!){
  repository(owner:$owner,name:$repo){
    defaultBranchRef{name}
    pullRequest(number:$pr){
      state headRefOid headRefName baseRefName title body
      files(first:100){ pageInfo{hasNextPage} nodes{ path } }
      reviews(last:100){ pageInfo{hasPreviousPage} nodes{
        databaseId submittedAt viewerDidAuthor authorAssociation author{login}
        commit{oid committedDate} body } }
      reviewThreads(first:100){ pageInfo{hasNextPage} nodes{
        id isResolved isOutdated path line
        comments(first:50){ pageInfo{hasNextPage} nodes{
          databaseId createdAt authorAssociation author{login}
          pullRequestReview{databaseId} body } } } }
      comments(last:100){ pageInfo{hasPreviousPage} nodes{
        createdAt authorAssociation author{login} body } }
    }
  }
}"""

TRUSTED = ("OWNER", "MEMBER", "COLLABORATOR")
OUR_REVIEW = re.compile(r"\*\*(Verdict|Re-review)")


class TooMuch(Exception):
    pass


def has_more(value):
    """Whether any connection in the response has another page."""
    if isinstance(value, dict):
        info = value.get("pageInfo") or {}
        if info.get("hasNextPage") or info.get("hasPreviousPage"):
            return True
        return any(has_more(v) for v in value.values())
    if isinstance(value, list):
        return any(has_more(v) for v in value)
    return False


def entry(node):
    return {
        "createdAt": node["createdAt"],
        "author_association": node["authorAssociation"],
        "author": (node["author"] or {}).get("login"),
        "body": node["body"],
    }


def commit_of(review):
    return review["commit"] or {}


def last_review(pr):
    """The latest review from review-pr, or None.

    GitHub labels a GitHub App a contributor, so a review by whoever is signed
    in counts whatever its label.
    """
    found = [
        r
        for r in pr["reviews"]["nodes"]
        if (r["viewerDidAuthor"] or r["authorAssociation"] in TRUSTED)
        and OUR_REVIEW.match(r["body"])
    ]
    return found[-1] if found else None


def summarise(pr, only_new=False):
    """The pullRequest of the response, cut down to what an agent needs."""
    if has_more(pr):
        raise TooMuch(
            "too much to fetch in one page, use gh api --paginate"
        )
    last = last_review(pr)
    new = only_new and last is not None
    # The reviewed commit, not the post time, so that nothing said while that
    # run was in progress is missed
    since = commit_of(last).get("committedDate") or "" if last else ""

    def review_wanted(review):
        if not review["body"]:
            return False
        return not new or (
            # A draft review has not been submitted, so has no time
            (review["submittedAt"] or "") > since
            and review["databaseId"] != last["databaseId"]
        )

    def thread_wanted(thread):
        if not new or not thread["isResolved"]:
            return True
        return any(
            c["createdAt"] > since
            or (c["pullRequestReview"] or {}).get("databaseId")
            == last["databaseId"]
            for c in thread["comments"]["nodes"]
        )

    previous = None
    if last:
        previous = {
            "id": last["databaseId"],
            "commit": commit_of(last).get("oid"),
            "submittedAt": last["submittedAt"],
        }
        if new:
            previous["body"] = last["body"]

    return {
        "state": pr["state"],
        "head": pr["headRefOid"],
        "branch": pr["headRefName"],
        "base": pr["baseRefName"],
        "title": pr["title"],
        "body": pr["body"],
        "files": [f["path"] for f in pr["files"]["nodes"]],
        "lastReview": previous,
        "reviews": [
            {
                "submittedAt": r["submittedAt"],
                "author_association": r["authorAssociation"],
                "author": (r["author"] or {}).get("login"),
                "commit": commit_of(r).get("oid"),
                "body": r["body"],
            }
            for r in pr["reviews"]["nodes"]
            if review_wanted(r)
        ],
        "threads": [
            {
                **{
                    key: t[key]
                    for key in (
                        "id",
                        "isResolved",
                        "isOutdated",
                        "path",
                        "line",
                    )
                },
                "comments": [
                    {"id": c["databaseId"], **entry(c)}
                    for c in t["comments"]["nodes"]
                ],
            }
            for t in pr["reviewThreads"]["nodes"]
            if thread_wanted(t)
        ],
        "comments": [entry(c) for c in pr["comments"]["nodes"]],
    }


def fetch(number, only_new=False):
    """Ask GitHub about a PR of the current directory's repository."""
    response = run.repeatable(
        ["gh", "api", "graphql", "-F", "owner={owner}", "-F", "repo={repo}"]
        + ["-F", f"pr={number}", "-f", f"query={QUERY}"]
    )
    repository = json.loads(response)["data"]["repository"]
    return {
        "defaultBranch": repository["defaultBranchRef"]["name"],
        **summarise(repository["pullRequest"], only_new),
    }


def dumps(data):
    return json.dumps(
        data, ensure_ascii=False, separators=(",", ":"), sort_keys=True
    )


def pr_number(text):
    if not re.fullmatch(r"[0-9]+", text):
        raise argparse.ArgumentTypeError("not a PR number")
    return int(text)


def main(argv):
    parser = argparse.ArgumentParser(
        prog="pr-data.py", description=DESCRIPTION
    )
    parser.add_argument("pr", type=pr_number)
    parser.add_argument("--new", action="store_true")
    args = parser.parse_args(argv)
    try:
        print(dumps(fetch(args.pr, args.new)))
    except (run.CommandError, TooMuch) as error:
        print(error, file=sys.stderr)
        return 1
    return 0
