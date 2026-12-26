"""Everything the skills do on GitHub to a PR, other than read its findings.

The skills use this in place of gh, so that each call has a time limit, is tried
again only where that is safe, and can neither approve a PR nor merge one past
the repository's rules.
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

from stream import pr_data, run

DESCRIPTION = """Act on a PR of the current directory's repository. Text comes
from a file, as quotes in it can break a shell argument."""

VIEW = (
    "number,url,state,isDraft,headRefOid,headRefName,baseRefName,mergeable,"
    "author,isCrossRepository,title,body"
)

RESOLVE = """mutation($id:ID!){
  resolveReviewThread(input:{threadId:$id}){thread{isResolved}}}"""
REOPEN = """mutation($id:ID!){
  unresolveReviewThread(input:{threadId:$id}){thread{isResolved}}}"""

# Seconds to wait while GitHub works out whether a PR can be merged
MERGEABLE_WAITS = (2, 4)

# Looking for finished checks: the seconds between looks, and how many more
# looks to take. All within the two minutes that an agent's command may get
CHECK_WAIT = 10
CHECK_LOOKS = 9


class Refused(Exception):
    """What was asked for isn't something to send to GitHub."""


def read_text(path):
    text = path.read_text()
    if not text.strip():
        raise Refused(f"nothing in {path}")
    return text


def post(path, payload, repeat=False):
    """Send something to GitHub, once, as a second try could post it twice."""
    send = run.repeatable if repeat else run.output
    response = send(
        ["gh", "api", f"repos/{{owner}}/{{repo}}/{path}", "--input", "-"],
        data=json.dumps(payload).encode(),
    )
    return json.loads(response)


def view(number=None):
    """A PR, or the one for the current branch."""
    command = ["gh", "pr", "view"] + ([str(number)] if number else [])
    for wait in (*MERGEABLE_WAITS, None):
        found = json.loads(run.repeatable(command + ["--json", VIEW]))
        undecided = found["state"] == "OPEN" and found["mergeable"] == "UNKNOWN"
        if wait is None or not undecided:
            return found
        time.sleep(wait)


def default_branch():
    return run.repeatable(
        ["gh", "repo", "view", "--json", "defaultBranchRef"]
        + ["-q", ".defaultBranchRef.name"]
    )


def create(title, body, base=None):
    """Open a PR for the current branch, which has to be pushed. Its URL."""
    return run.output(
        ["gh", "pr", "create", "--base", base or default_branch()]
        + ["--title", title, "--body-file", "-"],
        data=body.encode(),
    )


def edit(number, title=None, body=None, base=None):
    if title is None and body is None and base is None:
        raise Refused("give a title, a file or a base to change")
    command = ["gh", "pr", "edit", str(number)]
    if title is not None:
        command += ["--title", title]
    if base is not None:
        command += ["--base", base]
    if body is not None:
        command += ["--body-file", "-"]
    data = None if body is None else body.encode()
    return run.repeatable(command, data=data)


def auto_merge(number, on):
    """Let the repository's rules decide when a PR merges, or stop that."""
    options = ["--auto", "--squash"] if on else ["--disable-auto"]
    run.repeatable(["gh", "pr", "merge", str(number), *options])
    return f"auto-merge is {'on' if on else 'off'}"


def check_results(number):
    """The head commit, and the name and result of each check on it."""
    found = json.loads(
        run.repeatable(
            ["gh", "pr", "view", str(number)]
            + ["--json", "headRefOid,statusCheckRollup"]
        )
    )
    results = []
    for check in found["statusCheckRollup"]:
        # A check run has no conclusion until it completes
        result = check.get("state") or check.get("conclusion") or "not finished"
        name = check.get("context") or check.get("name")
        results.append((name, result.lower()))
    return found.get("headRefOid"), results


def unfinished(results, names):
    """Whether CI has yet to start or finish, or to list one of the named
    checks. The review status isn't CI."""
    # A list, as two checks can have the same name
    found = [(name, result) for name, result in results if name != "review"]
    waiting = ("not finished", "pending", "expected")
    if not found or not set(names) <= {name for name, _ in found}:
        return True
    return any(result in waiting for _, result in found)


