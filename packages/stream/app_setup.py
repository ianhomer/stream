"""Check the recommended setup, where the agent acts as a GitHub App.

Only reads. See docs/github-app.md.
"""

import json
import os
from pathlib import Path

from stream import agent, owners, run

GUIDE = Path(__file__).resolve().parents[2] / "docs" / "github-app.md"

OK, TIP, SKIP = "OK  ", "TIP ", "SKIP"

ACTS_AS_APP = "gh acts as a GitHub App, not as you"
NO_LOGIN = "gh keeps no login of yours"
GIT_SIGN_IN = "git signs in as the app, or pushes over SSH as you"

UNSCOPED_KEY = "credential.helper"
SCOPED_KEY = "credential.https://github.com.helper"
SCOPE_HELPER = (
    "Remove stream-agent from credential.helper, and set it on "
    "credential.https://github.com.helper, as step 3 of the guide."
)

# What GitHub starts an app's installation token with. A person's starts
# otherwise, such as with ghp_, gho_, ghu_ or github_pat_
APP_TOKEN = "ghs_"

LOGOUT = "Run: gh auth logout --hostname github.com"

# How gh auth status ends the line for a login that it takes from a variable
FROM_ENVIRONMENT = ("(GH_TOKEN)", "(GITHUB_TOKEN)")

# How it starts the line for each login, whether or not it could use it
LOGIN_LINES = ("Logged in to", "Failed to log in", "Timeout trying to log in")


class Unlisted(Exception):
    """GitHub didn't say who is in a team."""


def acts_as_app():
    """Whether the gh that the agent runs is signed in as an app."""
    title = ACTS_AS_APP
    try:
        login = run.repeatable(["gh", "api", "user", "--jq", ".login"])
    except run.CommandError as error:
        # What GitHub says to an app's token, which has no user
        if "not accessible by integration" in str(error):
            return OK, title, None
        return SKIP, title, str(error)
    return TIP, title, f"gh is signed in as {login}. See step 4 of the guide."


def app_permissions():
    """The permissions requested by the app that gh is signed in as. Its
    installation lacks any that were added but not yet accepted.

    Only reads, and uses gh's token, so it needs no private key.
    """
    # A query, which is the one way an app's token can ask who it is
    login = run.repeatable(
        ["gh", "api", "graphql", "-f", "query=query{viewer{login}}"]
        + ["--jq", ".data.viewer.login"]
    )
    slug = login.removesuffix("[bot]")
    if slug == login:
        raise agent.AgentError(f"gh is signed in as {login}, not as an app")
    found = run.repeatable(
        ["gh", "api", f"apps/{slug}", "--jq", ".permissions"]
    )
    return json.loads(found)


def only_from_environment(status):
    """Whether every login that gh reports came from a variable, so that none
    is stored. A wrapper that stands in for gh can set one again."""
    logins = [
        line.rstrip()
        for line in status.splitlines()
        if any(start in line for start in LOGIN_LINES)
    ]
    return bool(logins) and all(
        line.endswith(FROM_ENVIRONMENT) for line in logins
    )


def no_login_kept():
    """Whether gh has no login of its own to fall back on."""
    title = NO_LOGIN
    try:
        gh = agent.real_gh(agent.config_dir())
        # Without the tokens, to see what gh has stored
        status = run.output(
            ["env", "-u", "GH_TOKEN", "-u", "GITHUB_TOKEN", gh]
            + ["auth", "status", "--hostname", "github.com"]
        )
    except agent.AgentError as error:
        return SKIP, title, str(error)
    except run.CommandError as error:
        found = error.output.decode("utf-8", "replace") + str(error)
        if "not logged in" in str(error) or only_from_environment(found):
            return OK, title, None
        # A login that's stored, but that gh can't use just now
        if "Failed to log in" in str(error):
            return TIP, title, LOGOUT
        return SKIP, title, str(error)
    if only_from_environment(status):
        return OK, title, None
    return TIP, title, LOGOUT


