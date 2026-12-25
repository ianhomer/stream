"""Run other commands. The one place that does, so that tests can replace it."""

import os
import signal
import subprocess
import time

# Seconds before a command is stopped, so that one that hangs can't hold up an
# agent. A transfer of commits can take longer than anything else
LIMIT = 60
TRANSFER_LIMIT = 300

# Seconds to wait before each further try
WAITS = (1, 4)

# What git and gh print for a fault that is likely to pass
PASSING = (
    "HTTP 500",
    "HTTP 502",
    "HTTP 503",
    "HTTP 504",
    "EOF",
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

    def __init__(self, args, code, message):
        super().__init__(message or f"{args[0]} exited with {code}")
        self.code = code


class TimedOut(CommandError):
    """A command was stopped at its time limit. It may have taken effect."""

    def __init__(self, args, limit):
        name = " ".join(args[:3])
        super().__init__(args, 124, f"{name}: stopped after {limit}s")


def stop(process):
    """Stop a command and all that it started, such as git's transports."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        process.kill()
    process.wait()


def output_bytes(args, cwd=None, data=None, limit=LIMIT):
    """The standard output of a command, which must succeed."""
    try:
        # In a session of its own, so that it can be stopped as a whole, and
        # so that it can't wait for someone to type a password
        process = subprocess.Popen(
            args,
            cwd=cwd,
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
        raise CommandError(args, process.returncode, message)
    return out


def output(args, cwd=None, data=None, limit=LIMIT):
    """As output_bytes, as text without the final newline."""
    found = output_bytes(args, cwd, data, limit)
    return found.decode("utf-8", "replace").rstrip("\n")


def may_pass(error):
    if isinstance(error, TimedOut):
        return True
    text = str(error).lower()
    return any(fault.lower() in text for fault in PASSING)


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
