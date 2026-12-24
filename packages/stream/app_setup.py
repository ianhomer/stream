"""Check the recommended setup, where the agent acts as a GitHub App.

Only reads. See docs/github-app.md.
"""

from pathlib import Path

from stream import agent, run

GUIDE = Path(__file__).resolve().parents[2] / "docs" / "github-app.md"

CODEOWNERS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")

OK, TIP, SKIP = "OK  ", "TIP ", "SKIP"


def acts_as_app():
    """Whether the gh that the agent runs is signed in as an app."""
    title = "gh acts as a GitHub App, not as you"
    try:
        login = run.output(["gh", "api", "user", "--jq", ".login"])
    except run.CommandError as error:
        # What GitHub says to an app's token, which has no user
        if "not accessible by integration" in str(error):
            return OK, title, None
        return SKIP, title, str(error)
    return TIP, title, f"gh is signed in as {login}. Start with agent-claude."


def no_login_kept():
    """Whether gh has no login of its own to fall back on."""
    title = "gh keeps no login of yours"
    try:
        gh = agent.real_gh(agent.config_dir())
        # Without the tokens, to see what gh has stored
        run.output(
            ["env", "-u", "GH_TOKEN", "-u", "GITHUB_TOKEN", gh]
            + ["auth", "status", "--hostname", "github.com"]
        )
    except agent.AgentError as error:
        return SKIP, title, str(error)
    except run.CommandError as error:
        if "not logged in" in str(error):
            return OK, title, None
        return SKIP, title, str(error)
    return TIP, title, "Run: gh auth logout --hostname github.com"


def pushes_over_https():
    title = "git pushes over HTTPS, not with your SSH key"
    try:
        url = run.output(["git", "remote", "get-url", "--push", "origin"])
    except run.CommandError as error:
        return SKIP, title, str(error)
    if url.startswith("https://github.com/"):
        return OK, title, None
    return TIP, title, "Set origin to its https://github.com/ URL."


def git_signs_in_as_app():
    title = "git signs in as the app"
    try:
        helpers = run.output(
            ["git", "config", "--get-all"]
            + ["credential.https://github.com.helper"]
        ).split("\n")
    except run.CommandError:
        helpers = []
    # The empty value stops other helpers from keeping a token
    if helpers[:1] == [""] and helpers[-1].endswith(" credential"):
        return OK, title, None
    return TIP, title, "Set the credential helper, as step 3 of the guide."


def approval_is_yours(name, rules):
    """Whether a code owner has to approve, so the app's approval won't do."""
    title = "Requires a code owner's approval"
    required = any(
        r["type"] == "pull_request"
        and r.get("parameters", {}).get("require_code_owner_review")
        and r.get("parameters", {}).get("required_approving_review_count")
        for r in rules
    )
    for path in CODEOWNERS:
        try:
            run.output(["gh", "api", f"repos/{name}/contents/{path}"])
            break
        except run.CommandError as error:
            if "HTTP 404" not in str(error):
                return SKIP, title, str(error)
    else:
        return TIP, title, "Add .github/CODEOWNERS that names you, not the app."
    if required:
        return OK, title, None
    return TIP, title, "Require 1 approval and review from Code Owners."


def report(name, rules, local):
    """Lines to print. local is whether this checkout is of the repository."""
    found = [approval_is_yours(name, rules)]
    if local:
        found = [
            acts_as_app(),
            no_login_kept(),
            pushes_over_https(),
            git_signs_in_as_app(),
        ] + found
    lines = [f"Recommended setup: the agent acts as a GitHub App ({GUIDE})"]
    for status, title, detail in found:
        lines.append(f"{status} {title}")
        if detail:
            lines.append(f"     {detail}")
    lines.append(
        "SKIP Check by hand: the app has no Administration permission and is "
        "not on the bypass list, and Actions can't approve PRs"
    )
    return lines
