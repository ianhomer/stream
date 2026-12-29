"""GitHub stacked PRs, with the gh-stack extension.

The skills use this in place of the extension's own commands. It runs only the
pinned build, and only to link, check out, rebase and push. It can't merge a
stack. See docs/decisions/STR032.
"""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

from stream import pr_actions, pr_data, run, step_log, who_wrote

DESCRIPTION = """Work with GitHub stacked PRs. Run it in the worktree of a
branch in the stack. Only rebase and push rewrite a stack's branches, and never
the default branch. Where GitHub stacks can't be used, link and checkout say
why, change nothing and exit 0."""

# The pinned version of the extension, and the checksum of each build
MANIFEST = Path(__file__).with_name("gh-stack.json")

REMOTE = "origin"

# Exit code that the extension gives when a rebase stops at a conflict
CONFLICT = 3


class Refused(Exception):
    """What was asked for isn't safe to do, or can't be done here."""


class Unavailable(Exception):
    """GitHub stacks can't be used here, so PRs stay as plain branches."""


def manifest():
    return json.loads(MANIFEST.read_text())


def extension_name():
    return manifest()["repository"].split("/")[-1]


def binary():
    """Where gh puts the extension, and runs it from."""
    data = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    name = extension_name()
    return Path(data) / "gh" / "extensions" / name / name


def is_pinned():
    """Whether the installed build is one that the manifest lists."""
    try:
        found = hashlib.sha256(binary().read_bytes()).hexdigest()
    except FileNotFoundError:
        return False
    return found in manifest()["sha256"].values()


def remove_command():
    return f"gh extension remove {extension_name().removeprefix('gh-')}"


def require_extension():
    """Stop unless the installed extension is the pinned build."""
    if is_pinned():
        return
    version = manifest()["version"]
    if binary().exists():
        raise Unavailable(
            f"{binary()} isn't the pinned {version}. To use it, run "
            f"{remove_command()}, then this script's install command."
        )
    raise Unavailable(
        "the gh-stack extension isn't installed. To use it, run this "
        "script's install command."
    )


def extension(*args):
    """Run a command of the extension, if it's the pinned build."""
    require_extension()
    env = dict(os.environ, GH_STACK_NO_UPDATE_NOTIFIER="1")
    # So that a push updates every branch or none of them
    env.pop("GH_STACK_NO_ATOMIC", None)
    return run.output(["gh", "stack", *args], env=env, limit=run.TRANSFER_LIMIT)


def install():
    """Install the pinned version, and check what was downloaded."""
    pinned = manifest()
    if is_pinned():
        return f"{extension_name()} {pinned['version']} is already installed"
    if binary().exists():
        raise Refused(
            f"another build is installed. Run {remove_command()}, then "
            "install again."
        )
    run.output(
        ["gh", "extension", "install", pinned["repository"]]
        + ["--pin", pinned["version"]],
        limit=run.TRANSFER_LIMIT,
    )
    if not is_pinned():
        run.output(remove_command().split())
        raise Refused(
            "what was downloaded doesn't match the pinned checksum, so it "
            "was removed"
        )
    return f"installed {extension_name()} {pinned['version']}"


def stacks(number):
    """The stack that a PR is in, as a list with one or none."""
    path = f"repos/{{owner}}/{{repo}}/stacks?pull_request={number}"
    try:
        return json.loads(run.repeatable(["gh", "api", path]))
    except run.CommandError as error:
        # What GitHub gives where a repository has no stacked PRs
        if "HTTP 404" not in str(error):
            raise
        raise Unavailable("this repository has no stacked PRs") from error


def show(number):
    try:
        return pr_data.dumps(stacks(number))
    except Unavailable:
        return "[]"


def link(numbers):
    """Stack open PRs that already chain, listed from the bottom up."""
    if len(numbers) < 2:
        raise Refused("give two or more PRs, from the bottom up")
    require_extension()
    existing = stacks(numbers[0])
    found = [pr_actions.view(number) for number in numbers]
    for pr in found:
        if pr["state"] != "OPEN" or pr["isCrossRepository"]:
            raise Refused(f"PR {pr['number']} is closed or from a fork")
    # So that linking never points a PR at another base
    for below, above in zip(found, found[1:]):
        if above["baseRefName"] != below["headRefName"]:
            raise Refused(
                f"PR {above['number']} isn't based on the branch of "
                f"PR {below['number']}"
            )
    options = ["--remote", REMOTE]
    if existing:
        stack = existing[0]
        if stack["pull_requests"][-1]["number"] != numbers[0]:
            raise Refused(
                f"PR {numbers[0]} isn't at the top of its stack, and a stack "
                "can't branch"
            )
        args = [str(stack["number"]), *map(str, numbers[1:])]
    else:
        options += ["--base", found[0]["baseRefName"]]
        args = list(map(str, numbers))
    extension("link", *options, *args)
    return "linked " + ", ".join(f"PR {number}" for number in numbers)


def checkout(number):
    """Track a PR's stack locally, as GitHub has it now."""
    require_extension()
    try:
        # What was tracked before may be out of date, and would be refused
        extension("unstack", "--local")
    except run.CommandError:
        pass
    extension("checkout", str(number))
    return f"tracking the stack of PR {number}"


def has_had(branch, commit):
    """Whether the local branch has, or has had, this commit."""
    ref = f"refs/heads/{branch}"
    tips = [run.output(["git", "rev-parse", ref])]
    tips += run.output(["git", "log", "-g", "--format=%H", ref]).split()
    return not run.output(
        ["git", "rev-list", "--max-count=1", commit, "--not", *tips]
    )


