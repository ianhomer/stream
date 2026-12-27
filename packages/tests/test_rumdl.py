import contextlib
import hashlib
import io
import json
import os
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from stream import rumdl


def archive():
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as tar:
        info = tarfile.TarInfo("package/rumdl")
        info.size = len(b"binary")
        tar.addfile(info, io.BytesIO(b"binary"))
    return data.getvalue()


class InstallTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "test").mkdir()
        self.archive = archive()

    def install(self, checksum=None, machine="x86_64"):
        manifest = {
            "version": "1.2.3",
            "url": "https://example.invalid/{platform}/{version}",
            "member": "package/rumdl",
            "sha256": {
                "linux-x64-musl": checksum
                or hashlib.sha256(self.archive).hexdigest()
            },
        }
        (self.root / rumdl.MANIFEST).write_text(json.dumps(manifest))
        with mock.patch.object(
            rumdl, "download", return_value=self.archive
        ) as download:
            rumdl.install(self.root, "Linux", machine)
        return download

    def test_installs_the_binary_of_this_platform(self):
        download = self.install()
        url = "https://example.invalid/linux-x64-musl/1.2.3"
        download.assert_called_once_with(url)
        target = self.root / rumdl.TARGET
        self.assertEqual(target.read_bytes(), b"binary")
        self.assertTrue(os.access(target, os.X_OK))

    def test_writes_nothing_with_a_wrong_checksum(self):
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.install(checksum="0" * 64)
        self.assertFalse((self.root / rumdl.TARGET).exists())

    def test_fails_on_a_platform_that_is_not_pinned(self):
        with self.assertRaisesRegex(ValueError, "no rumdl pinned"):
            self.install(machine="riscv64")

    def test_reports_a_failed_download(self):
        with (
            mock.patch.object(rumdl, "install", side_effect=OSError("down")),
            contextlib.redirect_stderr(io.StringIO()) as printed,
        ):
            self.assertEqual(rumdl.main(self.root), 1)
        self.assertIn("down", printed.getvalue())
