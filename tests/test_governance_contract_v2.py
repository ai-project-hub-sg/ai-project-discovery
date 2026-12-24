"""Tests for the v2 dual-stack governance-contract consumer."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skill" / "ai-project-discovery" / "scripts" / "governance_contract.py"
VECTORS_FIXTURE = ROOT / "tests" / "fixtures" / "contract-v2" / "test-vectors.json"

spec = importlib.util.spec_from_file_location("governance_contract", SCRIPT)
assert spec is not None and spec.loader is not None
governance_contract = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = governance_contract
spec.loader.exec_module(governance_contract)


MINI_VALIDATE_CORE = r'''#!/usr/bin/env python3
"""mini validate_core fixture：校验 artifact 可解析且 spec_document hash 配对。"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--artifact", required=True)
parser.add_argument("--skill-root", required=True)
args = parser.parse_args()
try:
    artifact = json.loads(Path(args.artifact).read_bytes().decode("utf-8"))
    spec_doc = artifact.get("spec_document") or {}
    spec_path = Path(args.skill_root) / spec_doc.get("path", "")
    if not spec_path.is_file():
        print(f"spec_document 不存在：{spec_path}")
        sys.exit(1)
    actual = hashlib.sha256(spec_path.read_bytes()).hexdigest()
    if actual != spec_doc.get("sha256"):
        print("spec_document hash 失配")
        sys.exit(1)
except SystemExit:
    raise
except Exception as exc:  # noqa: BLE001 - fixture 粗粒度失败即可
    print(f"mini validate_core failure: {exc}")
    sys.exit(1)
print("mini validate_core passed")
'''


MINI_VALIDATE_COVERAGE = r'''#!/usr/bin/env python3
"""mini validate_coverage fixture：结构粗检 + completion 字段存在性。"""
import argparse
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--coverage", required=True)
parser.add_argument("--core", required=True)
parser.add_argument("--profile", action="append", default=[])
args = parser.parse_args()
coverage = json.loads(Path(args.coverage).read_bytes().decode("utf-8"))
errors = []
if coverage.get("artifact_type") != "agents-md-governance.coverage":
    errors.append("artifact_type 非法")
for key in ("protocol", "companion", "profiles", "mappings", "predicates", "obligations", "completion"):
    if key not in coverage:
        errors.append(f"缺少 {key}")
if isinstance(coverage.get("completion"), dict):
    if "core" not in coverage["completion"]:
        errors.append("completion.core 缺失")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("mini v2 coverage validation passed")
