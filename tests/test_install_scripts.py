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

    def test_bash_default_install_fails_closed_from_non_main_git_checkout(self) -> None:
        if not shutil.which("bash") or not shutil.which("git"):
            self.skipTest("bash/git not available")
        with tempfile.TemporaryDirectory(prefix="ai-project-discovery-main-guard-") as tmp:
            base = Path(tmp)
            project = base / "project"
            skill = project / "skill" / NAME
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("""---
name: ai-project-discovery
---
""", encoding="utf-8")
            shutil.copy2(ROOT / "install.sh", project / "install.sh")
            init = subprocess.run(
                ["git", "init", "-b", "feat/install-test"],
                cwd=project,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(init.returncode, 0, init.stdout)
            env = os.environ.copy()
            home = base / "home"
            appdata = base / "appdata"
            env.update({"HOME": str(home), "USERPROFILE": str(home), "APPDATA": str(appdata)})
            blocked = subprocess.run(
                ["bash", "install.sh"],
                cwd=project,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(blocked.returncode, 1)
            self.assertIn("must be the primary checkout of branch main", blocked.stdout)
            self.assertFalse((home / ".agents" / "skills" / NAME).exists())

            allowed_env = env.copy()
            allowed_env["AI_PROJECT_DISCOVERY_ALLOW_NON_MAIN_SOURCE"] = "1"
            allowed = subprocess.run(
                ["bash", "install.sh"],
                cwd=project,
                env=allowed_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(allowed.returncode, 0, allowed.stdout)
            self.assertIn("warning: non-main install source explicitly allowed", allowed.stdout)
            self.assertTrue((home / ".agents" / "skills" / NAME / "SKILL.md").is_file())

    def test_powershell_default_install_fails_closed_from_non_main_git_checkout(self) -> None:
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell or not shutil.which("git"):
            self.skipTest("PowerShell/git not available")
        with tempfile.TemporaryDirectory(prefix="ai-project-discovery-ps-main-guard-") as tmp:
            base = Path(tmp)
            project = base / "project"
            skill = project / "skill" / NAME
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("""---
name: ai-project-discovery
---
""", encoding="utf-8")
            shutil.copy2(ROOT / "install.ps1", project / "install.ps1")
            init = subprocess.run(
                ["git", "init", "-b", "feat/install-test"],
                cwd=project,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(init.returncode, 0, init.stdout)
            (project / "seed.txt").write_text("seed\n", encoding="utf-8")
            subprocess.run(["git", "add", "seed.txt"], cwd=project, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.run(
                ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-m", "seed"],
                cwd=project,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            env = os.environ.copy()
            home = base / "home"
            appdata = base / "appdata"
            env.update({"HOME": str(home), "USERPROFILE": str(home), "APPDATA": str(appdata)})
            command = [shell, "-NoProfile"]
            if os.name == "nt":
                command.extend(["-ExecutionPolicy", "Bypass"])
            command.extend(["-File", str(project / "install.ps1")])
            blocked = subprocess.run(
                command,
                cwd=project,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertNotEqual(blocked.returncode, 0, blocked.stdout)
            self.assertIn("must be the primary checkout of branch main", blocked.stdout)
            self.assertFalse((home / ".agents" / "skills" / NAME).exists())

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