def is_ssh(url):
    """Whether git uses SSH for the URL, including as host:path."""
    if "://" in url:
        return url.startswith("ssh://")
    return ":" in url.split("/")[0]


def credential_helpers():
    """The helpers git has for github.com, as (key, value), in order."""
    try:
        # Each as key, newline, value and a null, in the order git reads them
        found = run.output(
            ["git", "config", "--null", "--get-regexp"]
            + [r"^credential\.(https://github\.com\.)?helper$"]
        )
    except run.CommandError:
        return []
    entries = [e.partition("\n") for e in found.split("\0") if e]
    return [(key, value) for key, _, value in entries]


def gets_app_token(url):
    """Whether git's credential helpers give it an app's token for the URL.

    Asks them as a push does, but with no prompting, and without telling them
    to store or erase anything. The token goes no further than here, and nor
    does an error, as a helper may quote a secret in one.
    """
    quiet = dict(
        os.environ,
        GIT_TERMINAL_PROMPT="0",
        # Empty, so that git uses neither core.askPass nor SSH_ASKPASS
        GIT_ASKPASS="",
        # Git Credential Manager would open a window
        GCM_INTERACTIVE="never",
    )
    try:
        found = run.output(
            ["git", "credential", "fill"],
            data=f"url={url}\n\n".encode(),
            env=quiet,
        )
    except run.CommandError:
        return False
    password = f"password={APP_TOKEN}"
    return any(line.startswith(password) for line in found.split("\n"))


def git_signs_in_as_app():
    title = GIT_SIGN_IN
    helpers = credential_helpers()
    # git would ask an unscoped helper for every host, even when pushing to
    # origin over SSH
    if any("stream-agent" in v for k, v in helpers if k == UNSCOPED_KEY):
        return TIP, title, SCOPE_HELPER
    try:
        url = run.output(["git", "remote", "get-url", "--push", "origin"])
    except run.CommandError as error:
        return SKIP, title, str(error)
    # Pushing as yourself is fine, as the app still opens the PR
    if is_ssh(url):
        return OK, title, None
    if not url.startswith("https://github.com/"):
        return TIP, title, "Set origin to an SSH or https://github.com/ URL."
    keys = [key for key, _ in helpers]
    helpers = [value for _, value in helpers]
    # An empty value drops the helpers before it, such as one that would keep
    # a token after it expires. git then asks each of the rest in turn
    if "" in helpers:
        last = len(helpers) - 1 - helpers[::-1].index("")
        first = helpers[last + 1 : last + 2]
        # Ours needs no run. Any other is judged by what git gets from it, but
        # only where git won't ask it for other hosts too
        if first and (
            first[0].endswith("stream-agent credential")
            or (keys[last + 1] == SCOPED_KEY and gets_app_token(url))
        ):
            return OK, title, None
    return TIP, title, "Set the credential helper, as step 3 of the guide."


def deciding_rules(rules):
    """The rules that can be the last match for a file: the last "*" and those
    after it. None where there is no "*".
    """
    stars = [
        index for index, (pattern, _) in enumerate(rules) if pattern == "*"
    ]
    return rules[stars[-1] :] if stars else []


def owns_everything(rules):
    """Whether every file has an owner who can be one. Takes the deciding rules.
    Doesn't ask who is in a team.
    """
    return bool(rules) and all(
        any(owners.can_own(name) for name in names) for _, names in rules
    )


def no_members(rules, found):
    """The names on each line that stands for nobody, such as an empty team.
    Asks for every name, as ownership checks do, so raises Unlisted if it can't
    list one, even beside a user.
    """
    nobody = []
    for _, names in rules:
        logins = set()
        for name in names:
            try:
                logins |= found.members(name)
            except run.CommandError as error:
                raise Unlisted(f"{name}: {error}") from error
        if not logins:
            nobody += names
    return list(dict.fromkeys(nobody))


