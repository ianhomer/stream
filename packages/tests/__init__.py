"""Keep your own and the system's Git config away from every test, and keep
every test out of your step log.

Git commands that tests start inherit this environment, so that a test gives the
same result on any machine.
"""

import os

# Settings passed in the environment, which count like any config file
for name in list(os.environ):
    if name.startswith("GIT_CONFIG"):
        del os.environ[name]

os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
os.environ["GIT_CONFIG_NOSYSTEM"] = "1"
os.environ["GIT_ATTR_NOSYSTEM"] = "1"
# Git reads your ignore and attributes files from here, whatever the config says
os.environ["XDG_CONFIG_HOME"] = os.devnull
# Nothing can be made in there, so no test logs a step unless it sets its own
os.environ["STREAM_LOG_DIR"] = os.path.join(os.devnull, "stream-log")
