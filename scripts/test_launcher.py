#!/usr/bin/env python3
"""Tests scripts/crisp-mcp.sh against a release served from a directory."""

from __future__ import annotations

import hashlib
import io
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
PLATFORMS = {
    ("Linux", "x86_64"): "x86_64-unknown-linux-gnu",
    ("Linux", "aarch64"): "aarch64-unknown-linux-gnu",
    ("Darwin", "arm64"): "aarch64-apple-darwin",
}


class Launcher(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        # A space, as a home directory may have.
        self.root = Path(scratch.name) / "a home"
        for name in ("scripts", "release", "stubs"):
            (self.root / name).mkdir(parents=True)
        self.data = self.root / "data"
        shutil.copy(SCRIPTS / "crisp-mcp.sh", self.root / "scripts")
        self.release("1.0.0")

    def release(self, version: str) -> None:
        """Publishes and pins a release whose binaries print what they are."""
        pins = [f"version={version}", f"base_url='{(self.root / 'release').as_uri()}'"]
        for target in PLATFORMS.values():
            program = f'#!/bin/sh\necho "{version} {target} $*"\ncat\n'.encode()
            archive = self.root / "release" / f"crisp-mcp-{target}.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                member = tarfile.TarInfo("crisp-mcp")
                member.size, member.mode = len(program), 0o755
                tar.addfile(member, io.BytesIO(program))
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            pins.append(f"sha256_{target.replace('-', '_')}={digest}")
        (self.root / "scripts/crisp-mcp.release").write_text("\n".join(pins) + "\n")

    def run_on(self, system: str, machine: str) -> subprocess.CompletedProcess[str]:
        uname = self.root / "stubs/uname"
        uname.write_text(f'#!/bin/sh\n[ "$1" = -s ] && echo {system} || echo {machine}\n')
        uname.chmod(0o755)
        env = {
            **os.environ,
            "PATH": f"{self.root / 'stubs'}{os.pathsep}{os.environ['PATH']}",
            "CLAUDE_PLUGIN_DATA": str(self.data),
        }
        command = ["sh", str(self.root / "scripts/crisp-mcp.sh"), "an argument"]
        return subprocess.run(command, env=env, input="hello", capture_output=True, text=True)

    def kept(self) -> list[str]:
        return sorted(path.name for path in (self.data / "bin").iterdir())

    def test_each_platform_runs_its_binary_and_only_it_writes_to_stdout(self) -> None:
        for (system, machine), target in PLATFORMS.items():
            with self.subTest(target):
                shutil.rmtree(self.data, ignore_errors=True)
                done = self.run_on(system, machine)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout, f"1.0.0 {target} an argument\nhello")
                self.assertEqual(self.kept(), ["crisp-mcp-1.0.0"])

    def test_a_downloaded_binary_is_reused_offline(self) -> None:
        self.run_on("Linux", "x86_64")
        shutil.rmtree(self.root / "release")
        done = self.run_on("Linux", "x86_64")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertIn("1.0.0", done.stdout)

    def test_a_new_pin_is_downloaded(self) -> None:
        self.run_on("Linux", "x86_64")
        self.release("1.0.1")
        self.assertIn("1.0.1", self.run_on("Linux", "x86_64").stdout)

    def assert_refused(self, done: subprocess.CompletedProcess[str], why: str) -> None:
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "")
        self.assertIn(why, done.stderr)

    def test_a_changed_archive_never_runs(self) -> None:
        archive = self.root / "release/crisp-mcp-x86_64-unknown-linux-gnu.tar.gz"
        archive.write_bytes(archive.read_bytes() + b"x")
        self.assert_refused(self.run_on("Linux", "x86_64"), "pinned checksum")
        self.assertEqual(self.kept(), [])

    def test_a_missing_release_is_reported(self) -> None:
        shutil.rmtree(self.root / "release")
        self.assert_refused(self.run_on("Linux", "x86_64"), "could not download")
        self.assertEqual(self.kept(), [])

    def test_an_unsupported_platform_is_told_what_to_do(self) -> None:
        self.assert_refused(self.run_on("Darwin", "x86_64"), "from source")


if __name__ == "__main__":
    unittest.main()