def checks(number, names=None, commit=None):
    """A line for each check on the head commit, with its result.

    Waits for them if names is a list, which may be empty, and until commit is
    the head, as GitHub can be slow to see a push.
    """
    # By the clock too, as each look can itself be slow
    deadline = time.monotonic() + CHECK_WAIT * CHECK_LOOKS
    head, results = check_results(number)
    for _ in range(0 if names is None else CHECK_LOOKS):
        stale = commit and head != commit
        done = not stale and not unfinished(results, names)
        if done or time.monotonic() >= deadline:
            break
        time.sleep(CHECK_WAIT)
        head, results = check_results(number)
    # Results of another commit would say nothing about this one
    if commit and head != commit:
        return f"GitHub doesn't have {commit} as the head yet"
    lines = [f"{result}: {name}" for name, result in results]
    listed = {name for name, _ in results}
    lines += [f"not listed: {n}" for n in names or [] if n not in listed]
    return "\n".join(lines) or "no checks have started"


def set_status(commit, state, description, url=None):
    payload = {"context": "review", "state": state, "description": description}
    if url:
        payload["target_url"] = url
    # The latest status counts, so setting it twice does no harm
    post(f"statuses/{commit}", payload, repeat=True)
    return f"review status is {state}: {description}"


def underway(commit):
    return set_status(commit, "pending", "Review underway")


def result(commit, remaining, url):
    """Set the status that a review ends with, from the findings left open."""
    if not remaining:
        return set_status(commit, "success", "No findings remaining", url)
    noun = "finding" if remaining == 1 else "findings"
    text = f"{remaining} {noun} remaining"
    return set_status(commit, "failure", text, url)


def comment(number, body, path=None, commit=None):
    """Comment on a PR, or on a file in its diff, which gets a thread."""
    if path is None:
        return post(f"issues/{number}/comments", {"body": body})["html_url"]
    if commit is None:
        raise Refused("a comment on a file needs the commit")
    payload = {
        "body": body,
        "path": path,
        "commit_id": commit,
        "subject_type": "file",
    }
    return post(f"pulls/{number}/comments", payload)["html_url"]


def reply(number, comment_id, body):
    path = f"pulls/{number}/comments/{comment_id}/replies"
    return post(path, {"body": body})["html_url"]


def set_resolved(thread, resolved):
    run.repeatable(
        ["gh", "api", "graphql", "-f", f"id={thread}"]
        + ["-f", f"query={RESOLVE if resolved else REOPEN}"]
    )
    return "resolved" if resolved else "reopened"


def check_finding(finding):
    if not isinstance(finding, dict) or not set(finding) <= {
        "path",
        "line",
        "body",
    }:
        raise Refused("a finding has path, line and body, and nothing else")
    for key in ("path", "body"):
        text = finding.get(key, "" if key == "body" else "none")
        if not isinstance(text, str) or not text.strip():
            raise Refused(f"the {key} of a finding is text")
    if "line" in finding:
        if type(finding["line"]) is not int or finding["line"] < 1:
            raise Refused("the line of a finding is a number from 1")
        if "path" not in finding:
            raise Refused("a finding with a line needs a path")


def parse_review(text):
    """A review's body, its findings and how many findings are open in all."""
    review = json.loads(text)
    if not isinstance(review, dict) or set(review) != {
        "body",
        "findings",
        "open",
    }:
        raise Refused("a review has body, findings and open, and nothing else")
    body, findings, remaining = (
        review["body"],
        review["findings"],
        review["open"],
    )
    if not isinstance(body, str) or not body.strip():
        raise Refused("a review needs a body")
    if not pr_data.OUR_REVIEW.match(body):
        raise Refused(
            "the body has to start with **Verdict, **Re-review or **Exemptions"
        )
    if not isinstance(findings, list):
        raise Refused("findings is a list")
    for finding in findings:
        check_finding(finding)
    if type(remaining) is not int or remaining < len(findings):
        raise Refused("open counts every open finding, these included")
    return body, findings, remaining


def post_review(number, commit, text):
    """Post a review and its findings, then set the status. Lines to print.

    The event is always COMMENT, so this never approves or blocks a PR itself.
    """
    body, findings, remaining = parse_review(text)
    inline = [f for f in findings if "line" in f]
    rest = [f for f in findings if "line" not in f]
    payload = {
        "commit_id": commit,
        "event": "COMMENT",
        "body": body,
        "comments": [{**f, "side": "RIGHT"} for f in inline],
    }
    url = post(f"pulls/{number}/reviews", payload)["html_url"]
    yield f"review: {url}"
    for finding in rest:
        path = finding.get("path")
        yield f"finding: {comment(number, finding['body'], path, commit)}"
    yield result(commit, remaining, url)


