"""Who owns files, so that only an owner's approval is trusted.

An owner is whoever CODEOWNERS on the default branch names for a file, or a
repository admin where it names no one. Where a line of CODEOWNERS can't be
read, nobody is an owner. See STR029.
"""

import argparse
import re
import sys

from stream import agent, run

DESCRIPTION = """Print who owns each path, and who gh is signed in as.
With --by, say instead whether those logins between them own every file
concerned.

Only reads. Exit codes:
  0  they do, or without --by, the owners were printed
  1  they don't
  2  it can't tell, so treat nobody as an owner

A team stands for nobody unless install.py --team-owners turned lookups on."""

# Where GitHub looks, in order. It uses the first that's there
LOCATIONS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")

NOT_LOOKED_UP = (
    "Not looked up, so their members don't count: {}. To count them, run "
    "install.py --team-owners, with --mode standalone if that's how you "
    "installed, and give the app Members: Read-only."
)

# A user, team, app or email address
OWNER = re.compile(r"@[\w.-]+(/[\w.-]+)?(\[bot\])?|[^@\s#]+@[^@\s#]+")


class Unreadable(Exception):
    """CODEOWNERS has a line that we can't be sure how GitHub reads."""


def lines_of(path, *options):
    """What a GET of the repository's API gives, a line at a time."""
    command = ["gh", "api", *options, path]
    return run.repeatable(command).splitlines()


def codeowners(default=None, repo="{owner}/{repo}"):
    """Where the default branch's CODEOWNERS is and its text, or where one
    would go and None. repo is this checkout's unless named.
    """
    ref = f"?ref={default}" if default else ""
    for location in LOCATIONS:
        try:
            # Whole, as lines_of also breaks on characters that rules refuses
            text = run.repeatable(
                [
                    "gh",
                    "api",
                    "-H",
                    "Accept: application/vnd.github.raw+json",
                    f"repos/{repo}/contents/{location}{ref}",
                ]
            )
        except run.CommandError as error:
            if "HTTP 404" not in str(error):
                raise
            continue
        return location, text
    return LOCATIONS[0], None


def readable(pattern, owners):
    """Whether we know how GitHub reads a line.

    It skips a line with invalid syntax, and doesn't say what it does with all
    that gitignore allows. A wrong guess could give a file to the wrong owner.
    """
    return (
        all(word.isprintable() for word in [pattern, *owners])
        # Escapes, ranges, and a "#" that doesn't start a comment
        and not any(character in pattern for character in "\\[]#")
        and not pattern.startswith("!")
        # git and its documentation differ on this
        and "***" not in pattern
        # We aren't sure how GitHub reads these
        and "//" not in pattern
        and pattern != "/"
        and all(OWNER.fullmatch(owner) for owner in owners)
    )


def can_own(name):
    """Whether a name in CODEOWNERS can stand for anyone here. An email address
    can't be matched to a comment, and a bot is no owner.
    """
    return name.startswith("@") and not name.endswith("[bot]")


def words_of(text):
    """The number, text and words of each line, without its comment."""
    for number, line in enumerate(text.split("\n"), 1):
        line = line.removesuffix("\r")
        words = re.findall(r"[^ \t]+", line)
        for index, word in enumerate(words):
            if word.startswith("#"):
                del words[index:]
                break
        if words:
            yield number, line, words


def unreadable(text):
    """The number and text of each line that we can't be sure of."""
    return [
        (number, line.strip())
        for number, line, words in words_of(text)
        if not readable(words[0], words[1:])
    ]


def rules(text):
    """The pattern and owners of each line."""
    for number, line, words in words_of(text):
        if not readable(words[0], words[1:]):
            raise Unreadable(
                f"can't read line {number} of CODEOWNERS: {line.strip()!r}. "
                "Change it on the default branch."
            )
        yield words[0], words[1:]


def matches(pattern, path):
    """Whether a CODEOWNERS pattern covers a path."""
    # A "**" that is only part of a name is an ordinary "*"
    body = "/".join(
        part if part == "**" else re.sub(r"\*+", "*", part)
        for part in pattern.strip("/").split("/")
    )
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
    elif pattern == "/*" or body.endswith("/*"):
        # Only what's directly in the directory
        end = ""
    else:
        end = "(?:/.*)?"
    return re.fullmatch(start + middle + end, path) is not None


