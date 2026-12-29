"""The log of the steps that the skills take, and a way to read it."""

import argparse
import datetime
import fcntl
import json
import os
import stat
import sys
import time
from pathlib import Path

from stream import run

DESCRIPTION = """Log a step that a skill took, or show the log. A step is
logged if its level is STREAM_LOG_LEVEL or above: debug, info (the default), warn
or error. The log is steps.jsonl, in the folder that STREAM_LOG_DIR names, or in
~/.local/state/stream if that's unset or empty."""

LEVEL = "STREAM_LOG_LEVEL"
# Lowest first
LEVELS = ("debug", "info", "warn", "error")
DEFAULT_LEVEL = "info"

# We keep our own log, as a harness's transcripts work for that harness alone and
# only imply the steps
VARIABLE = "STREAM_LOG_DIR"
# JSON names each value. With CSV, readers would have to know the column order,
# and values would need quoting.
NAME = "steps.jsonl"

# The keys of each line, all with string values. A step is a name, as a number
# shifts when a skill is edited. There's no session, as the repository, branch
# and PR are enough to group lines.
FIELDS = (
    "time",
    "repo",
    "branch",
    "pr",
    "skill",
    "step",
    "status",
    "note",
    "level",
)

STATUSES = ("start", "done", "failed")

# Longer values are cut, to keep each line short
MAX_VALUE = 200

# How many times, and how far apart, to try for the lock
LOCK_TRIES = 200
LOCK_WAIT = 0.01

# Seconds between looks for new lines
FOLLOW_WAIT = 1


def threshold():
    """The lowest level that's logged."""
    value = os.environ.get(LEVEL, "").lower()
    return value if value in LEVELS else DEFAULT_LEVEL


def enabled(level):
    return LEVELS.index(level) >= LEVELS.index(threshold())


def log_file():
    value = os.environ.get(VARIABLE)
    folder = Path(value) if value else Path.home() / ".local/state/stream"
    if not folder.is_absolute():
        raise ValueError(
            f"{VARIABLE} isn't an absolute path: {value}. "
            "Set it to an absolute path, or unset it."
        )
    return folder / NAME


def clean(value):
    """A value that stays on its line and can't control a terminal."""
    text = "".join(c if c.isprintable() else " " for c in value)
    return text[:MAX_VALUE]


def open_log(path, flags):
    """A file descriptor for the log. A sandboxed agent can write to the
    folder, so don't follow a link from it or wait on a pipe."""
    fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        raise OSError(f"not a file: {path}. Move it aside.")
    return fd


def lock(fd):
    for _ in range(LOCK_TRIES - 1):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except BlockingIOError:
            time.sleep(LOCK_WAIT)
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)


def now():
    utc = datetime.datetime.now(datetime.timezone.utc)
    return utc.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def append(path, values):
    """Add a line. The time is taken under the lock, so lines are in order.

    Append mode alone doesn't guarantee that lines don't mix, so it takes a lock.
    That's only reliable on a local disk."""
    fd = open_log(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT)
    try:
        lock(fd)
        values = [now(), *(clean(value) for value in values)]
        line = json.dumps(dict(zip(FIELDS, values)), ensure_ascii=False)
        os.write(fd, f"{line}\n".encode("utf-8", "replace"))
    finally:
        # Closing it lets go of the lock
        os.close(fd)


def repository():
    """The name of the main checkout, which its worktrees share."""
    listed = run.output(["git", "worktree", "list", "--porcelain"])
    return Path(listed.splitlines()[0].removeprefix("worktree ")).name


def current_branch():
    return run.output(["git", "branch", "--show-current"])


def found(look):
    """What look finds, or nothing where it can't, as outside a repository."""
    try:
        return look()
    except (run.CommandError, OSError, IndexError):
        return ""


def record(step, status, pr=None, skill="", note="", branch=None, *, level):
    """Log a step, and return why it couldn't, or None. It never raises, as
    failing to log must not fail the step.

    A branch of None means the current one."""
    if not enabled(level):
        return None
    try:
        path = log_file()
        # Before git, so that nothing runs where there's nowhere to log
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        repo = found(repository)
        if branch is None:
            branch = found(current_branch)
        number = "" if pr is None else str(pr)
        values = [repo, branch, number, skill, step, status, note, level]
        append(path, values)
    except (OSError, ValueError) as error:
        return f"not logged: {error}"
    return None