def has_ref(ref):
    found = run.output(["git", "for-each-ref", "--format=%(refname)", ref])
    return ref in found.splitlines()


def check_authors(numbers):
    asked = []
    for number in numbers:
        try:
            lines, code = who_wrote.check(number)
        except who_wrote.CantTell as error:
            lines, code = [f"PR {number}: {error}"], 2
        if code:
            asked += lines
    if asked:
        raise Refused(
            "\n".join(asked)
            + "\nAsk the user about these commits. If they agree to them "
            "being rewritten, add --authors-agreed."
        )


def check_rewrite(authors_agreed):
    """Refuse a rewrite that could lose commits, or run someone else's.

    The extension leases each branch against what it has just fetched, so its
    lease doesn't protect commits that someone else pushed before then. A
    commit that the remote branch has and the local one never had is one of
    those.
    """
    view = json.loads(extension("view", "--json"))
    active = [
        branch
        for branch in view["branches"]
        if not (branch["isMerged"] or branch["isQueued"])
    ]
    names = [branch["name"] for branch in active]
    default = pr_actions.default_branch()
    if default in names:
        raise Refused(
            f"the stack has {default}, the default branch, as one of its "
            "branches, so it can't be rewritten"
        )
    run.repeatable(
        ["git", "fetch", "--prune", REMOTE], limit=run.TRANSFER_LIMIT
    )
    unseen = []
    for name in names:
        tracking = f"refs/remotes/{REMOTE}/{name}"
        if not has_ref(tracking):
            continue
        if not has_ref(f"refs/heads/{name}"):
            unseen.append(f"{name} has no local branch")
        elif not has_had(name, tracking):
            unseen.append(f"{REMOTE}/{name} has commits that {name} never had")
    if unseen:
        raise Refused(
            "\n".join(unseen) + "\nBring each branch up to date first."
        )
    if not authors_agreed:
        check_authors(
            [
                branch["pr"]["number"]
                for branch in active
                if branch.get("pr") and branch["pr"]["state"] == "OPEN"
            ]
        )


def rebase(
    upstack=False,
    no_trunk=False,
    resume=False,
    abort=False,
    authors_agreed=False,
):
    """Rebase the stack's local branches, each onto the one below."""
    if resume or abort:
        extension("rebase", "--continue" if resume else "--abort")
        return "rebase continued" if resume else "rebase aborted"
    check_rewrite(authors_agreed)
    options = ["--remote", REMOTE]
    options += ["--upstack"] if upstack else []
    options += ["--no-trunk"] if no_trunk else []
    extension("rebase", *options)
    return "rebased. Verify each branch it moved, then push."


def push(authors_agreed=False):
    """Push every open branch of the stack, with --force-with-lease."""
    check_rewrite(authors_agreed)
    extension("push", "--remote", REMOTE)
    return "pushed the stack's branches"


def parse(argv):
    parser = argparse.ArgumentParser(
        prog="stack.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    commands = parser.add_subparsers(
        dest="command", required=True, metavar="command"
    )

    def add(name, about):
        return commands.add_parser(name, help=about, description=about)

    add("install", "install the pinned gh-stack extension")
    add("show", "print the stack a PR is in").add_argument(
        "pr", type=pr_data.pr_number
    )
    add("link", "stack open PRs, from the bottom up").add_argument(
        "prs", type=pr_data.pr_number, nargs="+"
    )
    add("checkout", "track a PR's stack locally").add_argument(
        "pr", type=pr_data.pr_number
    )
    rebasing = add("rebase", "rebase each branch onto the one below")
    rebasing.add_argument(
        "--upstack", action="store_true", help="only from this branch up"
    )
    rebasing.add_argument(
        "--no-trunk", action="store_true", help="leave the bottom where it is"
    )
    resume = rebasing.add_mutually_exclusive_group()
    resume.add_argument("--continue", dest="resume", action="store_true")
    resume.add_argument("--abort", action="store_true")
    pushing = add("push", "push the stack with --force-with-lease")
    for each in (rebasing, pushing):
        each.add_argument(
            "--authors-agreed",
            action="store_true",
            help="the user agreed to rewrite others' commits",
        )
    return parser.parse_args(argv)


def act(args):
    command = args.command
    if command == "install":
        return install()
    if command == "show":
        return show(args.pr)
    if command == "link":
        return link(args.prs)
    if command == "checkout":
        return checkout(args.pr)
    if command == "rebase":
        return rebase(
            args.upstack,
            args.no_trunk,
            args.resume,
            args.abort,
            args.authors_agreed,
        )
    return push(args.authors_agreed)


def main(argv):
    args = parse(argv)
    number = getattr(args, "pr", "")
    step = f"stack-{args.command}"
    # What only reads isn't worth a line
    level = "debug" if args.command == "show" else "info"
    outcome, code = "done", 0
    try:
        print(act(args))
    except Unavailable as reason:
        # Not a failure to link or check out, as plain branches still work
        if args.command in ("link", "checkout"):
            print(f"Nothing done, so carry on without a GitHub stack: {reason}")
        else:
            print(f"stack.py: {reason}", file=sys.stderr)
            outcome, code = "failed", 1
    except (Refused, run.CommandError, OSError, ValueError, KeyError) as e:
        print(f"stack.py: {e}", file=sys.stderr)
        outcome, code = "failed", 1
        if getattr(e, "code", None) == CONFLICT:
            code = CONFLICT
    step_log.record(step, outcome, number, level=level)
    return code
