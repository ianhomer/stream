"""Keep your own and the system's Git config and your GitHub login away from
every test, and keep every test out of your step log.

Commands that tests start inherit this environment, so that a test gives the
same result on any machine.
"""

import os

# Settings passed in the environment, which count like any config file
for name in list(os.environ):
    if name.startswith("GIT_CONFIG"):
        del os.environ[name]

# Programs that Git would run, which a review checks
for name in (
    "GIT_ASKPASS",
    "SSH_ASKPASS",
    "GIT_SSH",
    "GIT_SSH_COMMAND",
    "GIT_PROXY_COMMAND",
):
    os.environ.pop(name, None)

os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
os.environ["GIT_CONFIG_NOSYSTEM"] = "1"
os.environ["GIT_ATTR_NOSYSTEM"] = "1"
# Git reads your ignore and attributes files from here, whatever the config says
os.environ["XDG_CONFIG_HOME"] = os.devnull
# gh can't load config from there, so it doesn't start
os.environ["GH_CONFIG_DIR"] = os.path.join(os.devnull, "gh")
# For a test that gives gh its own config: a token here wins over your
# keychain, which gh reads even with an empty config
for name in ("GH", "GITHUB", "GH_ENTERPRISE", "GITHUB_ENTERPRISE"):
    os.environ[f"{name}_TOKEN"] = "not-a-token"
for name in ("GH_HOST", "GH_REPO"):
    os.environ.pop(name, None)
# Nothing listens on this port, so nothing gets out over HTTP, even with a login
# from elsewhere, such as a wrapper for gh that sets its own token
for name in ("http_proxy", "https_proxy", "all_proxy"):
    os.environ[name] = os.environ[name.upper()] = "http://127.0.0.1:9"
os.environ["no_proxy"] = os.environ["NO_PROXY"] = "localhost,127.0.0.1"
# Nothing can be made in there, so no test logs a step unless it sets its own
os.environ["STREAM_LOG_DIR"] = os.path.join(os.devnull, "stream-log")
