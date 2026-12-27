"""Which settings that name a program a review can start with.

A review runs Git and Git LFS in the worktree of a PR, and they look up a
relative path from there, which would run the PR's copy of the program. What
counts as relative depends on how each value is run, and an argument can name a
file too, so these are the forms that pass rather than the ones that don't.
"""

import re

# Looked up on PATH, which a review clears of relative entries
NAME = r"[A-Za-z0-9_][A-Za-z0-9_.+-]*"
# An absolute path that a shell, and Git, takes as it is
PLAIN = r"/[A-Za-z0-9_.+@/-]*"
# As a shell takes one. It expands ~ only at the start of a word
PATH = rf"""(?:{PLAIN}|~{PLAIN}|'/[^']*'|"/[^"$`\\]*")"""

# A program alone, run by a shell
ALONE = rf"(?:{NAME}|{PATH})"

# Git runs "git credential-<value>" unless the value starts with ! or /, so
# even ~/helper is relative there
HELPER = (
    # The cache and store helpers' options, and others that name no file
    rf"{NAME}(?: +(?:--?[A-Za-z][A-Za-z-]*(?:=[0-9]+)?|--timeout +[0-9]+"
    rf"|--(?:file|socket)(?:={PLAIN}| +~?{PLAIN})))*",
    PLAIN,
    rf"! *{ALONE}",
    # What gh auth setup-git writes
    rf"""! *(?:gh|{PLAIN}/gh|'/[^']*/gh'|"/[^"$`\\]*/gh") +auth"""
    r" +git-credential",
    # This repository's GitHub App login
    rf"""! *(?:{PLAIN}/stream-agent|~{PLAIN}/stream-agent"""
    r"""|'/[^']*/stream-agent'|"/[^"$`\\]*/stream-agent") +credential""",
)

# Run by a shell. ssh can be told to run other programs, so only these options
SSH = (
    ALONE,
    rf"(?:ssh|{PLAIN}/ssh)(?: +(?:-[46qv]|-p +[0-9]+|-[iF] +{PATH}"
    r"|-o +(?:AddKeysToAgent|BatchMode|ConnectTimeout|IdentitiesOnly"
    r"|StrictHostKeyChecking|UseKeychain)=[A-Za-z0-9-]+))*",
)

# Run without a shell, so the whole value is the program
PROGRAM = (r"/.*|[^/]*",)

# Git LFS splits an extension at spaces, and runs it without a shell
EXTENSION = (rf"(?:{NAME}|{PLAIN})(?: +(?:clean|smudge))?(?: +--)?(?: +%f)?",)

# The settings in Git config, by what a review can run from the worktree.
# Filters have their own check
CONFIG = {
    r"credential\.(.*\.)?helper": HELPER,
    r"core\.sshcommand": SSH,
    r"core\.askpass": PROGRAM,
    r"core\.gitproxy": PROGRAM,
    r"core\.alternaterefscommand": (ALONE,),
    r"lfs\.extension\..*\.(clean|smudge)": EXTENSION,
    r"lfs\.customtransfer\..*\.path": PROGRAM,
    # A shell runs these after the path, so none at all
    r"lfs\.customtransfer\..*\.args": (),
    # A partial clone fetches what it lacks, from the worktree too
    r"remote\..*\.uploadpack": (ALONE,),
    r"remote\..*\.vcs": (NAME,),
}

# The same for what the environment can name
ENVIRONMENT = {
    "GIT_ASKPASS": PROGRAM,
    "SSH_ASKPASS": PROGRAM,
    "GIT_SSH": PROGRAM,
    "GIT_SSH_COMMAND": SSH,
    "GIT_PROXY_COMMAND": PROGRAM,
}

CONFIG_PATTERN = "^({})$".format("|".join(CONFIG))


def passes(forms, value):
    """Whether a value is empty or one of the forms."""
    return not value or any(re.fullmatch(form, value) for form in forms)


def config_passes(key, value):
    """Whether a review can start with a setting that CONFIG_PATTERN found."""
    if key == "core.gitproxy":
        value = value.split(" for ")[0]
    return all(
        passes(forms, value)
        for pattern, forms in CONFIG.items()
        if re.fullmatch(pattern, key)
    )
