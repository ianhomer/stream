"""Check the rulesets on a repository's default branch. Only reads."""

import argparse
import json
import sys

from stream import app_setup, run

DESCRIPTION = """Check the active rulesets on the default branch of the
repository, by default that of the current directory. Changes nothing. Exits 0
if all checks pass, 1 if something needs fixing, 2 if it can't check."""

# Rules that hold back a merge by being there
BLOCKING = (
    "code_quality",
    "code_scanning",
    "required_deployments",
    "workflows",
)


def has_type(rules, kind):
    return any(r["type"] == kind for r in rules)


def dismisses_stale(rules):
    return any(
        r["type"] == "pull_request"
        and r.get("parameters", {}).get("dismiss_stale_reviews_on_push")
        for r in rules
    )


def requires_status(rules, context):
    return any(
        check["context"] == context
        for r in rules
        if r["type"] == "required_status_checks"
        for check in r["parameters"]["required_status_checks"]
    )


def tests_latest_base(rules):
    """Whether a PR has to pass its checks with the latest base to merge."""
    return any(
        r["type"] == "required_status_checks"
        and r.get("parameters", {}).get("strict_required_status_checks_policy")
        for r in rules
    )


def holds_back_merges(rules):
    """Whether a PR needs any check or approval before it can merge."""
    for rule in rules:
        parameters = rule.get("parameters", {})
        if (
            rule["type"] in BLOCKING
            or parameters.get("required_status_checks")
            or parameters.get("required_approving_review_count")
        ):
            return True
    return False


def recommend_rules(rules, url):
    """Lines on rules that are recommended, but don't fail the check."""
    title = "Requires checks to pass with the latest base"
    if tests_latest_base(rules):
        return [f"OK   {title}"]
    return [
        f"TIP  {title}",
        "     Without this, two PRs that each pass can break the branch "
        "together.",
        "     Recommended: tick 'Require branches to be up to date before "
        "merging'",
        f"     in {url}/settings/rules",
        "     A PR that falls behind then waits until someone updates its "
        "branch, which",
        "     auto-merge doesn't do, and has it reviewed again.",
    ]


def check(rules):
    """A (passed, title, how to fix) tuple for each check."""
    return [
        (
            holds_back_merges(rules),
            "Requires a check or an approval to merge",
            "Without one, a PR can merge as soon as it is opened. Require the "
            "checks below.",
        ),
        (
            has_type(rules, "pull_request"),
            "Requires a pull request before merging",
            "Tick 'Require a pull request before merging'.",
        ),
        (
            dismisses_stale(rules),
            "Dismisses stale approvals on new commits",
            "Under the pull request rule, tick 'Dismiss stale pull request "
            "approvals when new commits are pushed'.",
        ),
        (
            requires_status(rules, "review"),
            "Requires the review status check to pass",
            "Tick 'Require status checks to pass' and add the check 'review'.",
        ),
        (
            requires_status(rules, "lint"),
            "Requires the lint check to pass",
            "Tick 'Require status checks to pass' and add the check 'lint'. "
            "Add a CI job named 'lint' first if there is none, or every merge "
            "is blocked.",
        ),
        (
            requires_status(rules, "test"),
            "Requires the test check to pass",
            "Tick 'Require status checks to pass' and add the check 'test'. "
            "Add a CI job named 'test' first if there is none, or every merge "
            "is blocked.",
        ),
        (
            has_type(rules, "required_signatures"),
            "Requires signed commits",
            "Tick 'Require signed commits'.",
        ),
    ]


def recommend(settings, url):
    """Lines on settings that are recommended, but don't fail the check."""
    wanted = [
        (
            "allow_auto_merge",
            True,
            "Allows auto-merge",
            "tick 'Allow auto-merge'",
        ),
        (
            "allow_squash_merge",
            True,
            "Allows squash merging",
            "tick 'Allow squash merging'",
        ),
        (
            "allow_merge_commit",
            False,
            "Has merge commits disabled",
            "untick 'Allow merge commits'",
        ),
        (
            ("squash_merge_commit_title", "squash_merge_commit_message"),
            ("PR_TITLE", "BLANK"),
            "Uses the PR title for squashed commits",
            "set the default commit message for squash merging to 'Pull "
            "request title'",
        ),
        (
            "delete_branch_on_merge",
            True,
            "Deletes branches once merged",
            "tick 'Automatically delete head branches'",
        ),
    ]
    lines = []
    for keys, value, title, how in wanted:
        if isinstance(keys, tuple):
            found = tuple(settings.get(key) for key in keys)
            hidden = None in found
        else:
            found = settings.get(keys)
            hidden = found is None
        # GitHub leaves a setting out for those who may not see it
        if hidden:
            lines.append(f"SKIP {title}: not visible with your access")
        elif found == value:
            lines.append(f"OK   {title}")
        else:
            lines += [
                f"TIP  {title}",
                f"     Recommended: {how} in {url}/settings",
            ]
    return lines


def report(name, branch, url, rules, settings):
    """The lines to print and the exit code."""
    lines = [f"Rulesets on {branch} of {name}"]
    failed = 0
    for passed, title, fix in check(rules):
        if passed:
            lines.append(f"OK   {title}")
        else:
            lines += [f"FIX  {title}", f"     {fix}"]
            failed = 1
    if failed:
        lines += [
            f"Fix these in an Active ruleset that targets {branch}. Create one "
            "if there",
            "is none, or set it to Active if it is Disabled or Evaluate.",
            f"{url}/settings/rules",
        ]
    lines += recommend_rules(rules, url) + recommend(settings, url)
    return lines, failed


def fetch(repo=None):
    """The repository's name, default branch, URL, rules and settings."""
    view = ["gh", "repo", "view"] + ([repo] if repo else [])
    info = json.loads(
        run.repeatable(view + ["--json", "nameWithOwner,defaultBranchRef,url"])
    )
    name = info["nameWithOwner"]
    branch = info["defaultBranchRef"]["name"]
    # The rules that apply to the branch, from active rulesets only, a line each
    found = run.repeatable(
        ["gh", "api", "--paginate", f"repos/{name}/rules/branches/{branch}"]
        + ["--jq", ".[]"]
    )
    rules = [json.loads(line) for line in found.splitlines()]
    settings = json.loads(run.repeatable(["gh", "api", f"repos/{name}"]))
    return name, branch, info["url"], rules, settings


def main(argv):
    parser = argparse.ArgumentParser(
        prog="branch-rules.py", description=DESCRIPTION
    )
    parser.add_argument("repo", nargs="?", metavar="owner/repo")
    args = parser.parse_args(argv)
    try:
        found = fetch(args.repo)
    except run.CommandError as error:
        print(error, file=sys.stderr)
        return 2
    lines, code = report(*found)
    name, rules = found[0], found[3]
    # The sign-ins are of this checkout, so skip them for a named repository
    lines += app_setup.report(name, rules, local=args.repo is None)
    print("\n".join(lines))
    return code
