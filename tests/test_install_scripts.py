"""Installer smoke tests using temporary target roots only."""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "ai-project-discovery"


def run_command(command: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=60,
    )


class InstallScriptTests(unittest.TestCase):
    def test_bash_syntax(self) -> None:
        if not shutil.which("bash"):
            self.skipTest("bash not available")
        result = run_command(["bash", "-n", "install.sh"])
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_powershell_parse(self) -> None:
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            self.skipTest("PowerShell/pwsh not available")
        result = run_command([shell, "-NoProfile", "-Command", "[ScriptBlock]::Create((Get-Content -Raw './install.ps1')) > $null"])
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_bash_install_is_idempotent_in_temp_root(self) -> None:
        if not shutil.which("bash"):
            self.skipTest("bash not available")
        with tempfile.TemporaryDirectory(prefix="ai-project-discovery-install-") as tmp:
            root = Path(tmp) / "skill root with spaces"
            first = run_command(["bash", "install.sh", "-t", str(root)])
            self.assertEqual(first.returncode, 0, first.stdout)
            target = root / NAME
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertTrue("symlink:" in first.stdout or "junction:" in first.stdout or "already linked:" in first.stdout)
            second = run_command(["bash", "install.sh", "-t", str(root)])
            self.assertEqual(second.returncode, 0, second.stdout)
            self.assertIn("already linked", second.stdout)

    def test_bash_install_does_not_replace_copy_without_force(self) -> None:
        if not shutil.which("bash"):
            self.skipTest("bash not available")
        with tempfile.TemporaryDirectory(prefix="ai-project-discovery-copy-") as tmp:
            root = Path(tmp)
            target = root / NAME
            target.mkdir()
            (target / "SKILL.md").write_text("old copy\n", encoding="utf-8")
            result = run_command(["bash", "install.sh", "-t", str(root)])
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("skipping", result.stdout)
            self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "old copy\n")

    def test_bash_uninstall_removes_only_link_in_temp_root(self) -> None:
        if not shutil.which("bash"):
            self.skipTest("bash not available")
        with tempfile.TemporaryDirectory(prefix="ai-project-discovery-uninstall-") as tmp:
            root = Path(tmp)
            install = run_command(["bash", "install.sh", "-t", str(root)])
            self.assertEqual(install.returncode, 0, install.stdout)
            target = root / NAME
            uninstall = run_command(["bash", "install.sh", "-u", "-t", str(root)])
            self.assertEqual(uninstall.returncode, 0, uninstall.stdout)
            self.assertIn("removed link", uninstall.stdout)
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