def read_lines(path, offset=0):
    """The whole lines after offset, and where they end."""
    try:
        fd = open_log(path, os.O_RDONLY)
    except FileNotFoundError:
        return [], 0
    with os.fdopen(fd, "rb") as log:
        # A shorter file is a new one
        if os.fstat(fd).st_size < offset:
            offset = 0
        log.seek(offset)
        data = log.read()
    end = data.rfind(b"\n") + 1
    text = data[:end].decode("utf-8", "replace")
    return text.split("\n")[:-1], offset + end


def parse_line(line):
    """The event on a line, or None if it isn't a JSON object."""
    try:
        data = json.loads(line)
    except (ValueError, RecursionError):
        return None
    if not isinstance(data, dict):
        return None
    # An agent can write what it likes to the file, so clean it again
    values = (data.get(field) for field in FIELDS)
    return {
        field: clean(value) if isinstance(value, str) else ""
        for field, value in zip(FIELDS, values)
    }


def matching(lines, repo=None, pr=None):
    events = [parse_line(line) for line in lines]
    return [
        event
        for event in events
        if event is not None
        and (repo is None or event["repo"] == repo)
        and (pr is None or event["pr"] == str(pr))
    ]


def format_event(event):
    where = event["repo"]
    if event["pr"]:
        where += f" #{event['pr']}"
    if event["branch"]:
        where += f" {event['branch']}"
    what = f"{event['step']} {event['status']}"
    if event["skill"]:
        what = f"{event['skill']}: {what}"
    note = f" ({event['note']})" if event["note"] else ""
    # A line that an agent wrote itself may have none
    level = event["level"] or DEFAULT_LEVEL
    return f"{event['time']}  {level}  {where}  {what}{note}"


def show(path, repo, pr, limit, follow):
    lines, offset = read_lines(path)
    events = matching(lines, repo, pr)[-limit:]
    if not events and not follow:
        # The agent's environment decides, which may not be this one
        print(f"No steps logged in {path}")
        print(f"Info steps aren't logged where {LEVEL} is warn or error")
    while True:
        for event in events:
            print(format_event(event), flush=True)
        if not follow:
            return
        time.sleep(FOLLOW_WAIT)
        lines, offset = read_lines(path, offset)
        events = matching(lines, repo, pr)


def positive(text):
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("not a number from 1")
    return number


def name(text):
    """A stable name, such as open-pr."""
    if not text or not all(c.isalnum() or c == "-" for c in text):
        raise argparse.ArgumentTypeError("letters, numbers and hyphens only")
    return text


def parse(argv):
    parser = argparse.ArgumentParser(prog="steps.py", description=DESCRIPTION)
    commands = parser.add_subparsers(dest="command", required=True)
    log = commands.add_parser("log", help="add a step to the log")
    log.add_argument("--step", type=name, required=True)
    log.add_argument("--status", choices=STATUSES, default="done")
    log.add_argument("--level", choices=LEVELS, default=DEFAULT_LEVEL)
    log.add_argument("--skill", type=name)
    log.add_argument("--pr", type=positive)
    log.add_argument("--note", default="")
    read = commands.add_parser("show", help="print the log, oldest first")
    read.add_argument("--repo", help="the name of its main checkout")
    read.add_argument("--pr", type=positive)
    read.add_argument("--limit", type=positive, default=50)
    read.add_argument(
        "--follow", action="store_true", help="and then each new step"
    )
    return parser.parse_args(argv)


def main(argv):
    args = parse(argv)
    if args.command == "log":
        problem = record(
            args.step,
            args.status,
            args.pr,
            args.skill or "",
            args.note,
            level=args.level,
        )
        if problem:
            print(problem, file=sys.stderr)
        return 0
    try:
        show(log_file(), args.repo, args.pr, args.limit, args.follow)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0
