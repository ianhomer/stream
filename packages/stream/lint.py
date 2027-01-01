"""The one way to lint this repository. It doesn't run the files it checks.
rumdl's config, read from the checkout, can name commands, but rumdl needs
--allow-code-block-tools to run them, which this doesn't pass."""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from stream import changed, decisions, run

DESCRIPTION = """Lint the files of the checkout it's run in. With no checks
named, runs all.

  syntax   compile the Python files
  format   lint and format Markdown with rumdl, and Python with ruff format
  records  check the front matter, folder and ID of every decision record"""

CHECKS = ("syntax", "format", "records")
RUMDL = Path("test/.venv/bin/rumdl")
RUFF = Path("test/.venv/bin/ruff")
PYTHON_SHEBANG = re.compile(rb"#!.*\bpython3?\b")
# A change to how files are linted can affect any of them
LINT_CONFIG = (
    ".python-version",
    ".python-version-min",
    ".rumdl.toml",
    "packages/stream/changed.py",
    "packages/stream/lint.py",
    "packages/stream/run.py",
    "ruff.toml",
    "test/requirements.txt",
    "test/scripts/lint.py",
)


def list_names(root):
    """Names in the checkout that are tracked or could be, links included."""
    names = run.output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
    ).split("\0")
    # A removed file stays listed until that's staged
    return [n for n in names if n and os.path.lexists(root / n)]


def list_files(root, names):
    """The names that are files to read, without links."""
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


def pinned_version(root, name):
    """The version of a lint tool that its manifest pins, or None."""
    lines = (root / "test/requirements.txt").read_text().splitlines()
    pins = dict(line.split("==", 1) for line in lines if "==" in line)
    # A line that hashes follow ends with a backslash
    return pins[name].split()[0] if name in pins else None


def if_pinned(root, found):
    """The tool at found, if it's the pinned version, or None."""
    try:
        printed = run.output([str(found), "--version"]).split()
    except run.CommandError:
        return None
    return found if pinned_version(root, found.name) in printed else None


def on_path(root, name):
    """The tool on PATH, if it's the pinned version, or None."""
    found = shutil.which(name)
    return if_pinned(root, Path(found)) if found else None


def find_tool(root, tool):
    """The pinned version of a tool: a copy that make setup installed, else one
    on PATH, or None."""
    local = if_pinned(root, root / tool)
    if local:
        return local
    # A new worktree has no packages, so use those of the main checkout
    common = run.output(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=root,
    )
    installed = if_pinned(root, Path(common).parent / tool)
    return installed or on_path(root, tool.name)


def check_rumdl(root, files, fix):
    pages = [n for n in files if n.endswith(".md")]
    if not pages:
        return True
    rumdl = find_tool(root, RUMDL)
    if rumdl is None:
        print("rumdl not found. Run: make setup", flush=True)
        return False
    done = subprocess.run(
        [str(rumdl), "check", "--no-cache"]
        + (["--fix"] if fix else [])
        + ["--", *pages],
        cwd=root,
    )
    print("Ran rumdl", flush=True)
    return done.returncode == 0


def check_ruff(root, files, fix):
    scripts = [n for n in files if is_python(root / n)]
    if not scripts:
        return True
    ruff = find_tool(root, RUFF)
    if ruff is None:
        print("ruff not found. Run: make setup", flush=True)
        return False
    done = subprocess.run(
        [str(ruff), "format", "--no-cache"]
        + ([] if fix else ["--diff"])
        + ["--", *scripts],
        cwd=root,
    )
    print("Ran ruff format", flush=True)
    return done.returncode == 0


def check_format(root, files, fix):
    # Both run, so that one report has every problem
    passed = check_rumdl(root, files, fix)
    return check_ruff(root, files, fix) and passed


def main(argv):
    parser = argparse.ArgumentParser(
        prog="lint.py",
        description=DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--fix", action="store_true", help="fix what it can")
    parser.add_argument("checks", nargs="*", metavar="|".join(CHECKS))
    changed.add_arguments(parser)
    args = parser.parse_args(argv)
    unknown = [c for c in args.checks if c not in CHECKS]
    if unknown:
        parser.error(f"unknown check: {unknown[0]}")

    # The checkout it's run in, which may not be the one holding this code
    root = Path(run.output(["git", "rev-parse", "--show-toplevel"]))
    tracked = list_names(root)
    every = files = list_files(root, tracked)
    if args.changed:
        try:
            names = changed.changed_files(root, args.base)
        except run.CommandError as error:
            print(error, file=sys.stderr)
            return 1
        if not names:
            print("No files to lint in the changes")
            return 0
        files = only_changed(files, names)
    passed = True
    for name in args.checks or CHECKS:
        if name == "syntax":
            passed = check_syntax(root, files) and passed
        elif name == "records":
            # All of them, as removing any file can leave a scope with none
            passed = decisions.check(root, every, tracked) and passed
        else:
            passed = check_format(root, files, args.fix) and passed
    print("Lint passed" if passed else "Lint FAILED")
    return 0 if passed else 1