def named(lines, path):
    """The owners that CODEOWNERS names for a path. The last match wins."""
    found = []
    for pattern, owners in lines:
        if matches(pattern, path):
            found = owners
    return found


class Owners:
    """The owners of a repository's files. Asks GitHub for each thing once."""

    def __init__(self, default, found=None, teams=False):
        """found is what codeowners() gave, for a caller that has asked it.
        teams is whether to look up who is in a team.
        """
        self.teams = teams
        self.location, text = found or codeowners(default)
        # Read every line now, so that a bad one stops any answer
        self.rules = list(rules(text or ""))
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
            elif not can_own(name) or ("/" in name and not self.teams):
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
        names = named(self.rules, path) or [None]
        return set().union(*(self.members(name) for name in names))

    def skipped(self, paths):
        """The teams named for the paths that aren't looked up."""
        if self.teams:
            return []
        return sorted(
            {
                name
                for path in paths
                for name in named(self.rules, path)
                if "/" in name and can_own(name)
            }
        )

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

    def missing(self, logins, paths):
        """The paths that none of the logins owns."""
        return [
            path
            for path in paths
            if not any(self.owns(login, [path]) for login in logins)
        ]


def pr_files(number):
    """The files a PR changes, with the old name of each one it renames."""
    return lines_of(
        f"repos/{{owner}}/{{repo}}/pulls/{number}/files",
        "--paginate",
        "-q",
        ".[] | .filename, (.previous_filename // empty)",
    )


def concerned(owners, paths, number=None, no_file=False):
    """The files that an approval needs an owner of."""
    found = list(paths)
    if number is not None:
        found += pr_files(number)
    if no_file:
        # What covers no file needs an owner of CODEOWNERS
        found.append(owners.location)
    return list(dict.fromkeys(found))


def verdict(owners, logins, paths):
    """Whether the logins count for the paths, and lines that say why."""
    if not paths:
        return False, ["doesn't count: no file to own"]
    missing = owners.missing(logins, paths)
    if not missing:
        return True, ["counts"]
    lines = ["doesn't count, as none of them owns:"]
    for path in missing:
        found = ", ".join(sorted(owners.of(path))) or "nobody"
        lines.append(f"{path}: owned by {found}")
    return False, lines


def main(argv):
    parser = argparse.ArgumentParser(
        prog="owners.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("paths", nargs="*", metavar="path")
    parser.add_argument(
        "--by",
        action="append",
        metavar="login",
        help="who said it; repeat for each",
    )
    parser.add_argument(
        "--pr", type=int, metavar="number", help="add the PR's files"
    )
    parser.add_argument(
        "--no-file",
        action="store_true",
        help="it covers something that isn't a file",
    )
    args = parser.parse_args(argv)
    if not (args.paths or args.pr is not None or args.no_file):
        parser.error("give a path, --pr or --no-file")
    try:
        default = lines_of("repos/{owner}/{repo}", "-q", ".default_branch")
        teams = agent.team_owners(agent.config_dir())
        owners = Owners(default[0], teams=teams)
        paths = concerned(owners, args.paths, args.pr, args.no_file)
        skipped = owners.skipped(paths)
        note = [NOT_LOOKED_UP.format(", ".join(skipped))] if skipped else []
        if args.by:
            counts, lines = verdict(owners, args.by, paths)
            print("\n".join(lines + note))
            return 0 if counts else 1
        for path in paths:
            logins = ", ".join(sorted(owners.of(path))) or "nobody"
            print(f"{path}: {logins}")
        for line in note:
            print(line)
    except (run.CommandError, Unreadable) as error:
        print(f"Can't tell who the owners are: {error}", file=sys.stderr)
        return 2
    try:
        login = run.output(["gh", "api", "user", "-q", ".login"])
    except run.CommandError:
        # An app's token has no user
        login = "unknown"
    print(f"Signed in as: {login}")
    return 0