def teams_only(rules):
    """The teams on each line that names no user, so only a lookup can check
    it.
    """
    found = []
    for _, names in rules:
        usable = [name for name in names if owners.can_own(name)]
        if all("/" in name for name in usable):
            found += usable
    return list(dict.fromkeys(found))


def approval_is_yours(name, rules):
    """Whether a code owner has to approve, so the app's approval won't do."""
    title = "Requires a code owner's approval"
    required = any(
        r["type"] == "pull_request"
        and r.get("parameters", {}).get("require_code_owner_review")
        and r.get("parameters", {}).get("required_approving_review_count")
        for r in rules
    )
    try:
        location, text = owners.codeowners(repo=name)
    except run.CommandError as error:
        return SKIP, title, str(error)
    text = text or ""
    bad = owners.unreadable(text)
    if bad:
        found = "; ".join(f"line {number}: {line!r}" for number, line in bad)
        return (
            TIP,
            title,
            f"Nobody counts as an owner, as the agent can't read CODEOWNERS "
            f"{found}. Change what it can't read on the default branch.",
        )
    teams = agent.team_owners(agent.config_dir())
    found = owners.Owners(None, (location, text), teams)
    lines = deciding_rules(found.rules)
    if not owns_everything(lines):
        return (
            TIP,
            title,
            "Give each line in CODEOWNERS an @user or @team that isn't a bot, "
            "and have a '*' line.",
        )
    require = (
        "Require 1 approval and review from Code Owners in a ruleset on the "
        "default branch."
    )
    try:
        # A team is only asked about where lookups are on
        nobody = no_members(lines, found) if teams else []
    except Unlisted as error:
        detail = (
            f"Can't tell who the owners are, as GitHub didn't list {error}. "
            "Check that the team exists. Listing it needs permission to read "
            "the organisation's members."
        )
        if required:
            return SKIP, title, detail
        return TIP, title, f"{detail} {require}"
    unchecked = [] if teams else teams_only(lines)
    if unchecked:
        # GitHub assigns no owner for a team that's missing or can't write
        detail = (
            f"Didn't check {', '.join(unchecked)}, as teams aren't looked up. "
            "Check that each exists, has write access and has a member. To "
            "look up members, run install.py --team-owners, with --mode "
            "standalone if that's how you installed, and give the app Members: "
            "Read-only."
        )
        if required:
            return SKIP, title, detail
        return TIP, title, f"{detail} {require}"
    if nobody:
        return (
            TIP,
            title,
            f"Some files have no owner, as GitHub lists nobody in "
            f"{', '.join(nobody)}. Add a member, or name another owner in "
            "CODEOWNERS.",
        )
    if required:
        return OK, title, None
    return TIP, title, require


def report(name, rules, local):
    """Lines to print. local is whether this checkout is of the repository."""
    found = [approval_is_yours(name, rules)]
    if local:
        found = [
            acts_as_app(),
            no_login_kept(),
            git_signs_in_as_app(),
        ] + found
    else:
        why = (
            "Run the check from a checkout of it, without naming it, in the "
            "agent's session."
        )
        found = [
            (SKIP, title, why) for title in (ACTS_AS_APP, NO_LOGIN, GIT_SIGN_IN)
        ] + found
    lines = [f"Recommended setup: the agent acts as a GitHub App ({GUIDE})"]
    for status, title, detail in found:
        lines.append(f"{status} {title}")
        if detail:
            lines.append(f"     {detail}")
    try:
        protect = agent.config(agent.config_dir()).get("protect_workflows")
    except agent.AgentError as error:
        lines += [f"{TIP} Your settings can be read", f"     {error}"]
        # It may have asked for protection, so check for it
        protect = True
    denied = "Administration or Workflows" if protect else "Administration"
    lines.append(
        f"SKIP Check by hand that: the app has no {denied} permission; it "
        "isn't on the bypass list; Actions can't approve PRs; and no Actions "
        "secret holds a personal access token of yours"
    )
    return lines
