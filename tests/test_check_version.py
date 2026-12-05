"""Tests for VERSION and release tag consistency checks."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "check_version.py"


def write_pyproject(root: Path, version: str) -> None:
    (root / "pyproject.toml").write_text(
        "[project]\n"
        "name = \"example\"\n"
        f"version = \"{version}\"\n",
        encoding="utf-8",
    )


def run_check(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--repo-root", str(root), *args],
        text=True,
        encoding="utf-8",
        errors="replace",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=20,
    )


class VersionCheckTests(unittest.TestCase):
    def test_valid_dev_version_and_matching_pyproject(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("0.1.0-dev\n", encoding="utf-8")
            write_pyproject(root, "0.1.0-dev")
            result = run_check(root, "--pyproject", "pyproject.toml")
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_invalid_version_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("1.0\n", encoding="utf-8")
            result = run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Semantic Versioning", result.stdout)

    def test_dev_version_cannot_be_release_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("0.1.0-dev\n", encoding="utf-8")
            result = run_check(root, "--tag", "v0.1.0")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("不得作为 release tag", result.stdout)

    def test_release_tag_must_match_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("0.1.0\n", encoding="utf-8")
            write_pyproject(root, "0.1.0")
            ok = run_check(root, "--pyproject", "pyproject.toml", "--tag", "v0.1.0", "--require-release")
            self.assertEqual(ok.returncode, 0, ok.stdout)
            mismatch = run_check(root, "--tag", "v0.1.1", "--require-release")
            self.assertNotEqual(mismatch.returncode, 0)
            self.assertIn("不一致", mismatch.stdout)

    def test_pyproject_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("0.1.0-dev\n", encoding="utf-8")
            write_pyproject(root, "0.2.0-dev")
            result = run_check(root, "--pyproject", "pyproject.toml")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("pyproject version", result.stdout)

    def test_version_file_must_be_single_line_with_newline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "VERSION").write_text("0.1.0-dev", encoding="utf-8")
            result = run_check(root)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("一行以换行结尾", result.stdout)


if __name__ == "__main__":
    unittest.main()
