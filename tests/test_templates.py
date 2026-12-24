"""Template contract tests."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "skill" / "ai-project-discovery" / "assets"
PLACEHOLDER = re.compile(r"\{\{[A-Z0-9_]+\}\}")


class TemplateTests(unittest.TestCase):
    def test_required_templates_exist(self) -> None:
        required = {
            "PROJECT_DISCOVERY.template.md",
            "PROJECT_STATUS.template.md",
            "DECISIONS.template.md",
            "STAGE_GATES.template.md",
            "WIREFRAMES.template.md",
            "DESIGN_SPEC.template.md",
            "PRODUCT_BASELINE.template.md",
            "REVIEW_GUIDE.template.md",
            "CR.template.md",
            "BRANCHING.template.md",
        }
        self.assertEqual({path.name for path in ASSETS.glob("*.template.md")}, required)

    def test_templates_can_be_placeholder_instantiated(self) -> None:
        for path in sorted(ASSETS.glob("*.template.md")):
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertIn("{{", text)
                instantiated = PLACEHOLDER.sub("example", text)
                self.assertNotRegex(instantiated, PLACEHOLDER)
                self.assertNotIn("<待填写", instantiated)
                self.assertNotIn("<project", instantiated.lower())

    def test_discovery_template_requires_evidence_and_confidence(self) -> None:
        text = (ASSETS / "PROJECT_DISCOVERY.template.md").read_text(encoding="utf-8")
        for phrase in ("事实 / 推断 / 建议 / 待确认", "置信度", "项目类型与审核门", "持久化", "前端复杂度", "分发/版本/发布"):
            self.assertIn(phrase, text)

    def test_status_and_decisions_separate_approval_evidence(self) -> None:
        status = (ASSETS / "PROJECT_STATUS.template.md").read_text(encoding="utf-8")
        decisions = (ASSETS / "DECISIONS.template.md").read_text(encoding="utf-8")
        self.assertIn("验证快照", status)
        self.assertIn("文件存在、自评通过、沉默或超时都不是批准", status)
        self.assertIn("批准证据", decisions)
        self.assertIn("只创建记录不等于批准", decisions)

    def test_stage_gates_require_explicit_not_applicable_reasons(self) -> None:
        text = (ASSETS / "STAGE_GATES.template.md").read_text(encoding="utf-8")
        self.assertIn("任何“不适用”都必须写明理由", text)
        self.assertIn("何时重新启用", text)
        self.assertIn("Review Packet", text)

    def test_static_governance_checklist_template_is_removed(self) -> None:
        self.assertFalse((ASSETS / "GOVERNANCE_COVERAGE.template.md").exists())
        skill_text = (ROOT / "skill" / "ai-project-discovery" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("docs/GOVERNANCE_COVERAGE.json", skill_text)
        self.assertIn("逐项枚举当前 contract items", skill_text)
        self.assertNotIn("Git 身份/署名/远端传输、commit 规范、分支/PR/CI", skill_text)

    def test_ui_templates_require_real_artifacts(self) -> None:
        wireframes = (ASSETS / "WIREFRAMES.template.md").read_text(encoding="utf-8")
        design = (ASSETS / "DESIGN_SPEC.template.md").read_text(encoding="utf-8")
        baseline = (ASSETS / "PRODUCT_BASELINE.template.md").read_text(encoding="utf-8")
        self.assertIn("不要用文字描述冒充图稿", wireframes)
        self.assertIn("不要用低保真或文字描述冒充高保真", design)
        self.assertIn("静态图不能冒充 Demo", baseline)
        self.assertIn("正常/空/加载/错误状态", baseline)

    def test_branch_governance_template_requires_explicit_opt_in_and_live_gates(self) -> None:
        text = (ASSETS / "BRANCHING.template.md").read_text(encoding="utf-8")
        for phrase in ("显式 opt-in", "integration queue", "open PR", "branch-ownership.json", "不得把未查询当作通过"):
            self.assertIn(phrase, text)

    def test_no_new_agents_template_is_duplicated_here(self) -> None:
        self.assertFalse((ASSETS / "AGENTS.template.md").exists())


if __name__ == "__main__":
    unittest.main()
