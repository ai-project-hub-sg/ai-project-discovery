"""Behavior tests for the optional agency-agents installer; no user directory is touched."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skill" / "ai-project-discovery" / "scripts"))

import agency_agents as tool  # noqa: E402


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

    def install_args(self, *extra: str) -> tuple[str, ...]:
        return (
            "install",
            "--source",
            str(self.source),
            "--agents-dir",
            str(self.target),
            *extra,
        )

    def test_missing_then_full_then_idempotent_and_body_is_complete(self) -> None:
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 2)
        self.assertIn("Product Manager: missing", output)
        self.assertIn("Software Architect: missing", output)
        code, output, _ = self.invoke(*self.install_args("--roles", "Product Manager,Software Architect", "--dry-run"))
        self.assertEqual(code, 0)
        self.assertIn("2 file(s) planned, 0 written", output)
        self.assertFalse(self.target.exists())
        code, _, errors = self.invoke(
            *self.install_args("--roles", "Product Manager,Software Architect", "--authorization", "test approval")
        )
        self.assertEqual(code, 0, errors)
        role = tomllib.loads((self.target / "product-manager.toml").read_text(encoding="utf-8"))
        self.assertEqual(role["developer_instructions"], self.body)
        self.assertIn("\n---\n", role["developer_instructions"])
        self.assertEqual(len(list(self.target.glob("*.toml"))), 2)
        receipt = json.loads((self.target / tool.RECEIPT_NAME).read_text(encoding="utf-8"))
        self.assertEqual(receipt["operations"][-1]["authorization"], "test approval")
        self.assertEqual(receipt["operations"][-1]["roles"], ["Product Manager", "Software Architect"])
        code, output, _ = self.invoke("check", "--agents-dir", str(self.target), "--roles", "Product Manager,Software Architect")
        self.assertEqual(code, 0)
        self.assertIn("installed-needs-runtime-check", output)
        code, output, errors = self.invoke(
            *self.install_args("--roles", "Product Manager,Software Architect", "--authorization", "test approval")
        )
        self.assertEqual(code, 0, errors)
        self.assertIn("0 role files written", output)

    def test_real_install_requires_authorization(self) -> None:
        code, _, errors = self.invoke(*self.install_args("--roles", "Product Manager"))
        self.assertEqual(code, 1)
        self.assertIn("requires --authorization", errors)
        self.assertFalse(self.target.exists())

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
        code, _, errors = self.invoke(
            *self.install_args("--roles", "Product Manager,Software Architect", "--authorization", "test approval")
        )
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
            *self.install_args("--roles", "Product Manager,Software Architect", "--authorization", "test approval")
        )
        self.assertEqual(code, 1)
        self.assertIn("Unsupported YAML block scalar", errors)
        self.assertFalse(self.target.exists())

    def test_git_timeout_is_bounded_and_recoverable(self) -> None:
        with patch.object(tool.subprocess, "run", side_effect=subprocess.TimeoutExpired(["git"], 180)) as run:
            with self.assertRaisesRegex(ValueError, "use --source"):
                tool.git_output("clone", tool.UPSTREAM, str(self.source))
        self.assertEqual(run.call_args.kwargs["timeout"], 180)
        self.assertEqual(run.call_args.kwargs["env"]["GIT_TERMINAL_PROMPT"], "0")

    def test_local_source_install_works_without_git(self) -> None:
        with patch.object(tool.subprocess, "run", side_effect=FileNotFoundError("git not found")):
            code, output, errors = self.invoke(
                *self.install_args("--roles", "Product Manager", "--authorization", "test approval")
            )
        self.assertEqual(code, 0, errors)
        self.assertIn("commit=unknown dirty=unknown", output)
        self.assertTrue((self.target / "product-manager.toml").exists())

    def test_online_source_reports_missing_git(self) -> None:
        with patch.object(tool.subprocess, "run", side_effect=FileNotFoundError("git not found")):
            code, _, errors = self.invoke(
                "install", "--agents-dir", str(self.target), "--roles", "Product Manager", "--authorization", "test approval"
            )
        self.assertEqual(code, 1)
        self.assertIn("Git executable not found", errors)
        self.assertFalse(self.target.exists())

    def test_default_online_fetch_checks_out_pinned_commit(self) -> None:
        calls: list[tuple[tuple[str, ...], Path | None]] = []
        destination_holder: list[Path] = []

        def fake_git(*args: str, cwd: Path | None = None) -> str:
            calls.append((args, cwd))
            if args and args[0] == "clone":
                destination = Path(args[-1])
                destination.mkdir(parents=True)
                destination_holder.append(destination)
                return ""
            if args[:2] == ("rev-parse", "--show-toplevel"):
                return str(destination_holder[-1])
            if args[:2] == ("rev-parse", "HEAD"):
                return tool.PINNED_COMMIT
            if args[:3] == ("remote", "get-url", "origin"):
                return tool.UPSTREAM
            if args[:2] == ("status", "--porcelain"):
                return ""
            return ""

        with patch.object(tool, "git_output", side_effect=fake_git):
            info = tool.fetch_upstream(self.source / "upstream-copy", tool.PINNED_COMMIT, allow_floating=False)
        self.assertIn(("checkout", "--detach", tool.PINNED_COMMIT), [item[0] for item in calls])
        self.assertEqual(info.commit, tool.PINNED_COMMIT)
        self.assertFalse(info.dirty)

    def test_floating_upstream_is_explicit_and_not_default(self) -> None:
        calls: list[tuple[str, ...]] = []

        def fake_git(*args: str, cwd: Path | None = None) -> str:
            calls.append(args)
            if args and args[0] == "clone":
                Path(args[-1]).mkdir(parents=True)
                return ""
            if args[:2] == ("rev-parse", "--show-toplevel"):
                return str(Path(calls[-1][-1]) if calls and calls[-1][0] == "clone" else Path(self.source))
            if args[:2] == ("rev-parse", "HEAD"):
                return "f" * 40
            if args[:3] == ("remote", "get-url", "origin"):
                return tool.UPSTREAM
            if args[:2] == ("status", "--porcelain"):
                return ""
            return ""

        with patch.object(tool, "git_output", side_effect=fake_git):
            tool.fetch_upstream(self.source / "floating-copy", tool.PINNED_COMMIT, allow_floating=True)
        self.assertIn(("clone", "--depth", "1", tool.UPSTREAM, str(self.source / "floating-copy")), calls)
        self.assertNotIn(("checkout", "--detach", tool.PINNED_COMMIT), calls)

    def test_commit_must_be_full_hex(self) -> None:
        with self.assertRaises(ValueError):
            tool.validate_commit("HEAD")
        self.assertEqual(tool.validate_commit("A" * 40), "a" * 40)

    def test_local_source_commit_mismatch_is_rejected(self) -> None:
        info = tool.SourceInfo(str(self.source), "a" * 40, False, False, self.source)
        with patch.object(tool, "inspect_source", return_value=info):
            code, _, errors = self.invoke(
                *self.install_args("--roles", "Product Manager", "--commit", "b" * 40, "--authorization", "test approval")
            )
        self.assertEqual(code, 1)
        self.assertIn("does not match required --commit", errors)


if __name__ == "__main__":
    unittest.main()
