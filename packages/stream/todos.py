"""Check that every todo in a PR's description is ticked."""

import argparse
import json
import os
import re

from stream.status import printable

DESCRIPTION = """Fail if the description of a PR has an unticked todo. CI runs
it on a pull_request event, and reads the description from the event."""

UNTICKED = re.compile(r"^[\s>]*(?:[-*+]|\d+[.)])\s+\[\s*\]\s*(.*)$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def unticked(body):
    """The text of each unticked todo, leaving out comments and code blocks."""
    found, fence, comment = [], None, False
    for line in body.splitlines():
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = None
            continue
        if comment:
            if "-->" not in line:
                continue
            line, comment = line.split("-->", 1)[1], False
        line = re.sub(r"<!--.*?-->", "", line)
        if "<!--" in line:
            line, comment = line.split("<!--", 1)[0], True
        opened = FENCE.match(line)
        if opened:
            fence = opened.group(1)
            continue
        todo = UNTICKED.match(line)
        if todo:
            found.append(todo.group(1))
    return found


def main(argv):
    argparse.ArgumentParser(prog="todos.py", description=DESCRIPTION).parse_args(argv)
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        body = json.load(file)["pull_request"]["body"] or ""
    found = unticked(body)
    for todo in found:
        # The prefix stops GitHub reading the text as a workflow command
        print(f"Not ticked: {printable(todo)}")
    if found:
        print("Tick each todo in the PR description once you've done it.")
    return 1 if found else 0
