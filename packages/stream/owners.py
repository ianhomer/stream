"""Read CODEOWNERS, for /check stream to tell whether a code owner's approval
covers every file. See STR031.
"""

import re

from stream import run

# Where GitHub looks, in order. It uses the first that's there
LOCATIONS = (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS")

# A user, team, app or email address
OWNER = re.compile(r"@[\w.-]+(/[\w.-]+)?(\[bot\])?|[^@\s#]+@[^@\s#]+")


class Unreadable(Exception):
    """CODEOWNERS has a line that we can't be sure how GitHub reads."""


def lines_of(path, *options):
    """What a GET of the repository's API gives, a line at a time."""
    command = ["gh", "api", *options, path]
    return run.repeatable(command).splitlines()


def codeowners(repo="{owner}/{repo}"):
    """Where the default branch's CODEOWNERS is and its text, or where one
    would go and None. repo is this checkout's unless named.
    """
    for location in LOCATIONS:
        try:
            # Whole, as lines_of also breaks on characters that rules refuses
            text = run.repeatable(
                [
                    "gh",
                    "api",
                    "-H",
                    "Accept: application/vnd.github.raw+json",
                    f"repos/{repo}/contents/{location}",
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


class Teams:
    """Who the names in CODEOWNERS stand for. Asks GitHub for each once."""

    def __init__(self, lookup=False):
        """lookup is whether to look up who is in a team."""
        self.lookup = lookup
        self.found = {}

    def members(self, name):
        """The logins, in lower case, that a name stands for."""
        if name not in self.found:
            if not can_own(name) or ("/" in name and not self.lookup):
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
