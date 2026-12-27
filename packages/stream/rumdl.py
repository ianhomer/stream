"""Install the rumdl that test/rumdl.json pins. It is a single binary, taken
from the package that rumdl publishes to npm, so it needs no Node.js."""

import hashlib
import io
import json
import platform
import sys
import tarfile
import urllib.request
from pathlib import Path

MANIFEST = Path("test/rumdl.json")
TARGET = Path("test/.venv/bin/rumdl")
# The musl builds are static, so they run on any Linux
PLATFORMS = {
    ("Darwin", "arm64"): "darwin-arm64",
    ("Darwin", "x86_64"): "darwin-x64",
    ("Linux", "aarch64"): "linux-arm64-musl",
    ("Linux", "x86_64"): "linux-x64-musl",
}


def download(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def install(root, system, machine):
    """Put the pinned rumdl for this platform in place, or raise ValueError."""
    manifest = json.loads((root / MANIFEST).read_text())
    name = PLATFORMS.get((system, machine))
    if name is None:
        raise ValueError(f"no rumdl pinned for {system} {machine}")
    url = manifest["url"].format(platform=name, version=manifest["version"])
    archive = download(url)
    # Before anything reads it
    if hashlib.sha256(archive).hexdigest() != manifest["sha256"][name]:
        raise ValueError(f"wrong checksum: {url}")
    # Only the one file is read out, so no path in the archive is written to
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        binary = tar.extractfile(manifest["member"]).read()
    target = root / TARGET
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(binary)
    target.chmod(0o755)
    return manifest["version"]


def main(root):
    try:
        version = install(root, platform.system(), platform.machine())
    except (OSError, ValueError) as error:
        print(f"rumdl not installed: {error}", file=sys.stderr)
        return 1
    print(f"Installed rumdl {version}")
    return 0
