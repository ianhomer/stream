"""What a branch changes, to lint or test only that."""

from stream import run

DEFAULT_BASE = "origin/main"


def changed_files(root, base=DEFAULT_BASE):
    """Paths that differ from where the branch left base, committed or not.

    A removed or renamed file is listed under its old name too.
    """

    def names(*args):
        return run.output(["git", *args], cwd=root).split("\0")

    start = run.output(["git", "merge-base", base, "HEAD"], cwd=root)
    found = names("diff", "--name-only", "--no-renames", "-z", start)
    found += names("ls-files", "-z", "--others", "--exclude-standard")
    return sorted({name for name in found if name})


def add_arguments(parser):
    parser.add_argument(
        "--changed", action="store_true", help="only what the branch changes"
    )
    parser.add_argument(
        "--base",
        default=DEFAULT_BASE,
        help=f"what --changed compares with (default: {DEFAULT_BASE})",
    )
