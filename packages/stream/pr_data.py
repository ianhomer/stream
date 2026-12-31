"""What an agent needs to know about a PR, as compact JSON.

GitHub's REST output is mostly user objects and URLs, which cost tokens.
"""

import argparse
import json
import re
import sys

from stream import run

DESCRIPTION = """Print what an agent needs to know about a PR, as
compact JSON.

With --new, if the PR has a review from review-pr, print only what a re-review
needs:
  - unresolved threads
  - threads from that review, or commented on since it
  - later review bodies
PR comments are all printed.

sharedIdentity is false only where gh is signed in as a GitHub App of the
agent's own. Where it's true, the user may post as the same account."""

THREAD_COMMENT = """databaseId url createdAt viewerDidAuthor author{login}
  pullRequestReview{databaseId} body"""

# What to ask for of each list, and whether to start from its end
LISTS = {
    "files": ("path", False),
    "reviews": (
        """databaseId url submittedAt viewerDidAuthor
        author{login} commit{oid committedDate} body""",
        True,
    ),
    "reviewThreads": (
        f"""id isResolved isOutdated path line
        comments(first:50){{ pageInfo{{hasNextPage endCursor}}
          nodes{{ {THREAD_COMMENT} }} }}""",
        False,
    ),
    "comments": ("url createdAt viewerDidAuthor author{login} body", True),
}

# At 100 a page, about 5,000 of each, far more than a reviewable PR has
MAX_PAGES = 50


def page_of(name, cursor=None):
    """The part of a query for a page of one of the lists."""
    fields, from_end = LISTS[name]
    where = "last:100" if from_end else "first:100"
    if cursor:
        where += f",{'before' if from_end else 'after'}:$cursor"
    info = (
        "hasPreviousPage startCursor" if from_end else "hasNextPage endCursor"
    )
    return f"{name}({where}){{ pageInfo{{{info}}} nodes{{ {fields} }} }}"


QUERY = f"""
query($owner:String!,$repo:String!,$pr:Int!){{
  viewer{{login}}
  repository(owner:$owner,name:$repo){{
    defaultBranchRef{{name}}
    pullRequest(number:$pr){{
      state headRefOid headRefName baseRefName title body
      {" ".join(page_of(name) for name in LISTS)}
    }}
  }}
}}"""

THREAD_QUERY = f"""
query($id:ID!,$cursor:String!){{
  node(id:$id){{ ... on PullRequestReviewThread{{
    comments(first:100,after:$cursor){{ pageInfo{{hasNextPage endCursor}}
      nodes{{ {THREAD_COMMENT} }} }} }} }}
}}"""

OUR_REVIEW = re.compile(r"\*\*(Verdict|Re-review|Exemptions)")


class TooMuch(Exception):
    pass


def ask(query, *fields):
    """What GitHub's GraphQL API gives for a query that only reads."""
    response = run.repeatable(
        ["gh", "api", "graphql", *fields, "-f", f"query={query}"]
    )
    return json.loads(response)["data"]


def add_rest(found, next_page):
    """Add the other pages of a list to its first, in order.

    next_page gives the page at a cursor.
    """
    pages = 1
    while True:
        info = found["pageInfo"]
        if info.get("hasNextPage"):
            page = next_page(info["endCursor"])
            found["nodes"] += page["nodes"]
        elif info.get("hasPreviousPage"):
            page = next_page(info["startCursor"])
            found["nodes"] = page["nodes"] + found["nodes"]
        else:
            return
        found["pageInfo"] = page["pageInfo"]
        pages += 1
        if pages > MAX_PAGES:
            raise TooMuch(
                "too much to fetch: a list on the PR, such as its files or "
                "comments, has about 5,000 entries or more. Review it by hand, "
                "or split it into smaller PRs"
            )


def shares_identity(viewer):
    """Whether the user may post as the account that's signed in.

    Only a GitHub App's bot login shows that they can't, so anything else,
    or no login, is taken as shared. Any workflow can post as the Actions bot,
    so it isn't the agent's own.
    """
    login = (viewer or {}).get("login") or ""
    return not login.endswith("[bot]") or login == "github-actions[bot]"


def fetch_all(number):
    """The repository and PR of the query, with every page of each list, and
    the viewer who asked.
    """
    which = ["-F", "owner={owner}", "-F", "repo={repo}", "-F", f"pr={number}"]
    data = ask(QUERY, *which)
    repository = {**data["repository"], "viewer": data.get("viewer")}
    pr = repository["pullRequest"]
    for name in LISTS:

        def next_page(cursor, name=name):
            query = f"""
query($owner:String!,$repo:String!,$pr:Int!,$cursor:String!){{
  repository(owner:$owner,name:$repo){{ pullRequest(number:$pr){{
    {page_of(name, cursor)}
  }} }}
}}"""
            page = ask(query, *which, "-f", f"cursor={cursor}")
            return page["repository"]["pullRequest"][name]

        add_rest(pr[name], next_page)
    for thread in pr["reviewThreads"]["nodes"]:

        def next_comments(cursor, thread=thread):
            fields = ["-f", f"id={thread['id']}", "-f", f"cursor={cursor}"]
            return ask(THREAD_QUERY, *fields)["node"]["comments"]

        add_rest(thread["comments"], next_comments)
    return repository


def author_of(node):
    return (node["author"] or {}).get("login")


def entry(node):
    return {
        "createdAt": node["createdAt"],
        "viewerDidAuthor": node["viewerDidAuthor"],
        "author": author_of(node),
        "body": node["body"],
    }


def commit_of(review):
    return review["commit"] or {}


def last_review(pr):
    """The latest review from review-pr that whoever is signed in posted, such
    as a GitHub App, or None.
    """
    found = [
        r
        for r in pr["reviews"]["nodes"]
        if OUR_REVIEW.match(r["body"]) and r["viewerDidAuthor"]
    ]
    return found[-1] if found else None


def summarise(pr, only_new=False):
    """The pullRequest of the response, cut down to what an agent needs."""
    last = last_review(pr)
    new = only_new and last is not None
    # The reviewed commit, not the post time, so that nothing said while that
    # run was in progress is missed
    since = commit_of(last).get("committedDate") or "" if last else ""

    def review_wanted(review):
        if not review["body"]:
            return False
        return not new or (
            # A draft review hasn't been submitted, so has no time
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
                "id": r["databaseId"],
                "submittedAt": r["submittedAt"],
                "viewerDidAuthor": r["viewerDidAuthor"],
                "author": author_of(r),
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
    repository = fetch_all(number)
    default = repository["defaultBranchRef"]["name"]
    pr = repository["pullRequest"]
    return {
        "defaultBranch": default,
        "sharedIdentity": shares_identity(repository["viewer"]),
        **summarise(pr, only_new),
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
        prog="pr-data.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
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
