"""Contract tests for the ai-project-discovery skill layout and boundaries."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skill" / "ai-project-discovery"


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = next((index for index in range(1, len(lines)) if lines[index].strip() == "---"), None)
    if end is None:
        return {}
    result = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            result[key.strip()] = value.strip()
    return result


class SkillContractTests(unittest.TestCase):
    def test_frontmatter_and_trigger_boundary(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        data = frontmatter(text)
        self.assertEqual(data.get("name"), "ai-project-discovery")
        description = data.get("description", "")
        self.assertIn("新项目初始化", description)
        self.assertIn("普通修复", description)
        self.assertIn("agents-md-authoring", description)

    def test_required_files_exist(self) -> None:
        required = [
            "SKILL.md",
            "assets/PROJECT_DISCOVERY.template.md",
            "assets/PROJECT_STATUS.template.md",
            "assets/DECISIONS.template.md",
            "assets/STAGE_GATES.template.md",
            "assets/WIREFRAMES.template.md",
            "assets/DESIGN_SPEC.template.md",
            "assets/PRODUCT_BASELINE.template.md",
            "assets/REVIEW_GUIDE.template.md",
            "assets/CR.template.md",
            "references/discovery-method.md",
            "references/project-type-gates.md",
            "references/role-orchestration.md",
            "references/companion-skills.md",
            "references/agency-agents-security.md",
            "scripts/agency_agents.py",
            "scripts/governance_contract.py",
        ]
        for rel in required:
            with self.subTest(rel=rel):
                self.assertTrue((SKILL_ROOT / rel).is_file())

    def test_companion_and_archive_boundaries(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("agents-md-authoring` 负责", text)
        self.assertIn("缺少该 companion skill", text)
        self.assertIn("不得用过时 fallback 静默生成治理文件", text)
        self.assertIn("旧版 `project-discovery` 已归档", text)
        self.assertIn("角色只是一种可选执行资源", text)
        self.assertIn("治理契约 consumer 核对", text)
        self.assertIn("逐项枚举当前 contract items", text)
        self.assertIn("docs/GOVERNANCE_COVERAGE.json", text)

    def test_companion_contract_is_dynamic_consumer_protocol(self) -> None:
        text = (SKILL_ROOT / "references" / "companion-skills.md").read_text(encoding="utf-8")
        for phrase in (
            "治理契约 consumer 流程",
            "governance-contract.json",
            "逐项枚举",
            "**不得**在本 reference、模板、脚本或目标项目中硬编码第二份治理项清单",
            "evaluate_governance_contract.py",
            "validate-coverage",
            "canonical SHA-256",
        ):
            self.assertIn(phrase, text)
        self.assertNotIn("| 版本/tag/release/CHANGELOG |", text)

    def test_no_contract_item_id_list_is_hardcoded_in_skill_operational_files(self) -> None:
        pattern = re.compile(r"\b(?:core|git|info|agents|ci|release|runtime|branch|license|security|ui|deploy|docs)\.(?!md\b)[a-z0-9-]+")
        files = [SKILL_ROOT / "SKILL.md", SKILL_ROOT / "scripts" / "governance_contract.py"]
        files.extend((SKILL_ROOT / "references").glob("*.md"))
        files.extend((SKILL_ROOT / "assets").glob("*.md"))
        for path in files:
            with self.subTest(path=path.relative_to(SKILL_ROOT)):
                matches = pattern.findall(path.read_text(encoding="utf-8"))
                self.assertEqual(matches, [])

    def test_unverified_codex_metadata_is_not_carried_forward(self) -> None:
        self.assertFalse((SKILL_ROOT / "agents" / "openai.yaml").exists())
        self.assertTrue((ROOT / "archive" / "project-discovery" / "agents" / "openai.yaml").exists())

    def test_agency_tool_is_optional_and_pinned_by_default(self) -> None:
        script = (SKILL_ROOT / "scripts" / "agency_agents.py").read_text(encoding="utf-8")
        reference = (SKILL_ROOT / "references" / "agency-agents-security.md").read_text(encoding="utf-8")
        self.assertIn('PINNED_COMMIT = "8ae6164602c95ca78828b148b9052460ee426885"', script)
        self.assertIn("--allow-floating-upstream", script)
        self.assertIn("--authorization", script)
        self.assertIn("8ae6164602c95ca78828b148b9052460ee426885", reference)
        self.assertIn("不是项目发现流程的必要前提", reference)


if __name__ == "__main__":
    unittest.main()
