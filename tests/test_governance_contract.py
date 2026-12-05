"""Tests for the dynamic governance-contract consumer helper."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skill" / "ai-project-discovery" / "scripts" / "governance_contract.py"

spec = importlib.util.spec_from_file_location("governance_contract", SCRIPT)
assert spec is not None and spec.loader is not None
governance_contract = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = governance_contract
spec.loader.exec_module(governance_contract)


MINI_EVALUATOR = r'''#!/usr/bin/env python3
import argparse
import hashlib
import json
import sys
from pathlib import Path

TRUE, FALSE, UNKNOWN = "true", "false", "unknown"

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def eval_node(node, predicates, facts):
    if isinstance(node, str):
        if node not in predicates:
            raise ValueError("unregistered predicate")
        return facts.get(node, UNKNOWN)
    op, value = next(iter(node.items()))
    if op == "not":
        result = eval_node(value, predicates, facts)
        return UNKNOWN if result == UNKNOWN else (FALSE if result == TRUE else TRUE)
    values = [eval_node(child, predicates, facts) for child in value]
    if op == "any":
        if TRUE in values:
            return TRUE
        return UNKNOWN if UNKNOWN in values else FALSE
    if op == "all":
        if FALSE in values:
            return FALSE
        return UNKNOWN if UNKNOWN in values else TRUE
    raise ValueError("bad op")

def names(node):
    if isinstance(node, str):
        return {node}
    op, value = next(iter(node.items()))
    if op == "not":
        return names(value)
    result = set()
    for child in value:
        result.update(names(child))
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--contract", required=True)
    parser.add_argument("--facts")
    parser.add_argument("--supported-major", type=int, required=True)
    args = parser.parse_args()
    raw = Path(args.contract).read_bytes()
    contract = json.loads(raw.decode("utf-8"))
    major = int(contract["contract_version"].split(".", 1)[0])
    if major != args.supported_major:
        print("unsupported major", file=sys.stderr)
        return 1
    predicates = contract["predicates"]
    facts = load(args.facts) if args.facts else {}
    if any(key not in predicates for key in facts):
        print("unregistered fact", file=sys.stderr)
        return 1
    normalized = {key: (UNKNOWN if value == UNKNOWN else (TRUE if value else FALSE)) for key, value in facts.items()}
    items = []
    unknown_ids = []
    for item in contract["items"]:
        applies = item.get("applies_when")
        if applies is None:
            result = TRUE
            unknown_predicates = []
        else:
            result = eval_node(applies, predicates, normalized)
            unknown_predicates = sorted(name for name in names(applies) if normalized.get(name, UNKNOWN) == UNKNOWN)
        applicability = {TRUE: "applicable", FALSE: "not_applicable", UNKNOWN: "unknown"}[result]
        if applicability == "unknown":
            unknown_ids.append(item["id"])
        items.append({
            "id": item["id"],
            "title": item.get("title"),
            "requirement": item.get("requirement"),
            "applicability": applicability,
            "unknown_predicates": unknown_predicates if applies is not None else [],
        })
    output = {
        "contract": {
            "skill": contract.get("skill"),
            "contract_version": contract["contract_version"],
            "sha256": hashlib.sha256(raw).hexdigest(),
            "supported_major": args.supported_major,
            "compatibility": "compatible",
        },
        "predicates": {
            name: {"value": normalized.get(name, UNKNOWN), "source": "provided" if name in normalized else "missing"}
            for name in sorted(predicates)
        },
        "items": items,
        "evaluation": {
            "status": "blocked" if unknown_ids else "complete",
            "unknown_item_ids": unknown_ids,
            "blocking_reasons": (["unknown items: " + ",".join(unknown_ids)] if unknown_ids else []),
        },
    }
    print(json.dumps(output, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
'''


MINI_VALIDATOR = r'''#!/usr/bin/env python3
import argparse
import hashlib
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("coverage")
parser.add_argument("--contract", required=True)
args = parser.parse_args()
contract_raw = Path(args.contract).read_bytes()
contract = json.loads(contract_raw.decode("utf-8"))
coverage = json.loads(Path(args.coverage).read_text(encoding="utf-8"))
expected = [item["id"] for item in contract["items"]]
actual = [item.get("id") for item in coverage.get("items", [])]
errors = []
if actual != expected:
    errors.append("contract items are not enumerated exactly once in contract order")
companion = coverage.get("companion", {})
if companion.get("contract_version") != contract.get("contract_version"):
    errors.append("contract version mismatch")
if companion.get("contract_sha256") != hashlib.sha256(contract_raw).hexdigest():
    errors.append("contract hash mismatch")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print("mini governance coverage validation passed")
'''


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_companion(root: Path, extra_item: bool = True) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    items = [
        {
            "id": "test.core",
            "title": "测试核心项",
            "requirement": "core",
            "required_evidence": [],
            "provided_assets": {},
        },
        {
            "id": "test.conditional",
            "title": "测试条件项",
            "requirement": "conditional",
            "applies_when": {"all": ["alpha"]},
            "required_evidence": [],
            "provided_assets": {},
        },
    ]
    if extra_item:
        items.append(
            {
                "id": "test.new-dynamic-item",
                "title": "模拟 MINOR 新增项",
                "requirement": "recommended",
                "applies_when": {"any": ["beta"]},
                "required_evidence": [],
                "provided_assets": {},
            }
        )
    write_json(
        root / "governance-contract.json",
        {
            "skill": "agents-md-authoring",
            "contract_version": "1.99.0",
            "levels": {},
            "predicates": {"alpha": {}, "beta": {}},
            "items": items,
        },
    )
    (root / "scripts" / "evaluate_governance_contract.py").write_text(MINI_EVALUATOR, encoding="utf-8")
    (root / "scripts" / "validate_governance_coverage.py").write_text(MINI_VALIDATOR, encoding="utf-8")
    return root


def rich_facts(**overrides: object) -> dict[str, object]:
    facts: dict[str, object] = {
        "alpha": {"value": True, "source": "repo_evidence", "evidence": "alpha evidence"},
        "beta": {"value": False, "source": "user_answer", "evidence": "beta evidence"},
    }
    facts.update(overrides)
    return facts


class GovernanceConsumerTests(unittest.TestCase):
    def test_minor_new_contract_item_is_enumerated_dynamically(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            companion = make_companion(base / "companion", extra_item=True)
            facts_path = base / "facts.json"
            write_json(facts_path, rich_facts())
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "evaluate",
                    "--companion-root",
                    str(companion),
                    "--facts",
                    str(facts_path),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            result = json.loads(completed.stdout)
            ids = [item["id"] for item in result["items"]]
            self.assertEqual(ids, ["test.core", "test.conditional", "test.new-dynamic-item"])
            self.assertEqual(result["evaluation"]["status"], "complete")

    def test_init_validate_and_render_coverage_use_dynamic_contract_order(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            companion = make_companion(base / "companion", extra_item=True)
            facts_path = base / "facts.json"
            coverage_path = base / "coverage.json"
            markdown_path = base / "coverage.md"
            write_json(facts_path, rich_facts())
            init = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "init-coverage",
                    "--companion-root",
                    str(companion),
                    "--facts",
                    str(facts_path),
                    "--output",
                    str(coverage_path),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
            self.assertEqual(
                [item["id"] for item in coverage["items"]],
                ["test.core", "test.conditional", "test.new-dynamic-item"],
            )
            self.assertEqual(coverage["items"][1]["status"], "unknown")
            self.assertEqual(coverage["items"][2]["status"], "not_applicable")
            self.assertEqual(coverage["completion"]["status"], "blocked")

            validate = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "validate-coverage",
                    "--companion-root",
                    str(companion),
                    str(coverage_path),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)
            self.assertIn("mini governance coverage validation passed", validate.stdout)

            render = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "render-coverage",
                    "--companion-root",
                    str(companion),
                    str(coverage_path),
                    "--output",
                    str(markdown_path),
                    "--project-name",
                    "fixture",
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(render.returncode, 0, render.stderr)
            markdown = markdown_path.read_text(encoding="utf-8")
            self.assertIn("test.new-dynamic-item", markdown)
            self.assertIn("模拟 MINOR 新增项", markdown)

    def test_unknown_fact_blocks_completion(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            companion = make_companion(base / "companion")
            facts_path = base / "facts.json"
            write_json(
                facts_path,
                rich_facts(beta={"value": "unknown", "source": "not_determined", "reason": "尚未确认 beta"}),
            )
            resolution = governance_contract.resolve_companion(str(companion), None, environ={}, host_candidates=())
            result = governance_contract.evaluate_with_companion(resolution, facts_path)
            self.assertEqual(result["evaluation"]["status"], "blocked")
            dynamic = next(item for item in result["items"] if item["id"] == "test.new-dynamic-item")
            self.assertEqual(dynamic["applicability"], "unknown")
            self.assertEqual(dynamic["unknown_predicates"], ["beta"])

    def test_multiple_distinct_host_candidates_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            first = make_companion(base / "first")
            second = make_companion(base / "second")
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.resolve_companion(None, None, environ={}, host_candidates=(first, second))
            self.assertIn("ambiguous", str(caught.exception))

    def test_missing_reference_tools_is_incompatible(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = make_companion(Path(temp) / "companion")
            (root / "scripts" / "validate_governance_coverage.py").unlink()
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.resolve_companion(str(root), None, environ={}, host_candidates=())
            self.assertIn("incompatible", str(caught.exception))

    def test_conflicting_environment_locations_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            first = make_companion(base / "first")
            second = make_companion(base / "second")
            env = {
                "AGENTS_MD_AUTHORING_HOME": str(first),
                "AGENTS_MD_AUTHORING_CONTRACT": str(second / "governance-contract.json"),
            }
            with self.assertRaises(governance_contract.GovernanceError):
                governance_contract.resolve_companion(None, None, environ=env, host_candidates=())

    def test_coverage_rerender_fails_on_hash_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            companion = make_companion(base / "companion")
            facts_path = base / "facts.json"
            coverage_path = base / "coverage.json"
            write_json(facts_path, rich_facts())
            resolution = governance_contract.resolve_companion(str(companion), None, environ={}, host_candidates=())
            evaluation = governance_contract.evaluate_with_companion(resolution, facts_path)
            artifact = governance_contract.build_coverage_skeleton(evaluation, governance_contract.load_facts(facts_path, True))
            write_json(coverage_path, artifact)
            contract_path = companion / "governance-contract.json"
            contract = json.loads(contract_path.read_text(encoding="utf-8"))
            contract["items"].append(
                {
                    "id": "test.drifted-item",
                    "title": "漂移新增项",
                    "requirement": "recommended",
                    "required_evidence": [],
                    "provided_assets": {},
                }
            )
            write_json(contract_path, contract)
            coverage = json.loads(coverage_path.read_text(encoding="utf-8"))
            with self.assertRaises(governance_contract.GovernanceError) as caught:
                governance_contract.assert_coverage_matches_companion(coverage, contract, resolution)
            self.assertIn("version/hash", str(caught.exception))

    def test_init_facts_is_generated_from_current_contract_predicates(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            companion = make_companion(base / "companion")
            output = base / "facts.json"
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "init-facts",
                    "--companion-root",
                    str(companion),
                    "--output",
                    str(output),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            facts = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(sorted(facts), ["alpha", "beta"])
            self.assertEqual(facts["alpha"]["value"], "unknown")
            self.assertEqual(facts["beta"]["source"], "not_determined")

    def test_init_coverage_requires_fact_evidence_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            companion = make_companion(base / "companion")
            facts_path = base / "facts.json"
            write_json(facts_path, {"alpha": True, "beta": False})
            completed = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "init-coverage",
                    "--companion-root",
                    str(companion),
                    "--facts",
                    str(facts_path),
                    "--output",
                    str(base / "coverage.json"),
                ],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertNotEqual(completed.returncode, 0)
            self.assertIn("必须提供 source/evidence/reason 元数据", completed.stderr)


if __name__ == "__main__":
    unittest.main()
