"""The one way to lint this repository. It doesn't run the files it checks, but
Prettier loads its config, and any plugins that names, from the checkout, so
only lint a checkout that you trust."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from stream import changed, run

DESCRIPTION = """Lint the files of the checkout it is run in. With no checks
named, runs all. syntax: compile the Python files. format: Prettier, for every
file type it knows, and ruff format for Python."""

CHECKS = ("syntax", "format")
PRETTIER = Path("test/node_modules/.bin/prettier")
RUFF = Path("test/.venv/bin/ruff")
PYTHON_SHEBANG = re.compile(rb"#!.*\bpython3?\b")
# A change to how files are linted can affect any of them
LINT_CONFIG = (
    ".node-version",
    ".prettierignore",
    ".prettierrc.json",
    ".python-version",
    "packages/stream/changed.py",
    "packages/stream/lint.py",
    "packages/stream/run.py",
    "ruff.toml",
    "test/package.json",
    "test/pnpm-lock.yaml",
    "test/requirements.txt",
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


def node_version(node):
    """What a node says its version is, or nothing if it can't say."""
    try:
        return run.output([str(node), "--version"])
    except run.CommandError:
        return ""


def pinned_node(version, home):
    """The directory of the node of this version, on PATH or from nvm, or
    None."""
    found = shutil.which("node")
    if found and node_version(found) == f"v{version}":
        return Path(found).parent
    # Agents and GUI clients may not have nvm's node on PATH
    for base in (".nvm/versions/node", ".local/share/nvm"):
        node = home / base / f"v{version}" / "bin" / "node"
        if os.access(node, os.X_OK):
            return node.parent
    return None


def pinned_version(root, name):
    """The version of a lint tool that its manifest pins, or None."""
    if name == "prettier":
        manifest = json.loads((root / "test/package.json").read_text())
        return manifest["devDependencies"].get(name)
    lines = (root / "test/requirements.txt").read_text().splitlines()
    pins = dict(line.split("==", 1) for line in lines if "==" in line)
    # A line that hashes follow ends with a backslash
    return pins[name].split()[0] if name in pins else None


def on_path(root, name, env=None):
    """The tool on PATH, if it is the pinned version, or None."""
    found = shutil.which(name)
    if not found:
        return None
    try:
        printed = run.output([found, "--version"], env=env).split()
    except run.CommandError:
        return None
    return Path(found) if pinned_version(root, name) in printed else None


def find_tool(root, tool, env=None):
    """The tool that make setup installed, else one of the same version on
    PATH, or None."""
    if os.access(root / tool, os.X_OK):
        return root / tool
    # A new worktree has no packages, so use those of the main checkout
    common = run.output(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=root,
    )
    found = Path(common).parent / tool
    return found if os.access(found, os.X_OK) else on_path(root, tool.name, env)


def check_prettier(root, files, fix):
    version = (root / ".node-version").read_text().strip()
    node = pinned_node(version, Path.home())
    if node is None:
        print(f"node {version} not found. Install it.", flush=True)
        return False
    # First, so that Prettier runs with it and not another
    env = dict(os.environ)
    env["PATH"] = f"{node}{os.pathsep}{env.get('PATH', '')}"
    # With the pinned node, as a prettier on PATH needs one to say its version
    prettier = find_tool(root, PRETTIER, env)
    if prettier is None:
        print("prettier not found. Run: make setup", flush=True)
        return False
    done = subprocess.run(
        [str(prettier), "--ignore-unknown", "--write" if fix else "--check"]
        + ["--log-level", "warn", "--", *files],
        cwd=root,
        env=env,
    )
    print("Ran Prettier", flush=True)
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
    passed = check_prettier(root, files, fix)
    return check_ruff(root, files, fix) and passed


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
