"""Run other commands. The one place that does, so that tests can replace it."""

import contextlib
import os
import signal
import subprocess
import threading
import time

# Seconds before a command is stopped, so that one that hangs can't hold up an
# agent. A transfer of commits can take longer than anything else
LIMIT = 60
TRANSFER_LIMIT = 300

# Seconds that a stopped command has to tidy up, such as git's lock files
TIDY_LIMIT = 5

# Seconds to wait before each further try
WAITS = (1, 4)

# What git and gh print for a fault that is likely to pass
PASSING = (
    "HTTP 500",
    "HTTP 502",
    "HTTP 503",
    "HTTP 504",
    # What git says for the same over HTTPS
    "returned error: 500",
    "returned error: 502",
    "returned error: 503",
    "returned error: 504",
    "unexpected EOF",
    ": EOF",
    "connection reset",
    "connection refused",
    "TLS handshake timeout",
    "i/o timeout",
    "Could not resolve host",
    # Another git is updating the same ref or index
    "cannot lock ref",
    "index.lock",
)


class CommandError(Exception):
    """A command failed. Its message is what the command printed."""

    def __init__(self, args, code, message, output=b""):
        super().__init__(message or f"{args[0]} exited with {code}")
        self.code = code
        # What it wrote to standard output before it failed
        self.output = output


class TimedOut(CommandError):
    """A command was stopped at its time limit. It may have taken effect."""

    def __init__(self, args, limit):
        name = " ".join(args[:3])
        super().__init__(args, 124, f"{name}: stopped after {limit}s")
        self.limit = limit


def stop(process):
    """Stop a command and all that it started, such as git's transports."""

    def send(number):
        """Signal the group. False once everything in it has ended."""
        try:
            os.killpg(process.pid, number)
        except (ProcessLookupError, PermissionError):
            return False
        return True

    send(signal.SIGTERM)
    deadline = time.monotonic() + TIDY_LIMIT
    # What it started can need longer than it does, so wait for the group.
    # Polling also clears away the command itself, which counts until then
    while time.monotonic() < deadline:
        process.poll()
        if not send(0):
            break
        time.sleep(0.05)
    send(signal.SIGKILL)
    process.wait()


@contextlib.contextmanager
def ending_with_us():
    """Raise when we are told to end, so that a running command is stopped.

    It is in a session of its own, so it doesn't get the signal itself.
    """

    def end(number, frame):
        raise SystemExit(128 + number)

    # Only the main thread can set what a signal does
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    numbers = (signal.SIGTERM, signal.SIGHUP)
    before = {number: signal.signal(number, end) for number in numbers}
    try:
        yield
    finally:
        for number, handler in before.items():
            signal.signal(number, handler)


def output_bytes(args, cwd=None, data=None, limit=LIMIT, env=None):
    """The standard output of a command, which must succeed."""
    with ending_with_us():
        return wait_for(args, cwd, data, limit, env)


def wait_for(args, cwd, data, limit, env=None):
    try:
        # In a session of its own, so that it can be stopped as a whole, and
        # so that it can't wait for someone to type a password
        process = subprocess.Popen(
            args,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL if data is None else subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
    except OSError as error:
        raise CommandError(args, 127, f"{args[0]}: {error.strerror}") from error
    with process:
        try:
            out, err = process.communicate(data, timeout=limit)
        except subprocess.TimeoutExpired:
            stop(process)
            raise TimedOut(args, limit) from None
        except BaseException:
            stop(process)
            raise
    if process.returncode:
        message = err.decode("utf-8", "replace").strip()
        raise CommandError(args, process.returncode, message, out)
    return out


def output(args, cwd=None, data=None, limit=LIMIT, env=None):
    """As output_bytes, as text without the final newline."""
    found = output_bytes(args, cwd, data, limit, env)
    return found.decode("utf-8", "replace").rstrip("\n")


def may_pass(error):
    if isinstance(error, TimedOut):
        # A long limit has already given it long enough
        return error.limit <= LIMIT
    text = str(error).lower()
    return any(fault.lower() in text for fault in PASSING)


def unsure(error):
    """Whether a command that failed may have taken effect all the same."""
    return isinstance(error, TimedOut) or may_pass(error)


def repeatable(args, **options):
    """As output, trying again after a fault that is likely to pass.

    Only for a command that does no harm when run twice, as one that seems to
    have failed may have taken effect.
    """
    for wait in WAITS:
        try:
            return output(args, **options)
        except CommandError as error:
            if not may_pass(error):
                raise
        time.sleep(wait)
    return output(args, **options)