def commit_id(text):
    if not re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", text):
        raise argparse.ArgumentTypeError("not a full commit id")
    return text


def thread_id(text):
    if not re.fullmatch(r"[A-Za-z0-9_=-]+", text):
        raise argparse.ArgumentTypeError("not a thread id")
    return text


def parse(argv):
    parser = argparse.ArgumentParser(prog="pr.py", description=DESCRIPTION)
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, text, *arguments):
        command = commands.add_parser(name, help=text, description=text)
        for argument in arguments:
            if argument == "pr":
                command.add_argument("pr", type=pr_data.pr_number)
            elif argument == "commit":
                command.add_argument("commit", type=commit_id)
            elif argument == "thread":
                command.add_argument("thread", type=thread_id)
            elif argument == "file":
                command.add_argument("--file", type=Path, required=True)
        return command

    add("view", "print a PR as JSON, or that of the current branch")
    commands.choices["view"].add_argument(
        "pr", type=pr_data.pr_number, nargs="?"
    )
    add("default-branch", "print the repository's default branch")
    command = add("create", "open a PR for the current branch", "file")
    command.add_argument("--title", required=True)
    command.add_argument("--base", help="default: the default branch")
    command = add("edit", "change a PR's title, text or base", "pr")
    command.add_argument("--title")
    command.add_argument("--base", help="the branch to merge into")
    command.add_argument("--file", type=Path)
    command = add("auto-merge", "turn auto-merge on or off", "pr")
    command.add_argument("switch", choices=("on", "off"))
    command = add("checks", "print the result of each check", "pr")
    command.add_argument(
        "--wait",
        nargs="*",
        metavar="check",
        help="first give them, and any named, time to finish",
    )
    command.add_argument(
        "--commit", type=commit_id, help="the pushed commit to see results of"
    )
    add("underway", "mark a commit as under review", "commit")
    command = add("result", "set the status a review ends with", "commit")
    command.add_argument("--open", type=int, required=True)
    command.add_argument("--url", required=True, help="of the review")
    add("review", "post a review and set the status", "pr", "commit", "file")
    command = add(
        "comment", "comment on a PR, or on a file in it", "pr", "file"
    )
    command.add_argument("--path", help="the file in the PR to comment on")
    command.add_argument("--commit", type=commit_id)
    command = add("reply", "reply to a review comment", "pr")
    command.add_argument("comment", type=pr_data.pr_number)
    command.add_argument("--file", type=Path, required=True)
    add("resolve", "resolve a thread", "thread")
    add("reopen", "reopen a resolved thread", "thread")
    return parser.parse_args(argv)


def act(args):
    """Do what was asked for. Gives the lines to print, as it goes."""
    command = args.command
    if command == "view":
        yield pr_data.dumps(view(args.pr))
    elif command == "default-branch":
        yield default_branch()
    elif command == "create":
        yield create(args.title, read_text(args.file), args.base)
    elif command == "edit":
        body = read_text(args.file) if args.file else None
        yield edit(args.pr, args.title, body, args.base)
    elif command == "auto-merge":
        yield auto_merge(args.pr, args.switch == "on")
    elif command == "checks":
        yield checks(args.pr, args.wait, args.commit)
    elif command == "underway":
        yield underway(args.commit)
    elif command == "result":
        if args.open < 0:
            raise Refused("open can't be less than 0")
        yield result(args.commit, args.open, args.url)
    elif command == "review":
        yield from post_review(args.pr, args.commit, read_text(args.file))
    elif command == "comment":
        body = read_text(args.file)
        yield comment(args.pr, body, args.path, args.commit)
    elif command == "reply":
        yield reply(args.pr, args.comment, read_text(args.file))
    else:
        yield set_resolved(args.thread, command == "resolve")


def main(argv):
    args = parse(argv)
    try:
        # As it goes, so that what was posted before a failure is known
        for line in act(args):
            print(line, flush=True)
    except (run.CommandError, Refused, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        if isinstance(error, run.CommandError) and run.unsure(error):
            print(
                "It may have gone through, so look before trying again.",
                file=sys.stderr,
            )
        return 1
    return 0
