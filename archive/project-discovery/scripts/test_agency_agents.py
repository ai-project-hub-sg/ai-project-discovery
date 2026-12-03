"""Behavior tests for the local Codex role installer; no user directory is touched."""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

import agency_agents as tool


class AgentInstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="agency test path ")
        self.addCleanup(self.temporary.cleanup)
        root = Path(self.temporary.name)
        self.source = root / "source with spaces"
        (self.source / "product").mkdir(parents=True)
        (self.source / "divisions.json").write_text('{"divisions":{"product":{"label":"Product"}}}', encoding="utf-8")
        self.target = root / "Codex Home" / "agents"
        self.body = "\n# Role\n\nFirst section\n\n---\n\nSecond section with `---` inline."
        (self.source / "product" / "one.md").write_text(
            "---\nname: Product Manager\ndescription: Product decisions.\n---\n" + self.body + "\n",
            encoding="utf-8",
        )
        (self.source / "product" / "two.md").write_text(
            "---\nname: Software Architect\ndescription: Architecture decisions.\n---\n"
            "\n# Architect\n\nKeep contracts clear.\n",
            encoding="utf-8",
        )

    def invoke(self, *args: str) -> tuple[int, str, str]:
        output, errors = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = tool.main(list(args))
        return code, output.getvalue(), errors.getvalue()

    def test_missing_then_full_then_idempotent_and_body_is_complete(self) -> None:
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 2)
        self.assertIn("Product Manager: missing", output)
        self.assertIn("Software Architect: missing", output)
        code, output, _ = self.invoke("install", "--source", str(self.source), "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("2 file(s) planned, 0 written", output)
        self.assertFalse(self.target.exists())
        code, _, _ = self.invoke("install", "--source", str(self.source), "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 0)
        role = tomllib.loads((self.target / "product-manager.toml").read_text(encoding="utf-8"))
        self.assertEqual(role["developer_instructions"], self.body)
        self.assertIn("\n---\n", role["developer_instructions"])
        self.assertEqual(len(list(self.target.glob("*.toml"))), 2)
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 0)
        self.assertIn("installed-needs-runtime-check", output)
        code, output, _ = self.invoke("install", "--source", str(self.source), "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 0)
        self.assertIn("0 written", output)

    def test_partial_and_malformed_are_distinct(self) -> None:
        self.target.mkdir(parents=True)
        (self.target / "product-manager.toml").write_text('name = "Product Manager"\ndescription = "short"\n', encoding="utf-8")
        (self.target / "software-architect.toml").write_text('name = "Software Architect"\ninvalid = [\n', encoding="utf-8")
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 2)
        self.assertIn("Product Manager: partial", output)
        self.assertIn("Software Architect: malformed", output)

    def test_conflict_preflight_prevents_any_install(self) -> None:
        self.target.mkdir(parents=True)
        (self.target / "software-architect.toml").write_text(
            'name = "Software Architect"\ndescription = "Custom"\ndeveloper_instructions = "Do custom work"\n',
            encoding="utf-8",
        )
        code, _, errors = self.invoke("install", "--source", str(self.source), "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 2)
        self.assertIn("CONFLICT", errors)
        self.assertFalse((self.target / "product-manager.toml").exists())

    def test_filename_conflict_and_duplicate_identity(self) -> None:
        self.target.mkdir(parents=True)
        (self.target / "product-manager.toml").write_text(
            'name = "Custom Role"\ndescription = "x"\ndeveloper_instructions = "x"\n', encoding="utf-8"
        )
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager")
        self.assertEqual(code, 2)
        self.assertIn("conflict-filename", output)
        (self.target / "product-manager.toml").unlink()
        valid = tool.source_roles(self.source)["Product Manager"].toml()
        (self.target / "first.toml").write_text(valid, encoding="utf-8")
        (self.target / "second.toml").write_text(valid, encoding="utf-8")
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager")
        self.assertEqual(code, 2)
        self.assertIn("conflict-duplicate-name", output)

    def test_codex_home_override(self) -> None:
        codex_home = Path(self.temporary.name) / "isolated Codex Home"
        with patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}):
            code, output, _ = self.invoke("check", "--roles", "Product Manager")
        self.assertEqual(code, 2)
        self.assertIn(str(codex_home / "agents"), output)

    def test_agents_path_regular_file_is_operational_error(self) -> None:
        self.target.parent.mkdir(parents=True)
        self.target.write_text("not a directory", encoding="utf-8")
        code, output, errors = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager")
        self.assertEqual(code, 1)
        self.assertNotIn("Product Manager: missing", output)
        self.assertIn("not a directory", errors)

    def test_unsupported_block_scalar_fails_before_write(self) -> None:
        (self.source / "product" / "two.md").write_text(
            "---\nname: Software Architect\ndescription: >-\n  Architecture decisions.\n---\n# Architect\n",
            encoding="utf-8",
        )
        code, _, errors = self.invoke(
            "install", "--source", str(self.source), "--agents-dir", str(self.target),
            "--roles", "Product Manager,Software Architect",
        )
        self.assertEqual(code, 1)
        self.assertIn("Unsupported YAML block scalar", errors)
        self.assertFalse(self.target.exists())

    def test_git_timeout_is_bounded_and_recoverable(self) -> None:
        with patch.object(tool.subprocess, "run", side_effect=subprocess.TimeoutExpired(["git"], 120)) as run:
            with self.assertRaisesRegex(ValueError, "use --source"):
                tool.git_output("clone", tool.UPSTREAM, str(self.source))
        self.assertEqual(run.call_args.kwargs["timeout"], 120)
        self.assertEqual(run.call_args.kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")

    def test_local_source_install_works_without_git(self) -> None:
        with patch.object(tool.subprocess, "run", side_effect=FileNotFoundError("git not found")):
            code, output, errors = self.invoke(
                "install", "--source", str(self.source), "--agents-dir", str(self.target),
                "--roles", "Product Manager",
            )
        self.assertEqual(code, 0, errors)
        self.assertIn("commit=unknown dirty=unknown", output)
        self.assertTrue((self.target / "product-manager.toml").exists())

    def test_online_source_reports_missing_git(self) -> None:
        with patch.object(tool.subprocess, "run", side_effect=FileNotFoundError("git not found")):
            code, _, errors = self.invoke(
                "install", "--agents-dir", str(self.target), "--roles", "Product Manager"
            )
        self.assertEqual(code, 1)
        self.assertIn("Git executable not found", errors)
        self.assertFalse(self.target.exists())


if __name__ == "__main__":
    unittest.main()
