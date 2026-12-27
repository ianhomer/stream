"""Everything the skills do on GitHub to a PR, other than read its findings.

The skills use this in place of gh. Each call has a time limit, and is tried
again only where that's safe. It can neither approve a PR nor merge one past
the repository's rules.
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

from stream import pr_data, run, status, step_log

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
AUTHORED = """query($owner:String!,$repo:String!,$pr:Int!){
  repository(owner:$owner,name:$repo){
    pullRequest(number:$pr){viewerDidAuthor}}}"""

NOT_OURS = """the description was left alone: the account signed in didn't \
open this PR, so only its author may change it. Tell the user what's stale."""

# The commands that change something, and the step that each logs
STEPS = {
    "create": "open-pr",
    "edit": "edit-pr",
    "auto-merge": "auto-merge",
    "underway": "review-start",
    "result": "review-result",
    "review": "review-post",
    "comment": "comment",
    "reply": "reply",
    "resolve": "resolve",
    "reopen": "reopen",
}

# Seconds to wait while GitHub works out whether a PR can be merged
MERGEABLE_WAITS = (2, 4)


class Refused(Exception):
    """What was asked for isn't something to send to GitHub."""


def read_text(path):
    text = path.read_text()
    if not text.strip():
        raise Refused(f"nothing in {path}. Write the text to it.")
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
    command = ["gh", "pr", "view"] + ([] if number is None else [str(number)])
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


def opened_by_us(number):
    """Whether the account that's signed in opened the PR."""
    which = ["-F", "owner={owner}", "-F", "repo={repo}", "-F", f"pr={number}"]
    found = pr_data.ask(AUTHORED, *which)
    return found["repository"]["pullRequest"]["viewerDidAuthor"] is True


def edit(number, title=None, body=None, base=None):
    if title is None and body is None and base is None:
        raise Refused("give --title, --file or --base to say what to change")
    # A safeguard: nobody else's description is ever written over
    if body is not None and not opened_by_us(number):
        raise Refused(NOT_OURS)
    command = ["gh", "pr", "edit", str(number)]
    if title is not None:
        command += ["--title", title]
    if base is not None:
        command += ["--base", base]
    if body is not None:
        command += ["--body-file", "-"]
    data = None if body is None else body.encode()
    return run.repeatable(command, data=data)


def merge_method():
    """Squash where the repository allows it, else its default for us: the
    method last used, or the repository's own."""
    found = json.loads(
        run.repeatable(
            ["gh", "repo", "view", "--json"]
            + ["squashMergeAllowed,viewerDefaultMergeMethod"]
        )
    )
    if found["squashMergeAllowed"]:
        return "squash"
    return found["viewerDefaultMergeMethod"].lower()


def auto_merge_new(url, base=None):
    """Turn on auto-merge for the PR that create has just opened.

    A safeguard: nothing else turns it on, so it can't be set on a PR that was
    already there. Where it isn't turned on now, only a person can do it.
    Whether it's known to be on, and the line to print.
    """
    by_hand = "Only a person can turn it on."
    try:
        if base and base != default_branch():
            why = "the base isn't the default branch"
            return False, f"auto-merge is off: {why}. {by_hand}"
        options = ["--auto", f"--{merge_method()}"]
    except run.CommandError as error:
        return False, f"auto-merge couldn't be turned on: {error}\n{by_hand}"
    try:
        # Once only, as a second try would turn it on after the PR was created
        run.output(["gh", "pr", "merge", url, *options])
    except run.CommandError as error:
        if run.unsure(error):
            check = "Check the PR, and don't try to turn it on again."
            return False, f"auto-merge may be on: {error}\n{check}"
        return False, f"auto-merge couldn't be turned on: {error}\n{by_hand}"
    return True, "auto-merge is on"


def auto_merge_off(number):
    run.repeatable(["gh", "pr", "merge", str(number), "--disable-auto"])
    return "auto-merge is off"


def checks(number):
    """A line for each check on the head commit, with its result."""
    found = json.loads(
        run.repeatable(
            ["gh", "pr", "view", str(number), "--json", "statusCheckRollup"]
        )
    )["statusCheckRollup"]
    lines = []
    for check in found:
        # A check run has no conclusion until it completes
        result = check.get("state") or check.get("conclusion") or "not finished"
        name = check.get("context") or check.get("name")
        name = status.printable(name)
        lines.append(f"{result.lower()}: {name}")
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
        raise Refused("a comment on a file needs the commit. Add --commit.")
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


def check_fields(value, name, needed, optional=()):
    """Refuse anything but an object with the fields needed, and no others."""
    allowed = (*needed, *optional)
    fields = f"{', '.join(allowed[:-1])} and {allowed[-1]}"
    if not isinstance(value, dict):
        shape = fields
        if optional:
            shape = (
                f"{', '.join(needed)}, and optionally {' and '.join(optional)}"
            )
        raise Refused(f"{name} isn't an object with {shape}")
    missing = [key for key in needed if key not in value]
    if missing:
        raise Refused(f"{name} is missing {', '.join(missing)}")
    unknown = sorted(set(value) - set(allowed))
    if unknown:
        raise Refused(
            f"{name} has unknown fields: {', '.join(unknown)}. "
            f"Use only {fields}"
        )


