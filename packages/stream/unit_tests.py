"""Run the unit tests, all of them or those a branch's changes can affect."""

import argparse
import ast
import os
import subprocess
import sys
from pathlib import Path

from stream import changed, run

DESCRIPTION = """Run the unit tests of the checkout it's run in. With
--changed, only the test files that changed, that import a changed module or that
read a changed file."""

# A change to one of these can affect every test
EVERYTHING = (
    ".python-version",
    ".python-version-min",
    "Makefile",
    "packages/stream/__init__.py",
    "packages/tests/__init__.py",
    "test/scripts/unit-tests.py",
)

# Tests that read files of the repository, which no import shows, by where
# those files are
READS = {
    "tests.test_access": ("packages/stream/profiles/",),
    "tests.test_isolate": (
        ".nono-version-min",
        "packages/stream/profiles/",
    ),
    "tests.test_context_sizes": (
        ".agents/skills/",
        ".claude/agents/",
        "docs/context-sizes.md",
    ),
    "tests.test_refused_push": (".agents/skills/common/",),
    "tests.test_skills": (".agents/skills/", ".claude/agents/"),
}


def imports(path):
    """The modules of the stream package that a file imports."""
    if not path.is_file():
        return set()
    found = set()
    for node in ast.walk(ast.parse(path.read_bytes())):
        if isinstance(node, ast.ImportFrom):
            parts = node.module.split(".") if node.module else []
            # In the package itself, from . is from stream
            if node.level == 1 and path.parent.name == "stream":
                parts = ["stream", *parts]
            elif node.level:
                continue
            if parts == ["stream"]:
                found.update(alias.name for alias in node.names)
            elif parts[:1] == ["stream"]:
                found.add(parts[1])
        elif isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                if parts[0] == "stream" and len(parts) > 1:
                    found.add(parts[1])
    return found


def depends_on(packages, test):
    """The stream modules a test file imports, directly or through others."""
    found = set()
    waiting = list(imports(test))
    while waiting:
        module = waiting.pop()
        if module not in found:
            found.add(module)
            waiting += imports(packages / "stream" / f"{module}.py")
    return found


def select(root, names):
    """The tests to run for these changed paths. None means all of them."""
    if any(name in EVERYTHING for name in names):
        return None
    modules = {
        Path(name).stem
        for name in names
        if name.startswith("packages/stream/") and name.endswith(".py")
    }
    packages = root / "packages"
    return [
        f"tests.{test.stem}"
        for test in sorted((packages / "tests").glob("test_*.py"))
        if f"packages/tests/{test.name}" in names
        or modules & depends_on(packages, test)
        or any(
            name.startswith(READS.get(f"tests.{test.stem}", ()))
            for name in names
        )
    ]


def main(argv):
    parser = argparse.ArgumentParser(
        prog="unit-tests.py", description=DESCRIPTION
    )
    changed.add_arguments(parser)
    args = parser.parse_args(argv)
    try:
        root = Path(run.output(["git", "rev-parse", "--show-toplevel"]))
        tests = None
        if args.changed:
            tests = select(root, changed.changed_files(root, args.base))
    except run.CommandError as error:
        print(error, file=sys.stderr)
        return 1
    if tests == []:
        print("No tests are affected by the changes")
        return 0
    done = subprocess.run(
        [sys.executable, "-m", "unittest"]
        + (tests or ["discover", "-s", "tests", "-t", "."]),
        cwd=root / "packages",
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return done.returncode
