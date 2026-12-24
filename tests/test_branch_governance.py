"""Tests for the optional parallel-development governance capability."""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skill" / "ai-project-discovery"


def load_verify_module():
    spec = importlib.util.spec_from_file_location("verify_tool", ROOT / "tools" / "verify.py")
    if spec is None or spec.loader is None:
        raise AssertionError("cannot load tools/verify.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BranchGovernanceTests(unittest.TestCase):
    def test_self_artifacts_exist_and_are_cross_linked(self) -> None:
        branching = (ROOT / "docs" / "BRANCHING.md").read_text(encoding="utf-8")
        status = (ROOT / "docs" / "PROJECT_STATUS.md").read_text(encoding="utf-8")
        registry = (ROOT / "docs" / "branch-ownership.json").read_text(encoding="utf-8")
        self.assertIn("docs/branch-ownership.json", branching)
        self.assertIn("集成队列", branching)
        self.assertIn("## 集成队列", status)
        self.assertIn("feat/contract-v2-consumer", registry)

    def test_registry_passes_verify_schema_check(self) -> None:
        verify = load_verify_module()
        self.assertEqual(verify.check_branch_ownership_registry(), [])

    def test_ownership_template_is_json_and_uses_schema_v1_shape(self) -> None:
        data = json.loads((SKILL_ROOT / "assets" / "branch-ownership.template.json").read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 1)
        self.assertIsInstance(data["branches"], dict)
        self.assertIsInstance(data["exceptions"], list)
        first_branch = next(iter(data["branches"].values()))
        self.assertIn(first_branch["status"], {"active", "integrated", "inactive"})
        self.assertIsInstance(first_branch["write"], list)

    def test_branch_pattern_validation_and_overlap_detection(self) -> None:
        verify = load_verify_module()
        self.assertTrue(verify.valid_branch_pattern("docs/branch-ownership.json"))
        self.assertTrue(verify.valid_branch_pattern("skill/ai-project-discovery/**"))
        self.assertFalse(verify.valid_branch_pattern("/absolute/path"))
        self.assertFalse(verify.valid_branch_pattern("..\outside"))
        self.assertFalse(verify.valid_branch_pattern("docs/../secret"))
        self.assertTrue(verify.branch_patterns_overlap("docs/**", "docs/PROJECT_STATUS.md"))
        self.assertTrue(verify.branch_patterns_overlap("docs/**", "docs/changes/**"))
        self.assertFalse(verify.branch_patterns_overlap("docs/**", "tests/**"))

    def test_reference_defines_opt_in_boundary_and_coverage_extension(self) -> None:
        text = (SKILL_ROOT / "references" / "parallel-development-governance.md").read_text(encoding="utf-8")
        for phrase in (
            "可选治理能力",
            "显式决策",
            "apd.parallel-development-governance",
            "project_specific_extensions",
            "不冒充 core/profile obligation",
            "两个 active 分支的 write pattern 不得重叠",
        ):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