def check_finding(finding):
    check_fields(finding, "a finding", ("body",), ("path", "line"))
    for key in ("path", "body"):
        if key not in finding:
            continue
        text = finding[key]
        if not isinstance(text, str) or not text.strip():
            raise Refused(f"the {key} of a finding is empty or isn't text")
    if "line" in finding:
        if type(finding["line"]) is not int or finding["line"] < 1:
            raise Refused(
                "the line of a finding must be a whole number, 1 or more"
            )
        if "path" not in finding:
            raise Refused("a finding with a line needs a path")


def parse_review(text):
    """A review's body, its findings and how many findings are open in all."""
    try:
        review = json.loads(text)
    except json.JSONDecodeError as error:
        raise Refused(f"the review file isn't valid JSON: {error}") from error
    check_fields(review, "the review", ("body", "findings", "open"))
    body, findings, remaining = (
        review["body"],
        review["findings"],
        review["open"],
    )
    if not isinstance(body, str) or not body.strip():
        raise Refused("the review's body is empty or isn't text")
    if not pr_data.OUR_REVIEW.match(body):
        raise Refused(
            "the body has to start with **Verdict, **Re-review or **Exemptions"
        )
    if not isinstance(findings, list):
        raise Refused("findings isn't a list")
    for finding in findings:
        check_finding(finding)
    if type(remaining) is not int or remaining < len(findings):
        raise Refused(
            "open is too low or isn't a whole number. "
            "Count every open finding, these included"
        )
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
            elif argument == "of-pr":
                # Only for the step log, as these name no PR otherwise
                command.add_argument(
                    "--pr", type=pr_data.pr_number, help="for the step log"
                )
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
    commands.choices["create"].add_argument(
        "--auto-merge",
        action="store_true",
        help="turn on auto-merge for the new PR, which can't be done later",
    )
    command = add("auto-merge", "turn auto-merge off", "pr")
    command.add_argument("switch", choices=("off",))
    add("checks", "print the result of each check", "pr")
    add("underway", "mark a commit as under review", "commit", "of-pr")
    command = add(
        "result", "set the status a review ends with", "commit", "of-pr"
    )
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
    add("resolve", "resolve a thread", "thread", "of-pr")
    add("reopen", "reopen a resolved thread", "thread", "of-pr")
    return parser.parse_args(argv)


def act(args):
    """Do what was asked for. Gives the lines to print, as it goes."""
    command = args.command
    if command == "view":
        yield pr_data.dumps(view(args.pr))
    elif command == "default-branch":
        yield default_branch()
    elif command == "create":
        args.url = create(args.title, read_text(args.file), args.base)
        yield args.url
        if args.auto_merge:
            args.merging, line = auto_merge_new(args.url, args.base)
            yield line
    elif command == "edit":
        body = read_text(args.file) if args.file else None
        yield edit(args.pr, args.title, body, args.base)
    elif command == "auto-merge":
        yield auto_merge_off(args.pr)
    elif command == "checks":
        yield checks(args.pr)
    elif command == "underway":
        yield underway(args.commit)
    elif command == "result":
        if args.open < 0:
            raise Refused("--open must be 0 or more")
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


def log_step(args, status, last):
    """Log what a command did. last is the last line it printed."""
    if args.command not in STEPS:
        return
    number = getattr(args, "pr", None)
    note = ""
    if args.command == "auto-merge":
        note = args.switch
    elif args.command == "underway":
        note = args.commit[:7]
    elif args.command == "result":
        note = f"{args.commit[:7]} open={args.open}"
    elif args.command == "review":
        # The line that says what the status is
        note = last if last.startswith("review status") else ""
    elif args.command == "create" and status == "done":
        found = re.search(r"/pull/(\d+)", args.url)
        number = int(found[1]) if found else None
    # Only a new PR is sure to be of the branch checked out here
    branch = None if args.command == "create" else ""
    step = STEPS[args.command]
    step_log.record(step, status, number, "", note, branch, level="info")
    merging = getattr(args, "merging", None)
    if merging is not None:
        merged = "done" if merging else "failed"
        step_log.record(
            "auto-merge", merged, number, "", "on", branch, level="info"
        )


def main(argv):
    args = parse(argv)
    last = ""
    try:
        # As it goes, so that what was posted before a failure is known
        for line in act(args):
            print(line, flush=True)
            last = line
    except (run.CommandError, Refused, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        if isinstance(error, run.CommandError) and run.unsure(error):
            print(
                "It may have gone through, so look before trying again.",
                file=sys.stderr,
            )
        log_step(args, "failed", last)
        return 1
    log_step(args, "done", last)
    return 0
