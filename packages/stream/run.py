"""Run other commands. The one place that does, so that tests can replace it."""

import subprocess


class CommandError(Exception):
    """A command failed. Its message is what the command printed."""

    def __init__(self, args, code, message):
        super().__init__(message or f"{args[0]} exited with {code}")
        self.code = code


def output_bytes(args, cwd=None, data=None):
    """The standard output of a command, which must succeed."""
    try:
        done = subprocess.run(
            args, cwd=cwd, input=data, capture_output=True
        )
    except OSError as error:
        raise CommandError(args, 127, f"{args[0]}: {error.strerror}") from error
    if done.returncode:
        message = done.stderr.decode("utf-8", "replace").strip()
        raise CommandError(args, done.returncode, message)
    return done.stdout


def output(args, cwd=None):
    """As output_bytes, as text without the final newline."""
    return output_bytes(args, cwd).decode("utf-8", "replace").rstrip("\n")
