"""What else to read when a push is refused."""

import argparse
import sys
from pathlib import Path

from stream import agent

DESCRIPTION = """Print the path of each page to follow, besides pushing.md,
when a push is refused: the one for workflow protection where that is on in your
settings, or they can't be read, and nothing where it is off."""

PAGE = (
    Path(__file__).resolve().parents[2]
    / ".agents/skills/common/workflow-protection.md"
)


def main(argv):
    parser = argparse.ArgumentParser(
        prog="refused-push.py", description=DESCRIPTION
    )
    parser.parse_args(argv)
    try:
        protect = agent.config(agent.config_dir()).get("protect_workflows")
    except agent.AgentError as error:
        print(
            f"{error}\nTell the user, and follow the page anyway.",
            file=sys.stderr,
        )
        # It may have asked for protection
        protect = True
    if protect:
        print(PAGE)
    return 0
