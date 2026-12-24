"""The one way to lint this repository. It never runs what it checks."""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from stream import changed, run

DESCRIPTION = """Lint the files of the checkout it is run in. With no checks
named, runs all. syntax: compile the Python files. format: Prettier, for every
file type it knows."""

CHECKS = ("syntax", "format")
PRETTIER = Path("test/node_modules/.bin/prettier")
PYTHON_SHEBANG = re.compile(rb"#!.*\bpython3?\b")
# A change to how files are linted can affect any of them
LINT_CONFIG = (
    ".prettierignore",
    ".prettierrc.json",
    ".python-version",
    "packages/stream/changed.py",
    "packages/stream/lint.py",
    "packages/stream/run.py",
    "test/package.json",
    "test/pnpm-lock.yaml",
    "test/scripts/lint.py",
)


def list_files(root):
    """Files of the checkout that are tracked or could be, without links."""
    names = run.output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
    ).split("\0")
    return [
        n for n in names if (root / n).is_file() and not (root / n).is_symlink()
    ]


def only_changed(files, names):
    """The files to lint when only the changed names are asked for."""
    if any(name in LINT_CONFIG for name in names):
        return files
    return [f for f in files if f in set(names)]


def is_python(path):
    if path.suffix == ".py":
        return True
    with path.open("rb") as file:
        return bool(PYTHON_SHEBANG.match(file.readline(200)))


def check_syntax(root, files):
    scripts = [n for n in files if is_python(root / n)]
    passed = True
    for name in scripts:
        try:
            # Compiling reads the file without running any of it
            compile((root / name).read_bytes(), name, "exec", dont_inherit=True)
        except (SyntaxError, ValueError) as error:
            line = getattr(error, "lineno", None)
            print(f"{name}:{line}: {error}", flush=True)
            passed = False
    print(f"Syntax checked {len(scripts)} Python files", flush=True)
    return passed


def newest_node(home):
    """The directory of the newest node that nvm has, or None."""
    found = []
    for base in (".nvm", ".local/share/nvm"):
        for pattern in ("versions/node/v*/bin/node", "v*/bin/node"):
            for node in (home / base).glob(pattern):
                if os.access(node, os.X_OK):
                    version = node.parent.parent.name
                    numbers = [int(n) for n in re.findall(r"\d+", version)]
                    found.append((numbers, node.parent))
    return max(found)[1] if found else None


def find_prettier(root):
    if os.access(root / PRETTIER, os.X_OK):
        return root / PRETTIER
    # A new worktree has no packages, so use those of the main checkout
    common = run.output(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=root,
    )
    prettier = Path(common).parent / PRETTIER
    return prettier if os.access(prettier, os.X_OK) else None


def check_format(root, files, fix):
    prettier = find_prettier(root)
    if prettier is None:
        print("prettier not found. Run: make setup", flush=True)
        return False
    env = dict(os.environ)
    # Agents and GUI clients may not have node on PATH
    node = None if shutil.which("node") else newest_node(Path.home())
    if node:
        env["PATH"] = f"{env.get('PATH', '')}{os.pathsep}{node}"
    done = subprocess.run(
        [str(prettier), "--ignore-unknown", "--write" if fix else "--check"]
        + ["--log-level", "warn", *files],
        cwd=root,
        env=env,
    )
    print("Ran Prettier", flush=True)
    return done.returncode == 0


def main(argv):
    parser = argparse.ArgumentParser(prog="lint.py", description=DESCRIPTION)
    parser.add_argument("--fix", action="store_true", help="fix what it can")
    parser.add_argument("checks", nargs="*", metavar="|".join(CHECKS))
    changed.add_arguments(parser)
    args = parser.parse_args(argv)
    unknown = [c for c in args.checks if c not in CHECKS]
    if unknown:
        parser.error(f"unknown check: {unknown[0]}")

    # The checkout it is run in, which may not be the one holding this code
    root = Path(run.output(["git", "rev-parse", "--show-toplevel"]))
    files = list_files(root)
    if args.changed:
        try:
            names = changed.changed_files(root, args.base)
        except run.CommandError as error:
            print(error, file=sys.stderr)
            return 1
        files = only_changed(files, names)
        if not files:
            print("No files to lint in the changes")
            return 0
    passed = True
    for name in args.checks or CHECKS:
        if name == "syntax":
            passed = check_syntax(root, files) and passed
        else:
            passed = check_format(root, files, args.fix) and passed
    print("Lint passed" if passed else "Lint FAILED")
    return 0 if passed else 1
