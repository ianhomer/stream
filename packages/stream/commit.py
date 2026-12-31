"""Commit what an agent has staged, marked as an agent's work.

The mark is a co-author trailer. It's information only, as anyone can write
one, so nothing may trust it.
"""

import os
import sys

from stream import run

USAGE = """usage: commit.py [git commit arguments]

Run git commit, adding a Co-authored-by trailer that marks the commit as an
agent's. It names the GitHub App that gh is signed in as, else no account."""

# No account can have an address at .invalid
NO_ACCOUNT = "AI agent <agent@agent.invalid>"


def app_identity():
    """The app that gh is signed in as, as a co-author, or None if it's not
    signed in as an app."""
    # A query, which is the one way an app's token can ask who it is
    found = run.repeatable(
        ["gh", "api", "graphql", "-f", "query=query{viewer{login databaseId}}"]
        + ["--jq", '.data.viewer | "\\(.databaseId) \\(.login)"']
    )
    number, _, login = found.partition(" ")
    if not (number.isdigit() and login.endswith("[bot]")):
        return None
    # The address that GitHub links to the app's account
    return f"{login} <{number}+{login}@users.noreply.github.com>"


def co_author():
    try:
        return app_identity() or NO_ACCOUNT
    except run.CommandError as error:
        # Marked all the same, which matters more than naming the app
        print(
            "commit.py: couldn't ask who gh is signed in as, so the trailer "
            f"names no account: {error}",
            file=sys.stderr,
        )
        return NO_ACCOUNT


def main(argv):
    if argv[:1] in (["-h"], ["--help"]):
        print(USAGE)
        return 0
    trailer = f"Co-authored-by: {co_author()}"
    # Before the arguments, which may end with -- and paths
    command = ["git", "commit", "--trailer", trailer, *argv]
    sys.stdout.flush()
    # git takes over, so that hooks and signing run as they would without this
    os.execvp("git", command)
