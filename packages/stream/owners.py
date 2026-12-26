"""Who owns files, so that only an owner's approval is trusted.

An owner is whoever CODEOWNERS on the default branch names for a file, or a
repository admin where it names no one. See STR013.
"""

import argparse
import re
import sys

from stream import run

DESCRIPTION = """Print who owns each path, and who gh is signed in as. Only
reads. Exits 0, or 2 if it can't tell, when nobody is to be treated as an
owner."""

# Where GitHub looks, in order. It uses the first that is there
LOCATIONS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")


def lines_of(path, *options):
    """What a GET of the repository's API gives, a line at a time."""
    command = ["gh", "api", *options, path]
    return run.repeatable(command).splitlines()


def codeowners(default):
    """The text of the default branch's CODEOWNERS, or None if it has none."""
    for location in LOCATIONS:
        try:
            found = lines_of(
                f"repos/{{owner}}/{{repo}}/contents/{location}?ref={default}",
                "-H",
                "Accept: application/vnd.github.raw+json",
            )
        except run.CommandError as error:
            if "HTTP 404" not in str(error):
                raise
            continue
        return "\n".join(found)
    return None


def rules(text):
    """The pattern and owners of each line."""
    for line in text.splitlines():
        words = line.split("#")[0].split()
        if words:
            yield words[0], words[1:]


def matches(pattern, path):
    """Whether a CODEOWNERS pattern covers a path."""
    body = pattern.strip("/")
    # A slash anywhere but at the end ties a pattern to the root
    start = "" if "/" in pattern.rstrip("/") else "(?:.*/)?"
    tokens = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}
    middle = "".join(
        tokens.get(part) or re.escape(part)
        for part in re.split(r"(\*\*/|\*\*|\*|\?)", body)
        if part
    )
    if pattern.endswith("/"):
        end = "/.*"
    elif body.endswith("/*"):
        # Only what is directly in the directory
        end = ""
    else:
        end = "(?:/.*)?"
    return re.fullmatch(start + middle + end, path) is not None


def named(text, path):
    """The owners that CODEOWNERS names for a path. The last match wins."""
    found = []
    for pattern, owners in rules(text):
        if matches(pattern, path):
            found = owners
    return found


class Owners:
    """The owners of a repository's files. Asks GitHub for each thing once."""

    def __init__(self, default):
        self.text = codeowners(default) or ""
        self.found = {}

    def members(self, name):
        """The logins that a name in CODEOWNERS stands for."""
        if name not in self.found:
            if name is None:
                logins = lines_of(
                    "repos/{owner}/{repo}/collaborators?permission=admin",
                    "--paginate",
                    "-q",
                    ".[].login",
                )
            elif not name.startswith("@") or name.endswith("[bot]"):
                # An email address can't be matched to a comment, and a bot
                # is no owner
                logins = []
            elif "/" in name:
                org, team = name[1:].split("/", 1)
                logins = lines_of(
                    f"orgs/{org}/teams/{team}/members",
                    "--paginate",
                    "-q",
                    ".[].login",
                )
            else:
                logins = [name[1:]]
            self.found[name] = {login.lower() for login in logins}
        return self.found[name]

    def of(self, path):
        """The logins, in lower case, of a path's owners."""
        names = named(self.text, path) or [None]
        return set().union(*(self.members(name) for name in names))

    def owns(self, login, paths):
        """Whether a login owns every one of the paths."""
        if not login or not paths:
            return False
        return all(login.lower() in self.of(path) for path in paths)

    def share(self, login, paths):
        """True if a login owns every path, False if none, or else the paths
        that it does own.
        """
        found = [path for path in paths if self.owns(login, [path])]
        if not found:
            return False
        return True if len(found) == len(paths) else found


def main(argv):
    parser = argparse.ArgumentParser(prog="owners.py", description=DESCRIPTION)
    parser.add_argument("paths", nargs="+", metavar="path")
    args = parser.parse_args(argv)
    try:
        default = lines_of("repos/{owner}/{repo}", "-q", ".default_branch")
        owners = Owners(default[0])
        for path in args.paths:
            logins = ", ".join(sorted(owners.of(path))) or "nobody"
            print(f"{path}: {logins}")
    except run.CommandError as error:
        print(f"Can't tell who the owners are: {error}", file=sys.stderr)
        return 2
    try:
        login = run.output(["gh", "api", "user", "-q", ".login"])
    except run.CommandError:
        # An app's token has no user
        login = "unknown"
    print(f"Signed in as: {login}")
    return 0