'''


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def mini_core_obligations() -> list[dict[str, object]]:
    return [
        {
            "id": "core.alpha-entry",
            "title": "入口文档",
            "level": "core",
            "spec_ref": "references/mini-spec.md#alpha",
            "requirements": [{"type": "capability_mapping", "capability": "agent_entry_document"}],
        },
        {
            "id": "core.beta-decisions",
            "title": "决策记录",
            "level": "core",
            "spec_ref": "references/mini-spec.md#beta",
            "requirements": [
                {"type": "capability_mapping", "capability": "decision_log"},
                {"type": "decision", "value": "基线变更有批准证据"},
            ],
        },
        {
            "id": "core.gamma-git",
            "title": "git 协作",
            "level": "conditional",
            "applies_when": "uses_git",
            "spec_ref": "references/mini-spec.md#gamma",
            "requirements": [{"type": "decision", "value": "git 治理决策"}],
        },
        {
            "id": "core.delta-license",
            "title": "许可证",
            "level": "conditional",
            "applies_when": {"all": ["public_or_distributed", {"not": "uses_agents_constraints"}]},
            "spec_ref": "references/mini-spec.md#delta",
            "requirements": [{"type": "capability_mapping", "capability": "license_file"}],
        },
        {
            "id": "core.epsilon-rec",
            "title": "推荐项",
            "level": "recommended",
            "applies_when": "uses_git",
            "spec_ref": "references/mini-spec.md#epsilon",
            "requirements": [{"type": "human_review", "value": "推荐核对"}],
        },
    ]


def make_mini_core(version: str = "2.0.0") -> dict[str, object]:
    return {
        "contract_type": "agents-md-governance.core-contract",
        "contract_version": version,
        "spec_document": {"path": "references/mini-spec.md", "sha256": "PLACEHOLDER"},
        "obligation_levels": {"core": "", "conditional": "", "recommended": ""},
        "predicates": {
            "uses_git": {"type": "boolean", "unknown": "blocks_completion", "question": "git?"},
            "public_or_distributed": {"type": "boolean", "unknown": "blocks_completion", "question": "public?"},
            "uses_agents_constraints": {"type": "boolean", "unknown": "blocks_completion", "question": "constraints?"},
        },
        "capabilities": {
            "agent_entry_document": {"description": "", "kind": "path", "default": "AGENTS.md", "overridable": True},
            "decision_log": {"description": "", "kind": "path", "default": None, "overridable": True},
            "license_file": {"description": "", "kind": "path", "default": ["LICENSE", "COPYING"], "overridable": True},
        },
        "obligations": mini_core_obligations(),
        "extensions": {},
    }


def make_mini_profile(compatible=(2,)) -> dict[str, object]:
    return {
        "profile_type": "agents-md-governance.profile",
        "id": "mini-profile",
        "version": "1.0.0",
        "description": "mini profile fixture",
        "compatible_core_majors": list(compatible),
        "spec_document": {"path": "references/mini-profile-spec.md", "sha256": "PLACEHOLDER"},
        "predicates": {
            "mini-profile:multi_mode": {"type": "boolean", "unknown": "blocks_completion", "question": "multi?"}
        },
        "capabilities": {
            "mini-profile:enforcement": {"description": "", "kind": "mechanism", "default": None, "overridable": True}
        },
        "obligations": [
            {
                "id": "mode-election",
                "title": "机制选举",
                "level": "conditional",
                "applies_when": "uses_git",
                "spec_ref": "references/mini-profile-spec.md#mode",
                "requirements": [{"type": "decision", "value": "机制选举"}],
            },
            {
                "id": "multi-governance",
                "title": "多模式治理",
                "level": "conditional",
                "applies_when": "mini-profile:multi_mode",
                "spec_ref": "references/mini-profile-spec.md#multi",
                "requirements": [{"type": "capability_mapping", "capability": "mini-profile:enforcement"}],
            },
        ],
        "default_mappings": {},
        "narrows": [],
        "assets": {},
        "extensions": {},
    }


def write_artifact_with_spec_pairing(artifact_path: Path, artifact: dict[str, object], skill_root: Path) -> None:
    spec_rel = (artifact.get("spec_document") or {}).get("path")
    if spec_rel:
        spec_file = skill_root / spec_rel
        spec_file.parent.mkdir(parents=True, exist_ok=True)
        spec_file.write_text("# mini spec\n", encoding="utf-8")
        artifact["spec_document"]["sha256"] = hashlib.sha256(spec_file.read_bytes()).hexdigest()
    write_json(artifact_path, artifact)


def make_v2_fixture(base: Path, core_version: str = "2.0.0", with_profile: bool = True) -> Path:
    """构造 mini v2 artifact 树：<base>/repo/contract-draft/v2 + <base>/skill-root。

    draft 形态刻意把 artifact 放在 skill-root 之外，模拟 activation 前状态。
    """
    draft = base / "repo" / "contract-draft" / "v2"
    draft.mkdir(parents=True, exist_ok=True)
    skill_root = base / "skill-root"
    (skill_root / "references").mkdir(parents=True, exist_ok=True)
    core = make_mini_core(core_version)
    write_artifact_with_spec_pairing(draft / "core.json", core, skill_root)
    (draft / "validate_core.py").write_text(MINI_VALIDATE_CORE, encoding="utf-8")
    (draft / "validate_coverage.py").write_text(MINI_VALIDATE_COVERAGE, encoding="utf-8")
    (draft / "test-vectors.json").write_text(VECTORS_FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
    if with_profile:
        profile = make_mini_profile()
        write_artifact_with_spec_pairing(skill_root / "profiles" / "mini-profile" / "profile.json", profile, skill_root)
    return draft


def run_script(*argv: str, cwd: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *argv],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=cwd,
        check=False,
    )


def rich_v2_input(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "predicates": {
            "uses_git": {"value": True, "source": "repo_evidence", "evidence": ".git 存在"},
            "public_or_distributed": {"value": True, "source": "user_answer", "evidence": "用户确认公开"},
            "uses_agents_constraints": {"value": False, "source": "repo_evidence", "evidence": "无约束区"},
        },
        "mappings": {
            "decision_log": {"value": "docs/DECISIONS.md", "evidence": "项目决策记录位置"},
        },
        "profiles": {},
    }
    data.update(overrides)
    return data


class V2ResolutionTests(unittest.TestCase):
    def test_draft_explicit_input_requires_pairing(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            draft = make_v2_fixture(Path(temp))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.resolve_v2_core(str(draft / "core.json"), None)
            self.assertIn("成对提供", str(caught.exception))

    def test_draft_explicit_input_with_pairing(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            self.assertTrue(resolution.draft)
            self.assertEqual(resolution.skill_root, (base / "skill-root").resolve())

    def test_activation_shape_infers_skill_root(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            skill_root = base / "skill-root"
            active_dir = skill_root / "contract" / "v2"
            active_dir.mkdir(parents=True, exist_ok=True)
            for item in draft.iterdir():
                target = active_dir / item.name
                target.write_bytes(item.read_bytes())
            resolution = governance_contract.resolve_v2_core(str(active_dir / "core.json"), None)
            self.assertFalse(resolution.draft)
            self.assertEqual(resolution.skill_root, skill_root.resolve())

    def test_conflicting_explicit_artifacts_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            args = governance_contract.argparse.Namespace(
                v2_core=str(draft / "core.json"),
                contract=str(base / "other.json"),
                companion_root=str(base / "skill-root"),
                pin_ref=None,
                protocol_major=None,
                selected_by=None,
                existing_coverage=None,
            )
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.resolve_consumption(args, environ={})
            self.assertIn("冲突", str(caught.exception))

    def test_decision_log_selection_requires_pin_ref(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            make_v2_fixture(base)
            args = governance_contract.argparse.Namespace(
                v2_core=None,
                contract=None,
                companion_root=str(base / "skill-root"),
                pin_ref=None,
                protocol_major=2,
                selected_by="decision_log",
                existing_coverage=None,
            )
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.resolve_consumption(args, environ={})
            self.assertIn("pin-ref", str(caught.exception).replace("--", ""))

    def test_coverage_pin_derivation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            v1_coverage = base / "v1.json"
            write_json(v1_coverage, {"companion": {"contract_version": "1.3.0"}})
            v2_coverage = base / "v2.json"
            write_json(v2_coverage, {"protocol": {"major": 2}})
            self.assertEqual(governance_contract.derive_protocol_pin(v1_coverage), 1)
            self.assertEqual(governance_contract.derive_protocol_pin(v2_coverage), 2)

    def test_unsupported_major_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base, core_version="3.0.0")
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.v2_load_core(resolution)
            self.assertIn("unsupported MAJOR", str(caught.exception))


class V2EvaluationTests(unittest.TestCase):
    def make_input_file(self, base: Path, data: object) -> Path:
        path = base / "input.json"
        write_json(path, data)
        return path

    def test_applicability_tri_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            input_data = governance_contract.load_v2_input(self.make_input_file(base, rich_v2_input()))
            result = governance_contract.evaluate_v2(resolution, input_data, None)
            rows = {record["id"]: record for record in result["obligations"]}
            self.assertEqual(rows["core.alpha-entry"]["applicability"], "applicable")
            self.assertEqual(rows["core.gamma-git"]["applicability"], "applicable")
            # all(true, not(false)) = all(true, true) → applicable
            self.assertEqual(rows["core.delta-license"]["applicability"], "applicable")

    def test_unknown_predicate_fact_propagates(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            data = rich_v2_input()
            data["predicates"]["uses_git"] = {"value": "unknown", "source": "not_determined", "reason": "未调查"}
            input_data = governance_contract.load_v2_input(self.make_input_file(base, data))
            result = governance_contract.evaluate_v2(resolution, input_data, None)
            rows = {record["id"]: record for record in result["obligations"]}
            self.assertEqual(rows["core.gamma-git"]["applicability"], "unknown")
            self.assertEqual(rows["core.alpha-entry"]["applicability"], "applicable")

    def test_unregistered_input_predicate_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            data = rich_v2_input()
            data["predicates"]["bogus_predicate"] = {"value": True, "source": "user_answer", "evidence": "x"}
            input_data = governance_contract.load_v2_input(self.make_input_file(base, data))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.evaluate_v2(resolution, input_data, None)
            self.assertIn("未注册谓词", str(caught.exception))

    def test_unregistered_mapping_capability_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            data = rich_v2_input()
            data["mappings"]["bogus_cap"] = {"value": "x"}
            input_data = governance_contract.load_v2_input(self.make_input_file(base, data))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.evaluate_v2(resolution, input_data, None)
            self.assertIn("未注册 capability", str(caught.exception))

    def test_enabled_profile_merges_namespaces(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            data = rich_v2_input()
            data["predicates"]["mini-profile:multi_mode"] = {"value": True, "source": "user_answer", "evidence": "多设备"}
            data["profiles"] = {
                "mini-profile": {"enabled": True, "opt_in_source": "explicit_input", "evidence": "本次显式求值"}
            }
            input_data = governance_contract.load_v2_input(self.make_input_file(base, data))
            result = governance_contract.evaluate_v2(resolution, input_data, None)
            keys = {(record["scope"], record["id"]) for record in result["obligations"]}
            self.assertIn(("mini-profile", "mode-election"), keys)
            self.assertIn(("mini-profile", "multi-governance"), keys)
            rows = {(r["scope"], r["id"]): r for r in result["obligations"]}
            self.assertEqual(rows[("mini-profile", "multi-governance")]["applicability"], "applicable")
            self.assertEqual(result["enabled_profiles"][0]["opt_in_source"], "explicit_input")

    def test_enabled_profile_missing_artifact_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base, with_profile=False)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            data = rich_v2_input()
            data["profiles"] = {
                "mini-profile": {"enabled": True, "opt_in_source": "explicit_input", "evidence": "x"}
            }
            input_data = governance_contract.load_v2_input(self.make_input_file(base, data))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.evaluate_v2(resolution, input_data, None)
            self.assertIn("不得假设 opt-in", str(caught.exception))

    def test_incompatible_profile_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            skill_root = base / "skill-root"
            bad_profile = make_mini_profile(compatible=(3,))
            write_artifact_with_spec_pairing(skill_root / "profiles" / "mini-profile" / "profile.json", bad_profile, skill_root)
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(skill_root))
            data = rich_v2_input()
            data["profiles"] = {
                "mini-profile": {"enabled": True, "opt_in_source": "explicit_input", "evidence": "x"}
            }
            input_data = governance_contract.load_v2_input(self.make_input_file(base, data))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.evaluate_v2(resolution, input_data, None)
            self.assertIn("不兼容", str(caught.exception))

    def test_mapping_probe_any_of(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = base / "project"
            project.mkdir()
            (project / "AGENTS.md").write_text("x", encoding="utf-8")
            (project / "COPYING").write_text("x", encoding="utf-8")
            resolution = governance_contract.resolve_v2_core(str(draft / "core.json"), str(base / "skill-root"))
            input_data = governance_contract.load_v2_input(self.make_input_file(base, rich_v2_input()))
            result = governance_contract.evaluate_v2(resolution, input_data, project)
            license_probe = result["mapping_probes"]["license_file"]
            self.assertTrue(license_probe["exists"])
            self.assertEqual(license_probe["first_existing"], "COPYING")
            entry_probe = result["mapping_probes"]["agent_entry_document"]
            self.assertTrue(entry_probe["exists"])
            decisions_probe = result["mapping_probes"]["decision_log"]
            self.assertFalse(decisions_probe["exists"])

    def test_enabled_profile_requires_opt_in_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            data = rich_v2_input()
            data["profiles"] = {"mini-profile": {"enabled": True, "opt_in_source": "explicit_input"}}
            path = self.make_input_file(base, data)
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.load_v2_input(path)
            self.assertIn("opt-in 证据", str(caught.exception))


class V2CoverageFlowTests(unittest.TestCase):
    def make_project(self, base: Path) -> Path:
        project = base / "project"
        project.mkdir(parents=True, exist_ok=True)
        (project / "AGENTS.md").write_text("# agents\n", encoding="utf-8")
        (project / "LICENSE").write_text("lgpl\n", encoding="utf-8")
        (project / "docs").mkdir(exist_ok=True)
        (project / "docs" / "DECISIONS.md").write_text("# decisions\n", encoding="utf-8")
        return project

    def init_coverage(self, base: Path, draft: Path, project: Path, input_data: object) -> tuple[Path, subprocess.CompletedProcess[str]]:
        input_path = base / "input.json"
        write_json(input_path, input_data)
        output = base / "coverage.json"
        completed = run_script(
            "init-coverage",
            "--v2-core", str(draft / "core.json"),
            "--companion-root", str(base / "skill-root"),
            "--facts", str(input_path),
            "--output", str(output),
            "--project-root", str(project),
        )
        return output, completed

    def test_init_coverage_skeleton_shape(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            output, completed = self.init_coverage(base, draft, project, rich_v2_input())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            coverage = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(coverage["artifact_type"], "agents-md-governance.coverage")
            self.assertEqual(coverage["schema_version"], "2.0.0")
            self.assertEqual(coverage["protocol"], {"major": 2, "selected_by": "explicit_input"})
            ids = [(row["scope"], row["id"]) for row in coverage["obligations"]]
            self.assertIn(("core", "core.alpha-entry"), ids)
            self.assertEqual(coverage["mappings"]["decision_log"]["source"], "project_custom")
            self.assertEqual(coverage["mappings"]["agent_entry_document"]["source"], "core_default")
            self.assertEqual(coverage["mappings"]["license_file"]["value"], ["LICENSE", "COPYING"])
            alpha = next(row for row in coverage["obligations"] if row["id"] == "core.alpha-entry")
            self.assertEqual(alpha["status"], "unknown")
            self.assertTrue(any(ev["type"] == "capability_mapping" for ev in alpha["evidence"]))
            self.assertIn("映射目标存在", alpha["evidence"][0]["note"])
            self.assertEqual(coverage["predicates"]["uses_git"]["value"], True)
            self.assertEqual(coverage["completion"]["core"]["status"], "blocked")
            self.assertEqual(coverage["extensions"], {})

    def test_unmapped_decision_log_absent_from_mappings(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            data = rich_v2_input()
            data["mappings"] = {}
            output, completed = self.init_coverage(base, draft, project, data)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            coverage = json.loads(output.read_text(encoding="utf-8"))
            self.assertNotIn("decision_log", coverage["mappings"])
            beta = next(row for row in coverage["obligations"] if row["id"] == "core.beta-decisions")
            self.assertTrue(any("无有效 mapping" in ev["note"] for ev in beta["evidence"] if ev["type"] == "capability_mapping"))

    def test_validate_and_render_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            output, completed = self.init_coverage(base, draft, project, rich_v2_input())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            validate = run_script(
                "validate-coverage",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                str(output),
            )
            self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)
            self.assertIn("mini v2 coverage validation passed", validate.stdout)
            markdown_path = base / "coverage.md"
            render = run_script(
                "render-coverage",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                str(output),
                "--output", str(markdown_path),
                "--project-name", "fixture",
            )
            self.assertEqual(render.returncode, 0, render.stderr)
            markdown = markdown_path.read_text(encoding="utf-8")
            self.assertIn("protocol major：`2`", markdown)
            self.assertIn("core 维度", markdown)
            self.assertIn("core.alpha-entry", markdown)
            self.assertIn("## Mappings", markdown)

    def test_hash_drift_fail_closed_on_validate(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            output, completed = self.init_coverage(base, draft, project, rich_v2_input())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            core_obj = json.loads((draft / "core.json").read_text(encoding="utf-8"))
            core_obj["obligation_levels"]["core"] = "漂移改写"
            write_json(draft / "core.json", core_obj)
            validate = run_script(
                "validate-coverage",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                str(output),
            )
            self.assertNotEqual(validate.returncode, 0)
            self.assertIn("version/hash", validate.stderr)

    def test_update_completion_recomputes_and_preserves_human_rows(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            output, completed = self.init_coverage(base, draft, project, rich_v2_input())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            coverage = json.loads(output.read_text(encoding="utf-8"))
            for row in coverage["obligations"]:
                if row["applicability"] == "applicable":
                    row["status"] = "covered"
                    row["evidence"] = [{"type": "decision", "value": "人工审核证据"}]
            coverage["extensions"] = {"someowner.future": {"x": 1}}
            write_json(output, coverage)
            update = run_script(
                "update-completion",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                str(output),
            )
            self.assertEqual(update.returncode, 0, update.stderr)
            updated = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(updated["completion"]["core"]["status"], "complete")
            gamma = next(row for row in updated["obligations"] if row["id"] == "core.gamma-git")
            self.assertEqual(gamma["status"], "covered")
            self.assertEqual(gamma["evidence"], [{"type": "decision", "value": "人工审核证据"}])
            self.assertEqual(updated["extensions"], {"someowner.future": {"x": 1}})

    def test_update_completion_applicability_flip_downgrades_status(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            output, completed = self.init_coverage(base, draft, project, rich_v2_input())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            coverage = json.loads(output.read_text(encoding="utf-8"))
            for row in coverage["obligations"]:
                if row["id"] == "core.gamma-git":
                    row["status"] = "covered"
            coverage["predicates"]["uses_git"]["value"] = False
            write_json(output, coverage)
            update = run_script(
                "update-completion",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                str(output),
            )
            self.assertEqual(update.returncode, 0, update.stderr)
            updated = json.loads(output.read_text(encoding="utf-8"))
            gamma = next(row for row in updated["obligations"] if row["id"] == "core.gamma-git")
            self.assertEqual(gamma["applicability"], "not_applicable")
            self.assertEqual(gamma["status"], "unknown")
            self.assertTrue(any(ev.get("value") == "applicability_flipped" for ev in gamma["evidence"]))
            self.assertIn("applicability 翻转", update.stdout)

    def test_unknown_requirement_type_degrades_gracefully(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base, with_profile=False)
            core_obj = json.loads((draft / "core.json").read_text(encoding="utf-8"))
            core_obj["obligations"][0]["requirements"].append({"type": "future_minor_type", "value": "x"})
            spec_file = base / "skill-root" / "references" / "mini-spec.md"
            core_obj["spec_document"]["sha256"] = hashlib.sha256(spec_file.read_bytes()).hexdigest()
            write_json(draft / "core.json", core_obj)
            project = self.make_project(base)
            output, completed = self.init_coverage(base, draft, project, rich_v2_input())
            self.assertEqual(completed.returncode, 0, completed.stderr)
            coverage = json.loads(output.read_text(encoding="utf-8"))
            alpha = next(row for row in coverage["obligations"] if row["id"] == "core.alpha-entry")
            self.assertTrue(
                any("未知 requirement 类型" in ev["note"] for ev in alpha["evidence"] if ev["type"] == "review_note")
            )

    def test_profile_dimension_completion_independent(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            project = self.make_project(base)
            data = rich_v2_input()
            data["predicates"]["mini-profile:multi_mode"] = {"value": False, "source": "user_answer", "evidence": "单设备"}
            data["profiles"] = {
                "mini-profile": {"enabled": True, "opt_in_source": "decision_log", "evidence": "docs/DECISIONS.md#D-x"}
            }
            output, completed = self.init_coverage(base, draft, project, data)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            coverage = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(coverage["profiles"][0]["opt_in_source"], "decision_log")
            multi = next(row for row in coverage["obligations"] if row["id"] == "multi-governance")
            self.assertEqual(multi["applicability"], "not_applicable")
            self.assertIn("mini-profile", coverage["completion"]["profiles"])
            markdown_path = base / "coverage.md"
            render = run_script(
                "render-coverage",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                str(output),
                "--output", str(markdown_path),
            )
            self.assertEqual(render.returncode, 0, render.stderr)
            markdown = markdown_path.read_text(encoding="utf-8")
            self.assertIn("profile `mini-profile` 维度", markdown)


class V2SelftestTests(unittest.TestCase):
    def test_selftest_passes_real_vectors_against_mini_core(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            completed = run_script(
                "selftest-v2",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                "--pretty",
            )
            self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout[:2000])
            report = json.loads(completed.stdout)
            self.assertEqual(report["failed"], 0)
            self.assertGreaterEqual(report["total"], 40)
            categories = {item["category"] for item in report["results"]}
            self.assertEqual(categories, {"hash", "tri_state", "mapping", "completion", "compat"})

    def test_consumer_primitives_match_reference_vectors_in_process(self) -> None:
        vectors = json.loads(VECTORS_FIXTURE.read_text(encoding="utf-8"))
        core = {"predicates": {"uses_git": {}, "public_or_distributed": {}, "uses_agents_constraints": {}}}
        report = governance_contract.run_v2_selftest(core, vectors)
        self.assertEqual(report["failed"], 0, json.dumps(report["failures"], ensure_ascii=False, indent=2))

    def test_selftest_reports_failure_on_tampered_vectors(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            draft = make_v2_fixture(base)
            vectors = json.loads(VECTORS_FIXTURE.read_text(encoding="utf-8"))
            vectors["hash_vectors"][0]["expected_sha256"] = "0" * 64
            tampered = base / "tampered-vectors.json"
            write_json(tampered, vectors)
            completed = run_script(
                "selftest-v2",
                "--v2-core", str(draft / "core.json"),
                "--companion-root", str(base / "skill-root"),
                "--vectors", str(tampered),
            )
            self.assertEqual(completed.returncode, 1)
            report = json.loads(completed.stdout)
            self.assertEqual(report["failed"], 1)


class V2DualStackTests(unittest.TestCase):
    def make_v1_companion(self, root: Path) -> Path:
        scripts = root / "scripts"
        scripts.mkdir(parents=True, exist_ok=True)
        write_json(
            root / "governance-contract.json",
            {
                "skill": "agents-md-authoring",
                "contract_version": "1.99.0",
                "levels": {},
                "predicates": {},
                "items": [],
            },
        )
        (scripts / "evaluate_governance_contract.py").write_text("print('{}')", encoding="utf-8")
        (scripts / "validate_governance_coverage.py").write_text("print('ok')", encoding="utf-8")
        return root

    def test_default_prefers_v1_when_no_v2_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            root = self.make_v1_companion(base / "skill-root")
            args = governance_contract.argparse.Namespace(
                v2_core=None, contract=None, companion_root=str(root),
                pin_ref=None, protocol_major=None, selected_by=None, existing_coverage=None,
            )
            consumption = governance_contract.resolve_consumption(args, environ={})
            self.assertEqual(consumption.major, 1)
            self.assertEqual(consumption.selected_by, "default_prefer_v2")

    def test_default_prefers_v2_when_artifact_present(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            root = self.make_v1_companion(base / "skill-root")
            draft = make_v2_fixture(base)
            active = root / "contract" / "v2"
            active.mkdir(parents=True, exist_ok=True)
            for item in draft.iterdir():
                (active / item.name).write_bytes(item.read_bytes())
            args = governance_contract.argparse.Namespace(
                v2_core=None, contract=None, companion_root=str(root),
                pin_ref=None, protocol_major=None, selected_by=None, existing_coverage=None,
            )
            consumption = governance_contract.resolve_consumption(args, environ={})
            self.assertEqual(consumption.major, 2)
            self.assertEqual(consumption.selected_by, "default_prefer_v2")
            self.assertFalse(consumption.v2.draft)

    def test_protocol_major_explicit_selection(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            root = self.make_v1_companion(base / "skill-root")
            args = governance_contract.argparse.Namespace(
                v2_core=None, contract=None, companion_root=str(root),
                pin_ref=None, protocol_major=1, selected_by=None, existing_coverage=None,
            )
            consumption = governance_contract.resolve_consumption(args, environ={})
            self.assertEqual(consumption.major, 1)
            self.assertEqual(consumption.selected_by, "explicit_input")


if __name__ == "__main__":
    unittest.main()
