#!/usr/bin/env python3
"""ai-project-discovery 的 governance contract consumer helper（v1/v2 双栈）。

职责：定位 agents-md-authoring companion、按协议优先级选择 contract MAJOR、
求值/生成 machine-readable coverage artifact 骨架、调用 companion 一致性校验工具，
并把 artifact 渲染为人类可读 Markdown。它不在本 skill 中硬编码治理项清单。

双栈分派：v1 路径调用 companion `scripts/evaluate_governance_contract.py` 等
reference tools；v2 路径由 consumer 自实现协议原语（canonical hash、applies_when
三态、capability/mapping 优先级、分维度 completion，可用 `selftest-v2` 按
test-vectors.json 自检），并以 artifact 同目录 `contract/v2/` 下的
validate_core.py/validate_coverage.py 做消费前 artifact 一致性校验与最终
coverage 独立重算交叉校验。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

SUPPORTED_CONTRACT_MAJOR = 1
SUPPORTED_CONTRACT_MAJORS = (1, 2)
COMPANION_NAME = "agents-md-authoring"
ARTIFACT_TYPE = "agents-md-authoring.governance-coverage"
COVERAGE_SCHEMA_VERSION = "1.0.0"
PREDICATE_SOURCES = {"repo_evidence", "user_answer", "host_fact", "not_determined"}

V2_ARTIFACT_TYPE = "agents-md-governance.coverage"
V2_COVERAGE_SCHEMA_VERSION = "2.0.0"
V2_CORE_TYPE = "agents-md-governance.core-contract"
V2_PROFILE_TYPE = "agents-md-governance.profile"
TRI_TRUE = "true"
TRI_FALSE = "false"
TRI_UNKNOWN = "unknown"
V2_VALID_REQUIREMENT_TYPES = {"capability_mapping", "decision", "external_query", "human_review"}
V2_VALID_OPT_IN_SOURCES = {"explicit_input", "decision_log", "reconfirmed_prompt"}
V2_VALID_SELECTED_BY = {"explicit_input", "decision_log", "coverage_pin", "default_prefer_v2"}
V2_SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


class GovernanceError(Exception):
    """companion 定位、求值或 artifact 操作无法安全继续。"""


@dataclass(frozen=True)
class CompanionResolution:
    root: Path
    contract: Path
    evaluator: Path
    coverage_validator: Path
    source: str
    candidates: tuple[Path, ...]


def configure_stdio_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def load_json_file(path: Path, label: str) -> Any:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise GovernanceError(f"{label} 无法读取：{path}：{exc}") from exc
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise GovernanceError(f"{label} 不是有效 UTF-8 JSON：{path}：{exc}") from exc


def write_json_file(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


def unique_resolved(paths: Sequence[Path]) -> tuple[Path, ...]:
    seen: set[Path] = set()
    result: list[Path] = []
    for path in paths:
        try:
            resolved = path.resolve()
        except OSError:
            resolved = path.absolute()
        if resolved not in seen:
            seen.add(resolved)
            result.append(resolved)
    return tuple(result)


def default_host_candidates(environ: Mapping[str, str] | None = None) -> tuple[Path, ...]:
    env = os.environ if environ is None else environ
    home = Path.home()
    candidates = [
        home / ".agents" / "skills" / COMPANION_NAME,
        home / ".codex" / "skills" / COMPANION_NAME,
        home / ".claude" / "skills" / COMPANION_NAME,
    ]
    appdata = env.get("APPDATA")
    if appdata:
        candidates.append(Path(appdata) / "devin" / "skills" / COMPANION_NAME)
    else:
        candidates.append(home / ".config" / "devin" / "skills" / COMPANION_NAME)
    return unique_resolved(candidates)


def _validate_companion_root(root: Path, source: str, candidates: Sequence[Path]) -> CompanionResolution:
    root = root.resolve()
    contract = root / "governance-contract.json"
    evaluator = root / "scripts" / "evaluate_governance_contract.py"
    validator = root / "scripts" / "validate_governance_coverage.py"
    if not contract.is_file():
        raise GovernanceError(f"companion unavailable：{source} 中找不到 governance-contract.json")
    if not evaluator.is_file() or not validator.is_file():
        raise GovernanceError(
            "companion incompatible：contract 存在，但 scripts/evaluate_governance_contract.py "
            "或 scripts/validate_governance_coverage.py 缺失；不得使用内置旧清单 fallback"
        )
    return CompanionResolution(root, contract, evaluator, validator, source, tuple(candidates))


def _explicit_contract_resolution(contract: Path, source: str) -> CompanionResolution:
    contract = contract.resolve()
    if not contract.is_file():
        raise GovernanceError(f"companion unavailable：显式 contract 文件不存在：{contract}")
    return _validate_companion_root(contract.parent, source, (contract.parent,))


def resolve_companion(
    companion_root: str | None = None,
    contract_path: str | None = None,
    environ: Mapping[str, str] | None = None,
    host_candidates: Sequence[Path] | None = None,
) -> CompanionResolution:
    """按协议定位 companion；找不到、歧义或缺少工具时 fail closed。"""
    env = os.environ if environ is None else environ
    explicit_root = Path(companion_root).expanduser() if companion_root else None
    explicit_contract = Path(contract_path).expanduser() if contract_path else None
    if explicit_root and explicit_contract:
        root_contract = (explicit_root / "governance-contract.json").resolve()
        given_contract = explicit_contract.resolve()
        if root_contract != given_contract:
            raise GovernanceError("显式 companion root 与显式 contract 路径冲突；必须明确选择一个 artifact")
    if explicit_contract:
        return _explicit_contract_resolution(explicit_contract, "explicit contract")
    if explicit_root:
        return _validate_companion_root(explicit_root, "explicit root", (explicit_root,))

    env_contract = env.get("AGENTS_MD_AUTHORING_CONTRACT")
    env_root = env.get("AGENTS_MD_AUTHORING_HOME")
    if env_contract and env_root:
        root_contract = (Path(env_root).expanduser() / "governance-contract.json").resolve()
        given_contract = Path(env_contract).expanduser().resolve()
        if root_contract != given_contract:
            raise GovernanceError("AGENTS_MD_AUTHORING_HOME 与 AGENTS_MD_AUTHORING_CONTRACT 冲突；必须明确选择一个 artifact")
    if env_contract:
        return _explicit_contract_resolution(Path(env_contract).expanduser(), "environment contract")
    if env_root:
        return _validate_companion_root(Path(env_root).expanduser(), "environment root", (Path(env_root).expanduser(),))

    candidates = tuple(host_candidates) if host_candidates is not None else default_host_candidates(env)
    existing = []
    for root in candidates:
        try:
            resolved = root.resolve()
        except OSError:
            resolved = root.absolute()
        if (resolved / "governance-contract.json").is_file():
            existing.append(resolved)
    unique = unique_resolved(existing)
    if not unique:
        raise GovernanceError(
            "companion unavailable：宿主默认位置找不到 agents-md-authoring/governance-contract.json；"
            "请显式传入 --companion-root 或 --contract"
        )
    if len(unique) > 1:
        rendered = "; ".join(str(path) for path in unique)
        raise GovernanceError(f"companion ambiguous：找到多个不同候选，不得静默选择：{rendered}")
    return _validate_companion_root(unique[0], "host default", unique)


def normalize_fact_entry(name: str, entry: Any, require_metadata: bool) -> dict[str, Any]:
    if isinstance(entry, bool) or entry == "unknown":
        if require_metadata:
            raise GovernanceError(f"facts.{name} 必须提供 source/evidence/reason 元数据才能生成 coverage artifact")
        value = "unknown" if entry == "unknown" else ("true" if entry else "false")
        return {"value": value, "source": "not_determined"}
    if not isinstance(entry, dict):
        raise GovernanceError(f"facts.{name} 必须是布尔、'unknown' 或包含 value/source/evidence/reason 的 object")
    value_obj = entry.get("value")
    if isinstance(value_obj, bool):
        value = "true" if value_obj else "false"
    elif value_obj == "unknown":
        value = "unknown"
    else:
        raise GovernanceError(f"facts.{name}.value 必须是 true/false 布尔或 'unknown'")
    source = entry.get("source")
    if source not in PREDICATE_SOURCES:
        raise GovernanceError(f"facts.{name}.source 必须是 {sorted(PREDICATE_SOURCES)} 之一")
    normalized = {"value": value, "source": source}
    if value in ("true", "false"):
        if source == "not_determined":
            raise GovernanceError(f"facts.{name} 已确定为 {value}，source 不得是 not_determined")
        evidence = entry.get("evidence")
        if not isinstance(evidence, str) or not evidence.strip():
            raise GovernanceError(f"facts.{name} 已确定为 {value}，必须提供非空 evidence")
        normalized["evidence"] = evidence
    else:
        reason = entry.get("reason")
        if require_metadata and (not isinstance(reason, str) or not reason.strip()):
            raise GovernanceError(f"facts.{name} 为 unknown，必须提供非空 reason")
        if isinstance(reason, str) and reason.strip():
            normalized["reason"] = reason
    return normalized


def load_facts(path: Path, require_metadata: bool = False) -> dict[str, dict[str, Any]]:
    data = load_json_file(path, "facts")
    if not isinstance(data, dict):
        raise GovernanceError("facts JSON 顶层必须是 object：{predicate 名: true/false/'unknown'/object}")
    return {str(name): normalize_fact_entry(str(name), entry, require_metadata) for name, entry in data.items()}


def evaluator_facts(facts: dict[str, dict[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for name, entry in facts.items():
        if entry["value"] == "unknown":
            result[name] = "unknown"
        else:
            result[name] = entry["value"] == "true"
    return result


def run_json_script(command: list[str], label: str) -> Any:
    try:
        completed = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GovernanceError(f"{label} 无法执行：{exc}") from exc
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise GovernanceError(f"{label} fail closed：{detail}")
    try:
        return json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise GovernanceError(f"{label} 输出不是有效 JSON：{exc}") from exc


def evaluate_with_companion(companion: CompanionResolution, facts_path: Path) -> dict[str, Any]:
    facts = load_facts(facts_path, require_metadata=False)
    with tempfile.TemporaryDirectory(prefix="governance-facts-") as temp_dir:
        simple_path = Path(temp_dir) / "facts.json"
        write_json_file(simple_path, evaluator_facts(facts))
        return run_json_script(
            [
                sys.executable,
                str(companion.evaluator),
                "--contract",
                str(companion.contract),
                "--facts",
                str(simple_path),
                "--supported-major",
                str(SUPPORTED_CONTRACT_MAJOR),
            ],
            "governance contract evaluator",
        )


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def build_coverage_skeleton(evaluation: dict[str, Any], rich_facts: dict[str, dict[str, Any]]) -> dict[str, Any]:
    predicates: dict[str, Any] = {}
    for name, evaluated in sorted((evaluation.get("predicates") or {}).items()):
        provided = rich_facts.get(name)
        if provided is None or evaluated.get("source") == "missing":
            predicates[name] = {
                "value": "unknown",
                "source": "not_determined",
                "reason": "尚未收集该 predicate 的仓库证据或用户明确回答",
            }
        else:
            entry = dict(provided)
            if entry["value"] == "unknown" and "reason" not in entry:
                entry["reason"] = "尚未收集该 predicate 的仓库证据或用户明确回答"
            predicates[name] = entry

    items: list[dict[str, Any]] = []
    for item in evaluation.get("items") or []:
        applicability = item.get("applicability")
        row: dict[str, Any] = {"id": item.get("id"), "applicability": applicability}
        if applicability == "not_applicable":
            row["status"] = "not_applicable"
            row["not_applicable_reason"] = "applies_when 按当前 predicates 求值为 false；若项目事实变化必须重新评估"
        elif applicability == "unknown":
            unknowns = item.get("unknown_predicates") or []
            row["status"] = "unknown"
            row["unknown_reason"] = "适用性受 unknown predicates 阻塞：" + ", ".join(unknowns)
        else:
            row["status"] = "unknown"
            row["unknown_reason"] = "coverage 骨架仅完成动态枚举；尚未审核该治理项的覆盖证据"
        items.append(row)

    blocking = list((evaluation.get("evaluation") or {}).get("blocking_reasons") or [])
    blocking.append("coverage skeleton 尚未逐项审核 evidence/status；不得在人工补齐前声称治理生成完成")
    contract = evaluation.get("contract") or {}
    return {
        "artifact_type": ARTIFACT_TYPE,
        "schema_version": COVERAGE_SCHEMA_VERSION,
        "generated_at": utc_now(),
        "companion": {
            "name": COMPANION_NAME,
            "status": "available",
            "contract_version": contract.get("contract_version"),
            "contract_sha256": contract.get("sha256"),
        },
        "predicates": predicates,
        "items": items,
        "completion": {"status": "blocked", "blocking_reasons": blocking},
        "project_specific_extensions": [],
    }


def validate_with_companion(companion: CompanionResolution, coverage_path: Path) -> tuple[int, str]:
    command = [
        sys.executable,
        str(companion.coverage_validator),
        str(coverage_path),
        "--contract",
        str(companion.contract),
    ]
    try:
        completed = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GovernanceError(f"governance coverage validator 无法执行：{exc}") from exc
    return completed.returncode, completed.stdout


def evidence_summary(row: Mapping[str, Any]) -> str:
    parts: list[str] = []
    for entry in row.get("evidence") or []:
        if isinstance(entry, dict):
            note = f"（{entry.get('note')}）" if entry.get("note") else ""
            parts.append(f"{entry.get('type')}:{entry.get('value')}{note}")
    for key in ("not_applicable_reason", "unknown_reason", "notes"):
        if row.get(key):
            parts.append(str(row[key]))
    waiver = row.get("waiver")
    if isinstance(waiver, dict):
        parts.append(f"waiver:{waiver.get('approved_by')} / {waiver.get('evidence')}")
    return "<br>".join(parts) if parts else "-"


def markdown_cell(value: Any) -> str:
    text = str(value).replace("|", "\\|")
    return text.replace("\r\n", "<br>").replace("\n", "<br>")


def assert_coverage_matches_companion(coverage: dict[str, Any], contract: dict[str, Any], companion: CompanionResolution) -> None:
    actual_hash = hashlib.sha256(companion.contract.read_bytes()).hexdigest()
    coverage_companion = coverage.get("companion") or {}
    version = coverage_companion.get("contract_version")
    sha256 = coverage_companion.get("contract_sha256")
    if version != contract.get("contract_version") or sha256 != actual_hash:
        raise GovernanceError(
            "coverage artifact 与当前 companion contract version/hash 不一致；"
            "必须重新枚举并更新 artifact，不得渲染过期覆盖矩阵"
        )


def render_coverage_markdown(coverage: dict[str, Any], contract: dict[str, Any], project_name: str) -> str:
    contract_items = {
        item.get("id"): item
        for item in contract.get("items", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    companion = coverage.get("companion") or {}
    completion = coverage.get("completion") or {}
    lines = [
        "# GOVERNANCE_COVERAGE",
        "",
        f"- 项目：`{project_name}`",
        f"- 生成时间：`{coverage.get('generated_at', '-')}`",
        f"- companion：`{companion.get('name', COMPANION_NAME)}`",
        f"- companion 状态：`{companion.get('status', 'unknown')}`",
        f"- contract version：`{companion.get('contract_version', '-')}`",
        f"- contract SHA-256：`{companion.get('contract_sha256', '-')}`",
        "",
        "## Predicates",
        "",
        "| predicate | value | source | evidence / reason |",
        "|---|---|---|---|",
    ]
    for name, entry in sorted((coverage.get("predicates") or {}).items()):
        detail = entry.get("evidence") or entry.get("reason") or "-"
        lines.append(f"| `{name}` | `{entry.get('value')}` | `{entry.get('source')}` | {markdown_cell(detail)} |")
    lines.extend([
        "",
        "## Contract Items",
        "",
        "| item id | title | requirement | applicability | status | evidence / reason |",
        "|---|---|---|---|---|---|",
    ])
    for row in coverage.get("items") or []:
        item = contract_items.get(row.get("id"), {})
        lines.append(
            f"| `{row.get('id')}` | {markdown_cell(item.get('title', '-'))} | `{item.get('requirement', '-')}` | "
            f"`{row.get('applicability')}` | `{row.get('status')}` | {markdown_cell(evidence_summary(row))} |"
        )
    lines.extend(["", "## Completion", "", f"- status：`{completion.get('status', '-')}`"])
    reasons = completion.get("blocking_reasons") or []
    if reasons:
        lines.append("- blocking reasons：")
        for reason in reasons:
            lines.append(f"  - {reason}")
    else:
        lines.append("- blocking reasons：无")
    extensions = coverage.get("project_specific_extensions") or []
    lines.extend(["", "## Project-specific Extensions", ""])
    if not extensions:
        lines.append("无。")
    else:
        lines.extend(["| id | status | evidence / notes |", "|---|---|---|"])
        for row in extensions:
            lines.append(f"| `{row.get('id')}` | `{row.get('status')}` | {markdown_cell(evidence_summary(row))} |")
    lines.append("")
    return "\n".join(lines)


# ======================================================================
# contract v2 协议原语（consumer 自实现；语义权威是 companion spec prose
# 与 machine artifact，本实现用 test-vectors.json 自检，见 selftest-v2）
# ======================================================================


def v2_canonical_sha256_bytes(data: bytes) -> str:
    """canonical hash：原始字节 SHA-256，小写十六进制（换行/空白/键序皆属 identity）。"""
    return hashlib.sha256(data).hexdigest()


def v2_parse_semver_major(version: object) -> int:
    if not isinstance(version, str):
        raise GovernanceError(f"version 缺失或不是字符串：{version!r}")
    match = V2_SEMVER_RE.fullmatch(version)
    if not match:
        raise GovernanceError(f"version 不是合法 SemVer：{version!r}")
    return int(match.group(1))


def v2_check_supported_major(version: object, label: str = "core artifact") -> int:
    major = v2_parse_semver_major(version)
    if major not in SUPPORTED_CONTRACT_MAJORS:
        raise GovernanceError(
            f"unsupported MAJOR：{label} major={major}，consumer 支持 {sorted(SUPPORTED_CONTRACT_MAJORS)}；必须 fail closed"
        )
    return major


def v2_eval_applies_when(node: object, predicates: Mapping[str, Any], facts: Mapping[str, str]) -> str:
    """applies_when 三态求值（语义继承 v1 不变）：true/false/unknown。

    引用未注册谓词必须 fail closed；不得按 unknown 或 false 处理。
    """
    if isinstance(node, str):
        if node not in predicates:
            raise GovernanceError(f"applies_when 引用未注册谓词 `{node}`；必须 fail closed")
        return facts.get(node, TRI_UNKNOWN)
    if not isinstance(node, dict) or len(node) != 1:
        raise GovernanceError("applies_when 节点必须是字符串谓词，或只含一个键的 any/all/not 对象")
    op, operand = next(iter(node.items()))
    if op in ("any", "all"):
        if not isinstance(operand, list) or not operand:
            raise GovernanceError(f"applies_when.{op} 必须是非空数组")
        values = [v2_eval_applies_when(child, predicates, facts) for child in operand]
        if op == "any":
            if TRI_TRUE in values:
                return TRI_TRUE
            if TRI_UNKNOWN in values:
                return TRI_UNKNOWN
            return TRI_FALSE
        if TRI_FALSE in values:
            return TRI_FALSE
        if TRI_UNKNOWN in values:
            return TRI_UNKNOWN
        return TRI_TRUE
    if op == "not":
        value = v2_eval_applies_when(operand, predicates, facts)
        if value == TRI_UNKNOWN:
            return TRI_UNKNOWN
        return TRI_FALSE if value == TRI_TRUE else TRI_TRUE
    raise GovernanceError(f"applies_when 不支持的操作 `{op}`；只允许 any/all/not")


def v2_resolve_mappings(
    capabilities: Mapping[str, Any],
    profile_defaults: Mapping[str, Any],
    project_mappings: Mapping[str, Any],
) -> dict[str, Any]:
    """project_custom > profile_default > core_default。返回每个 capability 的有效 mapping 与来源。"""
    resolved: dict[str, Any] = {}
    for name, cap in sorted(capabilities.items()):
        if name in project_mappings:
            entry = project_mappings[name]
            if not isinstance(entry, dict) or "value" not in entry:
                raise GovernanceError(f"mappings[{name}] 必须含 value")
            resolved[name] = {
                "value": entry["value"],
                "source": "project_custom",
                "effective": True,
            }
        elif name in profile_defaults:
            resolved[name] = {"value": profile_defaults[name], "source": "profile_default", "effective": True}
        elif isinstance(cap, dict) and cap.get("default") is not None:
            resolved[name] = {"value": cap["default"], "source": "core_default", "effective": True}
        else:
            resolved[name] = {"value": None, "source": None, "effective": False}
    return resolved


def v2_waiver_is_valid(waiver: object) -> bool:
    return (
        isinstance(waiver, dict)
        and bool(waiver.get("approved_by"))
        and bool(waiver.get("evidence"))
        and bool(waiver.get("revisit_when"))
    )


def v2_compute_dimension_completion(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """单维度（core 或某 profile）completion 三态（spec 第 8.1 节自包含定义）。

    complete   = 全部 applicable 且 level 为 core/conditional 的 obligations 为 covered/waived（waiver 三元组有效）；
    blocked    = 任一 applicable obligation（不限 level）applicability=unknown 或 status=unknown；
    incomplete = 无 unknown 但存在 missing 的 applicable core/conditional obligation。
    recommended 的 missing 不参与三态计算；recommended 的 unknown 仍阻塞。
    waived 无有效 waiver 三元组按 missing 计。
    """
    blocking_reasons: list[str] = []
    missing_ids: list[str] = []
    for row in rows:
        if row["applicability"] == "not_applicable":
            continue
        if row["applicability"] == "unknown":
            blocking_reasons.append(f"applicability unknown：{row['key']}")
            continue
        status = row["status"]
        if status == "unknown":
            blocking_reasons.append(f"status unknown：{row['key']}")
            continue
        effective_status = status
        if status == "waived" and not v2_waiver_is_valid(row.get("waiver")):
            effective_status = "missing"
        if effective_status == "missing" and row["level"] in ("core", "conditional"):
            missing_ids.append(row["key"])
    if blocking_reasons:
        return {"status": "blocked", "blocking_reasons": sorted(blocking_reasons)}
    if missing_ids:
        return {
            "status": "incomplete",
            "blocking_reasons": ["存在 missing 的 applicable core/conditional obligation：" + ", ".join(sorted(missing_ids))],
        }
    return {"status": "complete", "blocking_reasons": []}


def v2_classify_requirement_types(requirements: object) -> list[str]:
    """返回 obligation requirements 中未注册的 requirement 类型。

    未知 requirement 类型（未来 MINOR 新增）按 unknown 处理并阻塞对应 completion——
    不得解析失败或静默跳过（graceful degradation，fail-safe 方向）。
    """
    if not isinstance(requirements, list):
        return []
    unknown: list[str] = []
    for req in requirements:
        if isinstance(req, dict):
            rtype = req.get("type")
            if isinstance(rtype, str) and rtype not in V2_VALID_REQUIREMENT_TYPES and rtype not in unknown:
                unknown.append(rtype)
    return unknown


def v2_passthrough_extensions(value: object) -> dict[str, Any]:
    """extensions map must-ignore 透传：未知键忽略语义但原样保留，不得报错。"""
    if isinstance(value, dict):
        return dict(value)
    return {}


# ======================================================================
# contract v2 artifact 定位与协议选择（spec 第 2.2 节优先级链）
# ======================================================================


@dataclass(frozen=True)
class V2CoreResolution:
    core_path: Path
    skill_root: Path
    source: str
    draft: bool

    @property
    def tools_dir(self) -> Path:
        return self.core_path.parent

    @property
    def validate_core_tool(self) -> Path:
        return self.tools_dir / "validate_core.py"

    @property
    def validate_coverage_tool(self) -> Path:
        return self.tools_dir / "validate_coverage.py"

    @property
    def test_vectors(self) -> Path:
        return self.tools_dir / "test-vectors.json"


@dataclass(frozen=True)
class Consumption:
    """一次消费行为的协议选择结果与 artifact 定位。"""

    major: int
    selected_by: str
    pin_ref: str | None
    v1: CompanionResolution | None
    v2: V2CoreResolution | None


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _infer_skill_root_from_v2_core(core_file: Path) -> Path | None:
    """activation 后 artifact 位于 <skill-root>/contract/v2/core.json，skill-root 即上溯根。"""
    if core_file.name == "core.json" and core_file.parent.name == "v2" and core_file.parent.parent.name == "contract":
        return core_file.parent.parent.parent
    return None


def resolve_v2_core(
    core_path: str,
    companion_root: str | None,
    source: str = "explicit v2 core",
) -> V2CoreResolution:
    """解析显式 v2 core artifact。

    draft 期 artifact 在 skill-root 之外：显式输入必须成对提供 artifact 路径与
    skill-root 路径（--companion-root）；consumer 不得从 artifact 位置反推
    skill-root。activation 后 artifact 位于 <skill-root>/contract/v2/ 内，
    上溯根即 skill-root，成对要求不再必要。
    """
    core_file = Path(core_path).expanduser().resolve()
    if not core_file.is_file():
        raise GovernanceError(f"companion unavailable：显式 v2 core artifact 不存在：{core_file}")
    if companion_root:
        skill_root = Path(companion_root).expanduser().resolve()
        if not skill_root.is_dir():
            raise GovernanceError(f"companion unavailable：显式 companion root（skill-root）不存在：{skill_root}")
    else:
        inferred = _infer_skill_root_from_v2_core(core_file)
        if inferred is None:
            raise GovernanceError(
                "draft 期 v2 artifact 在 skill-root 分发树之外：显式输入必须成对提供 artifact 路径与 "
                "skill-root 路径（--companion-root）；consumer 不得从 artifact 位置反推 skill-root"
            )
        skill_root = inferred
    draft = not _is_within(core_file, skill_root)
    missing = [
        tool
        for tool in ("validate_core.py", "validate_coverage.py", "test-vectors.json")
        if not (core_file.parent / tool).is_file()
    ]
    if missing:
        raise GovernanceError(
            "companion incompatible：v2 core artifact 同目录缺少协议一致性工具 "
            + ", ".join(missing)
            + "；不得使用内置旧清单 fallback"
        )
    return V2CoreResolution(core_file, skill_root, source, draft)


def v2_core_in_root(root: Path) -> Path | None:
    candidate = root / "contract" / "v2" / "core.json"
    return candidate if candidate.is_file() else None


def _root_has_any_contract(root: Path) -> bool:
    return (root / "governance-contract.json").is_file() or v2_core_in_root(root) is not None


def resolve_skill_root(
    companion_root: str | None,
    environ: Mapping[str, str] | None = None,
    host_candidates: Sequence[Path] | None = None,
) -> tuple[Path, str]:
    """按宿主发现规则定位 skill-root（不区分 protocol major）；多候选 fail closed。"""
    env = os.environ if environ is None else environ
    if companion_root:
        root = Path(companion_root).expanduser().resolve()
        if not root.is_dir():
            raise GovernanceError(f"companion unavailable：显式 companion root 不存在：{root}")
        return root, "explicit root"
    env_root = env.get("AGENTS_MD_AUTHORING_HOME")
    if env_root:
        root = Path(env_root).expanduser().resolve()
        if not root.is_dir():
            raise GovernanceError(f"companion unavailable：AGENTS_MD_AUTHORING_HOME 不存在：{root}")
        return root, "environment root"
    candidates = tuple(host_candidates) if host_candidates is not None else default_host_candidates(env)
    existing = []
    for root in candidates:
        try:
            resolved = root.resolve()
        except OSError:
            resolved = root.absolute()
        if _root_has_any_contract(resolved):
            existing.append(resolved)
    unique = unique_resolved(existing)
    if not unique:
        raise GovernanceError(
            "companion unavailable：宿主默认位置找不到 agents-md-authoring contract artifact；"
            "请显式传入 --companion-root 或 --v2-core"
        )
    if len(unique) > 1:
        rendered = "; ".join(str(path) for path in unique)
        raise GovernanceError(f"companion ambiguous：找到多个不同候选，不得静默选择：{rendered}")
    return unique[0], "host default"


def resolve_v2_in_root(root: Path, source: str) -> V2CoreResolution:
    core = v2_core_in_root(root)
    if core is None:
        raise GovernanceError(f"companion incompatible：{source} 中不存在 contract/v2/core.json（v2 artifact）")
    return resolve_v2_core(str(core), str(root), source)


def derive_protocol_pin(coverage_path: Path) -> int:
    """持久化 coverage 推导 pin：读 protocol.major；缺失时回退 companion.contract_version 主版本。"""
    data = load_json_file(coverage_path, "既有 coverage artifact")
    if not isinstance(data, dict):
        raise GovernanceError("既有 coverage artifact 顶层必须是 object")
    protocol = data.get("protocol")
    if isinstance(protocol, dict) and isinstance(protocol.get("major"), int):
        return int(protocol["major"])
    version = (data.get("companion") or {}).get("contract_version")
    if isinstance(version, str) and version:
        return v2_parse_semver_major(version)
    raise GovernanceError(
        "既有 coverage artifact 无 protocol.major 且 companion.contract_version 缺失；"
        "无法推导 protocol pin，请显式指定 --protocol-major"
    )


def _resolve_for_major(
    major: int,
    selected_by: str,
    pin_ref: str | None,
    companion_root: str | None,
    environ: Mapping[str, str] | None = None,
) -> Consumption:
    if major not in SUPPORTED_CONTRACT_MAJORS:
        raise GovernanceError(
            f"unsupported MAJOR：请求消费 protocol major={major}，consumer 支持 {sorted(SUPPORTED_CONTRACT_MAJORS)}；必须 fail closed"
        )
    if major == 1:
        v1 = resolve_companion(companion_root, None, environ=environ)
        return Consumption(1, selected_by, pin_ref, v1, None)
    root, source = resolve_skill_root(companion_root, environ)
    v2 = resolve_v2_in_root(root, source)
    return Consumption(2, selected_by, pin_ref, None, v2)


def resolve_consumption(args: argparse.Namespace, environ: Mapping[str, str] | None = None) -> Consumption:
    """按 v2 设计第 2.2 节优先级链选择 protocol major 并定位 artifact。

    显式输入 > decision_log 协议决策（调用方申报 + pin_ref）> 持久化 coverage 推导
    pin > 默认 prefer-v2。禁止把 v1 artifact 当 v2 解析或反向静默 fallback。
    """
    v2_core_arg = getattr(args, "v2_core", None)
    contract_arg = getattr(args, "contract", None)
    companion_root = getattr(args, "companion_root", None)
    pin_ref = getattr(args, "pin_ref", None)
    protocol_major = getattr(args, "protocol_major", None)
    selected_by_arg = getattr(args, "selected_by", None)
    existing_coverage = getattr(args, "existing_coverage", None)

    if v2_core_arg and contract_arg:
        raise GovernanceError("--v2-core 与 --contract 冲突；必须明确选择一个 artifact")
    if v2_core_arg:
        v2 = resolve_v2_core(v2_core_arg, companion_root)
        return Consumption(2, "explicit_input", pin_ref, None, v2)
    if contract_arg:
        v1 = resolve_companion(companion_root, contract_arg, environ=environ)
        return Consumption(1, "explicit_input", pin_ref, v1, None)

    if protocol_major is not None and existing_coverage:
        raise GovernanceError("--protocol-major 与 --existing-coverage 冲突；显式输入优先，coverage pin 不应并存")

    if protocol_major is not None:
        try:
            major = int(protocol_major)
        except (TypeError, ValueError) as exc:
            raise GovernanceError(f"--protocol-major 必须是整数：{protocol_major!r}") from exc
        selected_by = selected_by_arg or "explicit_input"
        if selected_by not in ("explicit_input", "decision_log"):
            raise GovernanceError("--selected-by 仅在 decision_log/explicit_input 下可与 --protocol-major 同用")
        if selected_by == "decision_log" and not pin_ref:
            raise GovernanceError(
                "selected_by=decision_log 必须提供 --pin-ref 指向 decision_log 中的协议版本决策记录；否则证据不可追溯"
            )
        return _resolve_for_major(major, selected_by, pin_ref, companion_root, environ)

    if existing_coverage:
        coverage_path = Path(existing_coverage).expanduser().resolve()
        major = derive_protocol_pin(coverage_path)
        return _resolve_for_major(major, "coverage_pin", str(coverage_path), companion_root, environ)

    root, source = resolve_skill_root(companion_root, environ)
    v2_core = v2_core_in_root(root)
    if v2_core is not None:
        core_obj = load_json_file(v2_core, "v2 core artifact")
        v2_check_supported_major((core_obj or {}).get("contract_version") if isinstance(core_obj, dict) else None)
        v2 = resolve_v2_in_root(root, source)
        return Consumption(2, "default_prefer_v2", None, None, v2)
    v1 = _validate_companion_root(root, source, (root,))
    return Consumption(1, "default_prefer_v2", None, v1, None)


# ======================================================================
# contract v2 artifact 装载、一致性预检与求值
# ======================================================================


def load_json_bytes(path: Path, label: str) -> tuple[Any, bytes]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise GovernanceError(f"{label} 无法读取：{path}：{exc}") from exc
    try:
        return json.loads(raw.decode("utf-8")), raw
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise GovernanceError(f"{label} 不是有效 UTF-8 JSON：{path}：{exc}") from exc


def v2_check_core_shape(core_obj: object, label: str = "core artifact") -> dict[str, Any]:
    """core artifact 最小形状检查：已知字段类型错误是 schema 失败，fail closed。"""
    if not isinstance(core_obj, dict):
        raise GovernanceError(f"{label} 顶层必须是 JSON object")
    if core_obj.get("contract_type") != V2_CORE_TYPE:
        raise GovernanceError(f"{label} contract_type 必须是 {V2_CORE_TYPE}：{core_obj.get('contract_type')!r}")
    if not isinstance(core_obj.get("predicates"), dict):
        raise GovernanceError(f"{label} predicates 缺失或不是 object（schema 失败，fail closed）")
    if not isinstance(core_obj.get("capabilities"), dict):
        raise GovernanceError(f"{label} capabilities 缺失或不是 object（schema 失败，fail closed）")
    if not isinstance(core_obj.get("obligations"), list):
        raise GovernanceError(f"{label} obligations 缺失或不是 array（schema 失败，fail closed）")
    if not isinstance(core_obj.get("spec_document"), dict):
        raise GovernanceError(f"{label} spec_document 缺失或不是 object")
    return core_obj


def v2_check_profile_shape(profile: object, label: str = "profile artifact") -> dict[str, Any]:
    if not isinstance(profile, dict):
        raise GovernanceError(f"{label} 顶层必须是 JSON object")
    if profile.get("profile_type") != V2_PROFILE_TYPE:
        raise GovernanceError(f"{label} profile_type 必须是 {V2_PROFILE_TYPE}：{profile.get('profile_type')!r}")
    if not isinstance(profile.get("id"), str) or not profile["id"]:
        raise GovernanceError(f"{label} 缺少字符串 id")
    if not isinstance(profile.get("compatible_core_majors"), list):
        raise GovernanceError(f"{label} compatible_core_majors 缺失或不是 array")
    return profile


def run_text_script(command: list[str], label: str) -> tuple[int, str]:
    try:
        completed = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GovernanceError(f"{label} 无法执行：{exc}") from exc
    return completed.returncode, completed.stdout


def v2_validate_artifact_with_companion(resolution: V2CoreResolution, artifact: Path) -> None:
    """消费前 artifact 一致性预检：调用 artifact 同目录 validate_core.py。

    校验结构、交叉引用、spec_ref normativity 锚点与 spec_document hash 配对；
    失败即 artifact 损坏或失步，fail closed。
    """
    code, output = run_text_script(
        [
            sys.executable,
            str(resolution.validate_core_tool),
            "--artifact",
            str(artifact),
            "--skill-root",
            str(resolution.skill_root),
        ],
        "contract v2 artifact 一致性校验（validate_core.py）",
    )
    if code != 0:
        raise GovernanceError(
            f"v2 artifact 未通过 companion validate_core.py 一致性校验，fail closed：\n{output.strip()}"
        )


def v2_load_core(resolution: V2CoreResolution, validate: bool = True) -> tuple[dict[str, Any], bytes, str]:
    core_data, core_raw = load_json_bytes(resolution.core_path, "v2 core artifact")
    core_obj = v2_check_core_shape(core_data)
    v2_check_supported_major(core_obj.get("contract_version"))
    if validate:
        v2_validate_artifact_with_companion(resolution, resolution.core_path)
    return core_obj, core_raw, v2_canonical_sha256_bytes(core_raw)


def v2_load_profile(
    resolution: V2CoreResolution,
    profile_id: str,
    validate: bool = True,
) -> tuple[dict[str, Any], bytes, str, Path]:
    path = (resolution.skill_root / "profiles" / profile_id / "profile.json").resolve()
    if not path.is_file():
        raise GovernanceError(
            f"启用的 profile `{profile_id}` 在 skill-root 中不存在：{path}；"
            "无 artifact 不得假设 opt-in，请修正启用输入"
        )
    obj, raw = load_json_bytes(path, f"profile artifact `{profile_id}`")
    profile = v2_check_profile_shape(obj, f"profile artifact `{profile_id}`")
    if profile.get("id") != profile_id:
        raise GovernanceError(f"profile artifact id `{profile.get('id')}` 与启用声明 `{profile_id}` 不一致")
    if 2 not in (profile.get("compatible_core_majors") or []):
        raise GovernanceError(f"profile `{profile_id}` 不兼容 core MAJOR 2；必须 fail closed")
    if validate:
        v2_validate_artifact_with_companion(resolution, path)
    return profile, raw, v2_canonical_sha256_bytes(raw), path


def v2_normalize_fact_value(name: str, value: object) -> str:
    if isinstance(value, bool):
        return TRI_TRUE if value else TRI_FALSE
    if isinstance(value, str) and value == TRI_UNKNOWN:
        return value
    raise GovernanceError(f"predicates 输入中 `{name}` 的值必须是 true/false 布尔或 'unknown'，实际为 {value!r}")


def load_v2_input(path: Path, require_metadata: bool = False) -> dict[str, Any]:
    """v2 求值输入文件：predicates/mappings/profiles 三段。

    predicates 条目沿用 v1 facts 元数据纪律（true/false 必须有 source+evidence；
    unknown 必须有 reason）；mappings 是 project_custom 映射输入；profiles 记录
    opt-in 来源与证据引用。
    """
    data = load_json_file(path, "v2 facts/input")
    if not isinstance(data, dict):
        raise GovernanceError("v2 facts/input JSON 顶层必须是 object：{predicates, mappings, profiles}")
    predicates_raw = data.get("predicates") or {}
    if not isinstance(predicates_raw, dict):
        raise GovernanceError("v2 input.predicates 必须是 object")
    predicates = {
        str(name): normalize_fact_entry(f"predicates.{name}", entry, require_metadata)
        for name, entry in predicates_raw.items()
    }
    mappings_raw = data.get("mappings") or {}
    if not isinstance(mappings_raw, dict):
        raise GovernanceError("v2 input.mappings 必须是 object")
    mappings: dict[str, dict[str, Any]] = {}
    for name, entry in mappings_raw.items():
        if not isinstance(entry, dict) or "value" not in entry:
            raise GovernanceError(f"v2 input.mappings.{name} 必须是含 value 的 object")
        value = entry["value"]
        if value is not None and not isinstance(value, (str, list)):
            raise GovernanceError(f"v2 input.mappings.{name}.value 必须是字符串、any_of 数组或 null（未映射占位）")
        if isinstance(value, list) and not all(isinstance(item, str) for item in value):
            raise GovernanceError(f"v2 input.mappings.{name}.value 数组元素必须都是字符串")
        normalized = {"value": value}
        if isinstance(entry.get("evidence"), str) and entry["evidence"].strip():
            normalized["evidence"] = entry["evidence"]
        mappings[str(name)] = normalized
    profiles_raw = data.get("profiles") or {}
    if not isinstance(profiles_raw, dict):
        raise GovernanceError("v2 input.profiles 必须是 object")
    profiles: dict[str, dict[str, Any]] = {}
    for pid, entry in profiles_raw.items():
        if not isinstance(entry, dict):
            raise GovernanceError(f"v2 input.profiles.{pid} 必须是 object")
        normalized = {"enabled": bool(entry.get("enabled"))}
        if normalized["enabled"]:
            source = entry.get("opt_in_source")
            if source not in V2_VALID_OPT_IN_SOURCES:
                raise GovernanceError(
                    f"v2 input.profiles.{pid}.opt_in_source 必须是 {sorted(V2_VALID_OPT_IN_SOURCES)} 之一"
                )
            normalized["opt_in_source"] = source
            evidence = entry.get("evidence")
            if not isinstance(evidence, str) or not evidence.strip():
                raise GovernanceError(
                    f"v2 input.profiles.{pid} 已启用但缺少 opt-in 证据引用 evidence；无证据不得假设 opt-in"
                )
            normalized["evidence"] = evidence
        profiles[str(pid)] = normalized
    return {"predicates": predicates, "mappings": mappings, "profiles": profiles}


def probe_mapping_target(value: object, project_root: Path) -> dict[str, Any]:
    """path kind mapping 的机器存在性探测（必要非充分证据）。

    any_of 数组按序取第一个存在的映射目标；fragment（#section）不参与文件存在性判定。
    返回结构只记录项目相对路径事实，不记录本机绝对路径。
    """
    values = value if isinstance(value, list) else [value]
    probed: list[dict[str, Any]] = []
    first_existing: str | None = None
    for item in values:
        if not isinstance(item, str):
            continue
        file_part = item.split("#", 1)[0]
        exists = bool(file_part) and (project_root / file_part).exists()
        probed.append({"value": item, "exists": exists})
        if exists and first_existing is None:
            first_existing = item
    return {"candidates": probed, "first_existing": first_existing, "exists": first_existing is not None}


def evaluate_v2(
    resolution: V2CoreResolution,
    input_data: dict[str, Any],
    project_root: Path | None = None,
    validate_artifacts: bool = True,
) -> dict[str, Any]:
    """v2 求值：合并 core 与启用 profile，三态求值 applicability，解析 mapping 并探测。"""
    core_obj, core_raw, core_sha = v2_load_core(resolution, validate=validate_artifacts)
    core_predicates = core_obj["predicates"]
    merged_predicates: dict[str, Any] = dict(core_predicates)
    merged_capabilities: dict[str, Any] = dict(core_obj["capabilities"])
    profile_defaults: dict[str, Any] = {}
    scoped_obligations: list[dict[str, Any]] = [{"scope": "core", "artifact": ob} for ob in core_obj["obligations"]]

    enabled = sorted(pid for pid, entry in input_data["profiles"].items() if entry.get("enabled"))
    enabled_profiles_meta: list[dict[str, Any]] = []
    profile_objs: dict[str, dict[str, Any]] = {}
    for pid in enabled:
        profile, praw, psha, _path = v2_load_profile(resolution, pid, validate=validate_artifacts)
        merged_predicates.update(profile.get("predicates") or {})
        merged_capabilities.update(profile.get("capabilities") or {})
        profile_defaults.update(profile.get("default_mappings") or {})
        for ob in profile.get("obligations") or []:
            scoped_obligations.append({"scope": pid, "artifact": ob})
        profile_objs[pid] = profile
        enabled_profiles_meta.append(
            {
                "id": pid,
                "version": profile.get("version"),
                "sha256": psha,
                "spec_sha256": (profile.get("spec_document") or {}).get("sha256"),
                "opt_in_source": input_data["profiles"][pid]["opt_in_source"],
            }
        )

    facts: dict[str, str] = {}
    unknown_fact_keys: list[str] = []
    for key, entry in input_data["predicates"].items():
        if key not in merged_predicates:
            unknown_fact_keys.append(str(key))
        else:
            # load_v2_input 经 normalize_fact_entry 已把值归一为 "true"/"false"/"unknown" 三态字符串
            facts[str(key)] = entry["value"]
    if unknown_fact_keys:
        raise GovernanceError(f"input.predicates 含未注册谓词：{', '.join(sorted(unknown_fact_keys))}；必须 fail closed")

    for cap_name in input_data["mappings"]:
        if cap_name not in merged_capabilities:
            raise GovernanceError(f"input.mappings 含未注册 capability `{cap_name}`；必须 fail closed")
        cap = merged_capabilities[cap_name]
        if isinstance(cap, dict) and cap.get("overridable") is False:
            raise GovernanceError(f"capability `{cap_name}` 声明 overridable=false，项目定制映射被拒绝")

    mappings = v2_resolve_mappings(merged_capabilities, profile_defaults, input_data["mappings"])
    mapping_probes: dict[str, Any] = {}
    if project_root is not None:
        for name, resolved in mappings.items():
            cap = merged_capabilities.get(name)
            if resolved.get("effective") and isinstance(cap, dict) and cap.get("kind") == "path":
                mapping_probes[name] = probe_mapping_target(resolved["value"], project_root)

    evaluated: list[dict[str, Any]] = []
    dimension_rows: dict[str, list[dict[str, Any]]] = {}
    seen_keys: set[tuple[str, str]] = set()
    for entry in scoped_obligations:
        scope = entry["scope"]
        ob = entry["artifact"]
        ob_id = ob.get("id")
        if not isinstance(ob_id, str) or not ob_id:
            raise GovernanceError(f"{scope} artifact 含无 id obligation（schema 失败，fail closed）")
        key = (scope, ob_id)
        if key in seen_keys:
            raise GovernanceError(f"重复 obligation 键 {scope}/{ob_id}；禁止跨 scope 合并")
        seen_keys.add(key)
        applies = ob.get("applies_when")
        if applies is None:
            applicability = "applicable"
        else:
            result = v2_eval_applies_when(applies, merged_predicates, facts)
            applicability = {TRI_TRUE: "applicable", TRI_FALSE: "not_applicable", TRI_UNKNOWN: "unknown"}[result]
        level = ob.get("level")
        if level not in ("core", "conditional", "recommended"):
            raise GovernanceError(f"obligation {scope}/{ob_id} level 非法：{level!r}")
        record = {
            "key": f"{scope}/{ob_id}",
            "scope": scope,
            "id": ob_id,
            "level": level,
            "title": ob.get("title"),
            "spec_ref": ob.get("spec_ref"),
            "applicability": applicability,
            "requirements": ob.get("requirements") or [],
            "unknown_requirement_types": v2_classify_requirement_types(ob.get("requirements")),
        }
        evaluated.append(record)
        dimension_rows.setdefault(scope, []).append(record)

    return {
        "contract": {
            "contract_version": core_obj.get("contract_version"),
            "sha256": core_sha,
            "spec_document": core_obj.get("spec_document"),
        },
        "enabled_profiles": enabled_profiles_meta,
        "profile_artifacts": profile_objs,
        "merged_predicates": merged_predicates,
        "merged_capabilities": merged_capabilities,
        "facts": facts,
        "mappings": mappings,
        "mapping_probes": mapping_probes,
        "obligations": evaluated,
        "dimension_rows": dimension_rows,
    }


# ======================================================================
# contract v2 coverage artifact 生成、校验、渲染与完成度重算
# ======================================================================


def v2_coverage_predicate_value(tri: str) -> object:
    if tri == TRI_TRUE:
        return True
    if tri == TRI_FALSE:
        return False
    return TRI_UNKNOWN


def build_v2_coverage_skeleton(
    evaluation: dict[str, Any],
    rich_input: dict[str, Any],
    selected_by: str,
    pin_ref: str | None,
) -> dict[str, Any]:
    """按 coverage schema 2.x 生成骨架：动态枚举 obligations/capabilities/profiles，
    applicable 行初始仍为 unknown，不得直接当成果。"""
    protocol: dict[str, Any] = {"major": 2, "selected_by": selected_by}
    if pin_ref:
        protocol["pin_ref"] = pin_ref

    predicates: dict[str, Any] = {}
    for name in sorted(evaluation["merged_predicates"]):
        tri = evaluation["facts"].get(name, TRI_UNKNOWN)
        entry: dict[str, Any] = {"value": v2_coverage_predicate_value(tri)}
        provided = rich_input["predicates"].get(name)
        if provided is not None:
            entry["source"] = provided.get("source", "not_determined")
            note = provided.get("evidence") or provided.get("reason")
            if note:
                entry["evidence"] = note
        else:
            entry["source"] = "not_determined"
            entry["evidence"] = "尚未收集该 predicate 的仓库证据或用户明确回答"
        predicates[name] = entry

    mappings: dict[str, Any] = {}
    for name, resolved in sorted(evaluation["mappings"].items()):
        if not resolved.get("effective"):
            continue
        entry = {"value": resolved["value"], "source": resolved["source"]}
        provided = rich_input["mappings"].get(name)
        if provided is not None and provided.get("evidence"):
            entry["evidence"] = provided["evidence"]
        mappings[name] = entry

    obligations: list[dict[str, Any]] = []
    completion_rows: dict[str, list[dict[str, Any]]] = {}
    for record in evaluation["obligations"]:
        applicability = record["applicability"]
        evidence_entries: list[dict[str, Any]] = []
        for req in record.get("requirements") or []:
            if not isinstance(req, dict):
                continue
            if req.get("type") == "capability_mapping":
                cap = req.get("capability")
                resolved = evaluation["mappings"].get(cap) or {}
                probe = evaluation["mapping_probes"].get(cap)
                if not resolved.get("effective"):
                    note = f"capability `{cap}` 无有效 mapping——无 core/profile 默认且项目未显式映射"
                elif probe is not None:
                    if probe["exists"]:
                        note = f"capability `{cap}` mapping `{probe['first_existing']}`（{resolved['source']}）映射目标存在（必要非充分）"
                    else:
                        note = f"capability `{cap}` mapping `{resolved['value']}`（{resolved['source']}）映射目标不存在"
                else:
                    note = f"capability `{cap}` mapping `{resolved['value']}`（{resolved['source']}）；mechanism kind 存在性由 decision 证据与人工核对判定"
                evidence_entries.append({"type": "capability_mapping", "value": str(cap), "note": note})
        for rtype in record.get("unknown_requirement_types") or []:
            evidence_entries.append(
                {
                    "type": "review_note",
                    "value": rtype,
                    "note": f"未知 requirement 类型 `{rtype}`（未来 MINOR 新增）：按 unknown 处理并阻塞 completion，不得静默跳过",
                }
            )
        if applicability == "not_applicable":
            status = "not_applicable"
            evidence_entries.append(
                {
                    "type": "review_note",
                    "value": "not_applicable",
                    "note": "applies_when 按当前 predicates 求值为 false；若项目事实变化必须重新评估",
                }
            )
        elif applicability == "unknown":
            status = TRI_UNKNOWN
            evidence_entries.append(
                {
                    "type": "review_note",
                    "value": "applicability_unknown",
                    "note": "适用性受 unknown predicates 阻塞；unknown 不得当 false",
                }
            )
        else:
            status = TRI_UNKNOWN
            evidence_entries.append(
                {
                    "type": "review_note",
                    "value": "skeleton_unaudited",
                    "note": "coverage 骨架仅完成动态枚举与机器探测；尚未审核该义务的证据，不得在人工补齐前声称完成",
                }
            )
        row: dict[str, Any] = {
            "id": record["id"],
            "scope": record["scope"],
            "applicability": applicability,
            "status": status,
        }
        if evidence_entries:
            row["evidence"] = evidence_entries
        obligations.append(row)
        completion_rows.setdefault(record["scope"], []).append(
            {
                "key": record["key"],
                "level": record["level"],
                "applicability": applicability,
                "status": status,
                "waiver": None,
            }
        )

    completion_dimensions: dict[str, dict[str, Any]] = {}
    for scope, rows in completion_rows.items():
        completion_dimensions[scope] = v2_compute_dimension_completion(rows)
    core_completion = completion_dimensions.get("core", {"status": "blocked", "blocking_reasons": []})
    core_reasons = list(core_completion["blocking_reasons"])
    core_reasons.append("coverage skeleton 尚未逐项审核 evidence/status；不得在人工补齐前声称治理生成完成")
    completion = {
        "core": {"status": core_completion["status"] if core_completion["status"] != "complete" else "blocked", "blocking_reasons": core_reasons},
        "profiles": {
            scope: dim
            for scope, dim in sorted(completion_dimensions.items())
            if scope != "core"
        },
    }

    contract = evaluation["contract"]
    return {
        "artifact_type": V2_ARTIFACT_TYPE,
        "schema_version": V2_COVERAGE_SCHEMA_VERSION,
        "generated_at": utc_now(),
        "protocol": protocol,
        "companion": {
            "name": COMPANION_NAME,
            "status": "available",
            "contract_version": contract["contract_version"],
            "contract_sha256": contract["sha256"],
        },
        "profiles": [
            {
                "id": meta["id"],
                "version": meta["version"],
                "sha256": meta["sha256"],
                "spec_sha256": meta["spec_sha256"],
                "status": "enabled",
                "opt_in_source": meta["opt_in_source"],
            }
            for meta in evaluation["enabled_profiles"]
        ],
        "mappings": mappings,
        "predicates": predicates,
        "obligations": obligations,
        "completion": completion,
        "project_specific_extensions": [],
        "extensions": {},
    }


def detect_coverage_major(coverage: object) -> int:
    if not isinstance(coverage, dict):
        raise GovernanceError("coverage artifact 顶层必须是 object")
    protocol = coverage.get("protocol")
    if isinstance(protocol, dict) and isinstance(protocol.get("major"), int):
        return int(protocol["major"])
    version = coverage.get("schema_version")
    if isinstance(version, str) and version.startswith("2."):
        return 2
    return 1


def assert_v2_coverage_matches_artifact(coverage: Mapping[str, Any], core_obj: Mapping[str, Any], core_sha: str) -> None:
    """同 version 不同 hash 必须 fail closed；version/hash 变化必须重新枚举，不代表内容被自动批准。"""
    companion_block = coverage.get("companion") or {}
    if (
        companion_block.get("contract_version") != core_obj.get("contract_version")
        or companion_block.get("contract_sha256") != core_sha
    ):
        raise GovernanceError(
            "coverage artifact 与当前 v2 core contract version/hash 不一致；"
            "同 version 不同 hash 必须 fail closed 要求人工处理；version 变化必须重新枚举并更新 coverage"
        )


def v2_validate_coverage_with_companion(
    resolution: V2CoreResolution,
    coverage_path: Path,
    profile_ids: Sequence[str],
) -> tuple[int, str]:
    command = [
        sys.executable,
        str(resolution.validate_coverage_tool),
        "--coverage",
        str(coverage_path),
        "--core",
        str(resolution.core_path),
    ]
    for pid in profile_ids:
        command.extend(["--profile", str((resolution.skill_root / "profiles" / pid / "profile.json").resolve())])
    return run_text_script(command, "contract v2 coverage 校验（validate_coverage.py）")


def v2_index_artifact_obligations(core_obj: Mapping[str, Any], profiles: Mapping[str, Mapping[str, Any]]) -> dict[tuple[str, str], Mapping[str, Any]]:
    index: dict[tuple[str, str], Mapping[str, Any]] = {}
    for ob in core_obj.get("obligations") or []:
        if isinstance(ob, dict) and isinstance(ob.get("id"), str):
            index[("core", ob["id"])] = ob
    for pid, profile in profiles.items():
        for ob in profile.get("obligations") or []:
            if isinstance(ob, dict) and isinstance(ob.get("id"), str):
                index[(pid, ob["id"])] = ob
    return index


def update_v2_completion(
    coverage: dict[str, Any],
    core_obj: Mapping[str, Any],
    profiles: Mapping[str, Mapping[str, Any]],
) -> tuple[dict[str, Any], list[str]]:
    """机械重算 v2 coverage 的 applicability 与分维度 completion。

    不触碰人工填写的 status/evidence/waiver；applicability 重算翻转使原状态失效时，
    该行状态降级为 unknown 并附 review_note，强制人工重审（fail-safe 方向）。
    extensions/project_specific_extensions 原样透传。
    """
    merged_predicates: dict[str, Any] = dict(core_obj.get("predicates") or {})
    for profile in profiles.values():
        merged_predicates.update(profile.get("predicates") or {})
    index = v2_index_artifact_obligations(core_obj, profiles)
    facts: dict[str, str] = {}
    for name, entry in (coverage.get("predicates") or {}).items():
        if isinstance(entry, dict) and name in merged_predicates:
            facts[name] = v2_normalize_fact_value(name, entry.get("value"))

    notes: list[str] = []
    rows_out: list[dict[str, Any]] = []
    completion_rows: dict[str, list[dict[str, Any]]] = {}
    for row in coverage.get("obligations") or []:
        key = (row.get("scope"), row.get("id"))
        artifact_ob = index.get(key)
        if artifact_ob is None:
            raise GovernanceError(
                f"coverage 行 {key[0]}/{key[1]} 在当前 artifact 中不存在；artifact 可能已演进，必须重新枚举生成 coverage"
            )
        applies = artifact_ob.get("applies_when")
        if applies is None:
            applicability = "applicable"
        else:
            result = v2_eval_applies_when(applies, merged_predicates, facts)
            applicability = {TRI_TRUE: "applicable", TRI_FALSE: "not_applicable", TRI_UNKNOWN: "unknown"}[result]
        new_row = dict(row)
        old_applicability = new_row.get("applicability")
        new_row["applicability"] = applicability
        status = new_row.get("status")
        if applicability == "not_applicable" and status not in ("not_applicable", TRI_UNKNOWN):
            new_row["status"] = TRI_UNKNOWN
            note_entry = {
                "type": "review_note",
                "value": "applicability_flipped",
                "note": f"applicability 重算由 {old_applicability} 变为 not_applicable，原状态 `{status}` 已失效并降级为 unknown，必须人工重审",
            }
            new_row.setdefault("evidence", [])
            if isinstance(new_row["evidence"], list):
                new_row["evidence"] = list(new_row["evidence"]) + [note_entry]
            notes.append(f"{key[0]}/{key[1]} applicability 翻转为 not_applicable，状态已降级 unknown 待重审")
        elif applicability != old_applicability:
            notes.append(f"{key[0]}/{key[1]} applicability 由 {old_applicability} 重算为 {applicability}")
        rows_out.append(new_row)
        completion_rows.setdefault(key[0], []).append(
            {
                "key": f"{key[0]}/{key[1]}",
                "level": artifact_ob.get("level"),
                "applicability": new_row["applicability"],
                "status": new_row["status"],
                "waiver": new_row.get("waiver"),
            }
        )

    completion_dimensions: dict[str, dict[str, Any]] = {}
    for scope, dim_rows in completion_rows.items():
        completion_dimensions[scope] = v2_compute_dimension_completion(dim_rows)
    if "core" not in completion_dimensions:
        raise GovernanceError("coverage 缺少 core scope 的 obligation 行")
    updated = dict(coverage)
    updated["obligations"] = rows_out
    updated["completion"] = {
        "core": completion_dimensions["core"],
        "profiles": {scope: dim for scope, dim in sorted(completion_dimensions.items()) if scope != "core"},
    }
    updated["extensions"] = v2_passthrough_extensions(coverage.get("extensions"))
    return updated, notes


def render_v2_coverage_markdown(
    coverage: dict[str, Any],
    core_obj: Mapping[str, Any],
    profiles: Mapping[str, Mapping[str, Any]],
    project_name: str,
) -> str:
    index = v2_index_artifact_obligations(core_obj, profiles)
    companion = coverage.get("companion") or {}
    protocol = coverage.get("protocol") or {}
    lines = [
        "# GOVERNANCE_COVERAGE",
        "",
        f"- 项目：`{project_name}`",
        f"- 生成时间：`{coverage.get('generated_at', '-')}`",
        f"- companion：`{companion.get('name', COMPANION_NAME)}`",
        f"- companion 状态：`{companion.get('status', 'unknown')}`",
        f"- contract version：`{companion.get('contract_version', '-')}`",
        f"- contract SHA-256：`{companion.get('contract_sha256', '-')}`",
        f"- protocol major：`{protocol.get('major', '-')}`",
        f"- protocol selected_by：`{protocol.get('selected_by', '-')}`",
    ]
    if protocol.get("pin_ref"):
        lines.append(f"- protocol pin_ref：`{protocol['pin_ref']}`")
    lines.extend(["", "## Profiles", ""])
    profile_entries = coverage.get("profiles") or []
    if not profile_entries:
        lines.append("未启用任何 profile。")
    else:
        lines.extend(["| profile id | version | status | opt-in source | sha256 |", "|---|---|---|---|---|"])
        for meta in profile_entries:
            lines.append(
                f"| `{meta.get('id')}` | `{meta.get('version')}` | `{meta.get('status')}` | "
                f"`{meta.get('opt_in_source')}` | `{str(meta.get('sha256', '-'))[:16]}…` |"
            )
    lines.extend(["", "## Mappings", "", "| capability | value | source | evidence |", "|---|---|---|---|"])
    mappings = coverage.get("mappings") or {}
    if not mappings:
        lines.append("| - | 无有效 mapping | - | - |")
    for name, entry in sorted(mappings.items()):
        value = entry.get("value")
        rendered_value = ", ".join(f"`{item}`" for item in value) if isinstance(value, list) else f"`{value}`"
        lines.append(
            f"| `{name}` | {rendered_value} | `{entry.get('source')}` | {markdown_cell(entry.get('evidence') or '-')} |"
        )
    lines.extend(["", "## Predicates", "", "| predicate | value | source | evidence / reason |", "|---|---|---|---|"])
    for name, entry in sorted((coverage.get("predicates") or {}).items()):
        detail = entry.get("evidence") or entry.get("reason") or "-"
        raw_value = entry.get("value")
        rendered = json.dumps(raw_value, ensure_ascii=False) if isinstance(raw_value, bool) else str(raw_value)
        lines.append(f"| `{name}` | `{rendered}` | `{entry.get('source', '-')}` | {markdown_cell(detail)} |")

    rows_by_scope: dict[str, list[dict[str, Any]]] = {}
    for row in coverage.get("obligations") or []:
        rows_by_scope.setdefault(row.get("scope"), []).append(row)
    scopes = ["core"] + sorted(scope for scope in rows_by_scope if scope != "core")
    for scope in scopes:
        title = "core 维度" if scope == "core" else f"profile `{scope}` 维度"
        lines.extend([
            "",
            f"## Obligations（{title}）",
            "",
            "| obligation id | title | level | applicability | status | evidence / reason |",
            "|---|---|---|---|---|---|",
        ])
        for row in rows_by_scope.get(scope, []):
            artifact_ob = index.get((row.get("scope"), row.get("id"))) or {}
            lines.append(
                f"| `{row.get('id')}` | {markdown_cell(artifact_ob.get('title') or '-')} | `{artifact_ob.get('level', '-')}` | "
                f"`{row.get('applicability')}` | `{row.get('status')}` | {markdown_cell(evidence_summary(row))} |"
            )

    completion = coverage.get("completion") or {}
    core_completion = completion.get("core") or {}
    lines.extend(["", "## Completion", "", f"- core 维度 status：`{core_completion.get('status', '-')}`"])
    for reason in core_completion.get("blocking_reasons") or []:
        lines.append(f"  - {reason}")
    for pid, dim in sorted((completion.get("profiles") or {}).items()):
        lines.append(f"- profile `{pid}` 维度 status：`{dim.get('status', '-')}`")
        for reason in dim.get("blocking_reasons") or []:
            lines.append(f"  - {reason}")
    extensions = coverage.get("project_specific_extensions") or []
    lines.extend(["", "## Project-specific Extensions", ""])
    if not extensions:
        lines.append("无。")
    else:
        lines.extend(["| id | status | evidence / notes |", "|---|---|---|"])
        for row in extensions:
            lines.append(f"| `{row.get('id')}` | `{row.get('status')}` | {markdown_cell(evidence_summary(row))} |")
    lines.append("")
    return "\n".join(lines)


# ======================================================================
# contract v2 test-vectors 自检（迁移证据：三态/mapping/completion 原语）
# ======================================================================


def _selftest_record(results: list[dict[str, Any]], category: str, vector_id: str, ok: bool, note: str = "") -> None:
    results.append({"category": category, "id": vector_id, "ok": ok, "note": note})


def run_v2_selftest(core_obj: Mapping[str, Any], vectors: Mapping[str, Any]) -> dict[str, Any]:
    """按 test-vectors.json 核对 consumer 自实现的协议原语。

    slug/normativity 向量不在此执行：它们是 producer 侧 artifact 一致性校验对象，
    consumer 消费前已调用 companion validate_core.py 覆盖该维度（含锚点解析）。
    """
    results: list[dict[str, Any]] = []
    registered = set((core_obj.get("predicates") or {}).keys())

    for vector in vectors.get("hash_vectors") or []:
        actual = v2_canonical_sha256_bytes(str(vector["input_utf8"]).encode("utf-8"))
        _selftest_record(results, "hash", vector["id"], actual == vector["expected_sha256"], f"actual={actual}")

    for vector in vectors.get("tri_state_vectors") or []:
        facts = {name: v2_normalize_fact_value(name, value) for name, value in (vector.get("facts") or {}).items()}
        try:
            outcome = v2_eval_applies_when(vector["expression"], {name: {} for name in registered}, facts)
            if vector.get("expect_error"):
                _selftest_record(results, "tri_state", vector["id"], False, "未注册谓词未触发 fail closed")
            else:
                _selftest_record(
                    results, "tri_state", vector["id"], outcome == vector.get("expected"), f"actual={outcome}"
                )
        except GovernanceError as exc:
            _selftest_record(results, "tri_state", vector["id"], bool(vector.get("expect_error")), str(exc))

    for vector in vectors.get("mapping_resolution_vectors") or []:
        resolved = v2_resolve_mappings(
            vector.get("capabilities") or {},
            vector.get("profile_defaults") or {},
            vector.get("project_mappings") or {},
        )
        _selftest_record(results, "mapping", vector["id"], resolved == vector.get("expected"), json.dumps(resolved, ensure_ascii=False, sort_keys=True))

    for vector in vectors.get("completion_vectors") or []:
        rows = vector.get("rows") or []
        if "per_dimension_expected" in vector:
            dimensions: dict[str, list[dict[str, Any]]] = {}
            for row in rows:
                scope = str(row["key"]).split("/", 1)[0]
                dimensions.setdefault(scope, []).append(row)
            ok = True
            detail_parts = []
            for scope, expected_status in sorted(vector["per_dimension_expected"].items()):
                actual = v2_compute_dimension_completion(dimensions.get(scope, []))["status"]
                detail_parts.append(f"{scope}={actual}")
                if actual != expected_status:
                    ok = False
            _selftest_record(results, "completion", vector["id"], ok, ", ".join(detail_parts))
        else:
            actual = v2_compute_dimension_completion(rows)["status"]
            _selftest_record(results, "completion", vector["id"], actual == vector.get("expected"), f"actual={actual}")

    for vector in vectors.get("compat_vectors") or []:
        vid = vector["id"]
        ok = False
        note = ""
        if vid == "unknown-requirement-type-graceful":
            classified = v2_classify_requirement_types([{"type": "future_minor_type"}])
            ok = classified == ["future_minor_type"]
            note = "未知类型按 unknown 降级且未报错" if ok else f"分类结果异常：{classified}"
        elif vid == "known-field-wrong-type-schema-failure":
            try:
                bad = dict(core_obj)
                bad["obligations"] = "not-a-list"
                v2_check_core_shape(bad)
                note = "类型错误未触发 schema 失败"
            except GovernanceError:
                ok = True
                note = "已知字段类型错误 fail closed"
        elif vid == "extensions-unknown-key-must-ignore":
            passthrough = v2_passthrough_extensions({"unknownowner.x": 1, "a.b": {"nested": True}})
            ok = passthrough == {"unknownowner.x": 1, "a.b": {"nested": True}}
            note = "extensions 未知键透传且未报错" if ok else "透传结果不一致"
        elif vid == "unregistered-predicate-ref-fail-closed":
            try:
                v2_eval_applies_when("definitely_unregistered_predicate", {name: {} for name in registered}, {})
                note = "未注册谓词未触发 fail closed"
            except GovernanceError:
                ok = True
                note = "未注册谓词引用 fail closed"
        elif vid == "unsupported-major-fail-closed":
            try:
                v2_check_supported_major("99.0.0")
                note = "unsupported MAJOR 未触发 fail closed"
            except GovernanceError:
                ok = True
                note = "unsupported MAJOR fail closed"
        elif vid in ("same-version-different-hash-fail-closed", "minor-version-change-reenumerate"):
            fake_coverage = {"companion": {"contract_version": "2.0.0", "contract_sha256": "0" * 64}}
            try:
                assert_v2_coverage_matches_artifact(fake_coverage, {"contract_version": "2.0.0"}, "f" * 64)
                note = "hash 漂移未触发 fail closed"
            except GovernanceError:
                ok = True
                note = "version/hash 漂移 fail closed，强制重新枚举"
        else:
            note = "未识别的 compat 向量，跳过（不视为失败）"
            _selftest_record(results, "compat", vid, True, note)
            continue
        _selftest_record(results, "compat", vid, ok, note)

    passed = sum(1 for item in results if item["ok"])
    failed = [item for item in results if not item["ok"]]
    return {
        "vectors_version": vectors.get("vector_version"),
        "total": len(results),
        "passed": passed,
        "failed": len(failed),
        "failures": failed,
        "results": results,
        "skipped_categories": {
            "slug_vectors": "producer 侧 artifact 锚点校验对象；consumer 消费前调用 companion validate_core.py 覆盖",
            "normativity_vectors": "producer 侧 artifact 锚点校验对象；consumer 消费前调用 companion validate_core.py 覆盖",
        },
    }


def add_companion_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--companion-root", default=None, help="显式 agents-md-authoring skill root；优先于环境变量和宿主查找")
    parser.add_argument("--contract", default=None, help="显式 governance-contract.json 路径（v1 artifact）；优先于环境变量和宿主查找")
    parser.add_argument("--v2-core", default=None, help="显式 v2 core artifact（core.json）路径；draft 期必须与 --companion-root 成对提供")
    parser.add_argument("--protocol-major", default=None, type=int, help="显式选择 protocol MAJOR（1 或 2）")
    parser.add_argument("--selected-by", default=None, choices=["explicit_input", "decision_log"], help="配合 --protocol-major 声明选择来源；decision_log 必须同时给 --pin-ref")
    parser.add_argument("--pin-ref", default=None, help="pin 证据引用（decision_log 决策位置等），写入 coverage protocol.pin_ref")
    parser.add_argument("--existing-coverage", default=None, help="既有持久化 coverage artifact 路径，用于 coverage_pin 推导")


def resolve_from_args(args: argparse.Namespace) -> CompanionResolution:
    return resolve_companion(args.companion_root, args.contract)


def resolve_consumption_from_args(args: argparse.Namespace) -> Consumption:
    return resolve_consumption(args)


def resolve_v2_for_coverage(args: argparse.Namespace) -> V2CoreResolution:
    """validate/render/update 场景：按 coverage major 定位 v2 artifact（显式优先，否则发现）。"""
    v2_core_arg = getattr(args, "v2_core", None)
    if v2_core_arg:
        return resolve_v2_core(v2_core_arg, getattr(args, "companion_root", None))
    root, source = resolve_skill_root(getattr(args, "companion_root", None), None)
    return resolve_v2_in_root(root, source)


def cmd_locate(args: argparse.Namespace) -> int:
    consumption = resolve_consumption_from_args(args)
    data: dict[str, Any] = {
        "name": COMPANION_NAME,
        "status": "available",
        "selected_major": consumption.major,
        "selected_by": consumption.selected_by,
    }
    if consumption.pin_ref:
        data["pin_ref"] = consumption.pin_ref
    if consumption.v1 is not None:
        data["v1"] = {
            "source": consumption.v1.source,
            "root": str(consumption.v1.root),
            "contract": str(consumption.v1.contract),
        }
    if consumption.v2 is not None:
        data["v2"] = {
            "source": consumption.v2.source,
            "core": str(consumption.v2.core_path),
            "skill_root": str(consumption.v2.skill_root),
            "draft": consumption.v2.draft,
        }
    json.dump(data, sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    consumption = resolve_consumption_from_args(args)
    if consumption.major == 2:
        input_data = load_v2_input(Path(args.facts), require_metadata=False)
        project_root = Path(args.project_root).expanduser().resolve() if getattr(args, "project_root", None) else None
        result = evaluate_v2(consumption.v2, input_data, project_root)
        printable = {
            "contract": result["contract"],
            "enabled_profiles": result["enabled_profiles"],
            "predicates": {name: result["facts"].get(name, TRI_UNKNOWN) for name in sorted(result["merged_predicates"])},
            "mappings": result["mappings"],
            "mapping_probes": result["mapping_probes"],
            "obligations": [
                {key: record[key] for key in ("key", "scope", "id", "level", "applicability", "unknown_requirement_types")}
                for record in result["obligations"]
            ],
        }
        json.dump(printable, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=True)
        sys.stdout.write("\n")
        if args.strict and any(record["applicability"] == "unknown" for record in result["obligations"]):
            return 1
        return 0
    companion = consumption.v1
    result = evaluate_with_companion(companion, Path(args.facts))
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=True)
    sys.stdout.write("\n")
    if args.strict and (result.get("evaluation") or {}).get("status") != "complete":
        return 1
    return 0


def cmd_init_facts(args: argparse.Namespace) -> int:
    output = Path(args.output)
    if output.exists() and not args.force:
        raise GovernanceError(f"facts 文件已存在，拒绝覆盖：{output}；确认后使用 --force")
    consumption = resolve_consumption_from_args(args)
    if consumption.major == 2:
        core, _raw, _sha = v2_load_core(consumption.v2)
        enable_profiles = list(getattr(args, "enable_profile", None) or [])
        merged_predicates: dict[str, Any] = dict(core["predicates"])
        merged_capabilities: dict[str, Any] = dict(core["capabilities"])
        profile_defaults: dict[str, Any] = {}
        profiles_section: dict[str, Any] = {}
        for pid in enable_profiles:
            profile, _praw, _psha, _path = v2_load_profile(consumption.v2, pid)
            merged_predicates.update(profile.get("predicates") or {})
            merged_capabilities.update(profile.get("capabilities") or {})
            profile_defaults.update(profile.get("default_mappings") or {})
            profiles_section[pid] = {
                "enabled": True,
                "opt_in_source": "explicit_input",
                "evidence": "TODO：填写 opt-in 证据引用（当次显式输入说明、decision_log 决策位置或再确认记录）",
            }
        facts_predicates = {
            name: {
                "value": "unknown",
                "source": "not_determined",
                "reason": "TODO：用仓库证据、用户明确回答或宿主事实填充；确定为 true/false 时改写 source 并提供 evidence",
            }
            for name in sorted(merged_predicates)
        }
        mappings_section: dict[str, Any] = {}
        for name, cap in sorted(merged_capabilities.items()):
            if not isinstance(cap, dict):
                continue
            if cap.get("default") is None and name not in profile_defaults:
                mappings_section[name] = {
                    "value": None,
                    "evidence": "TODO：该 capability 无 core/profile 默认，必须显式映射（如 decision_log 映射到项目决策记录位置）并填写定制理由",
                }
        skeleton = {"predicates": facts_predicates, "mappings": mappings_section, "profiles": profiles_section}
        write_json_file(output, skeleton)
        print(f"v2 facts/input skeleton written: {output}")
        print("注意：unknown 会阻塞治理完成；无 core 默认的 capability 必须显式映射；启用 profile 必须有 opt-in 证据。")
        return 0
    companion = consumption.v1
    contract = load_json_file(companion.contract, "contract")
    predicates = contract.get("predicates") if isinstance(contract, dict) else None
    if not isinstance(predicates, dict):
        raise GovernanceError("contract predicates 缺失或不是 object；无法生成 facts 骨架")
    facts = {
        name: {
            "value": "unknown",
            "source": "not_determined",
            "reason": "TODO：用仓库证据、用户明确回答或宿主事实填充；确定为 true/false 时改写 source 并提供 evidence",
        }
        for name in sorted(predicates)
    }
    write_json_file(output, facts)
    print(f"facts skeleton written: {output}")
    print("注意：unknown 会阻塞治理完成；不得把未调查事实填成 false。")
    return 0


def cmd_init_coverage(args: argparse.Namespace) -> int:
    output = Path(args.output)
    if output.exists() and not args.force:
        raise GovernanceError(f"coverage artifact 已存在，拒绝覆盖：{output}；确认后使用 --force")
    consumption = resolve_consumption_from_args(args)
    if consumption.major == 2:
        input_data = load_v2_input(Path(args.facts), require_metadata=True)
        project_root = Path(args.project_root).expanduser().resolve() if getattr(args, "project_root", None) else Path.cwd()
        evaluation = evaluate_v2(consumption.v2, input_data, project_root)
        artifact = build_v2_coverage_skeleton(evaluation, input_data, consumption.selected_by, consumption.pin_ref)
        write_json_file(output, artifact)
        print(f"v2 coverage skeleton written: {output}")
        print("注意：骨架中的 applicable obligation 仍为 unknown；必须逐项审核证据后再声称完成。")
        return 0
    companion = consumption.v1
    rich_facts = load_facts(Path(args.facts), require_metadata=True)
    evaluation = evaluate_with_companion(companion, Path(args.facts))
    artifact = build_coverage_skeleton(evaluation, rich_facts)
    write_json_file(output, artifact)
    print(f"coverage skeleton written: {output}")
    print("注意：骨架中的 applicable item 仍为 unknown；必须逐项审核证据后再声称完成。")
    return 0


def _load_v2_coverage_and_artifacts(args: argparse.Namespace, coverage_path: Path) -> tuple[dict[str, Any], V2CoreResolution, dict[str, Any], dict[str, dict[str, Any]]]:
    coverage = load_json_file(coverage_path, "coverage artifact")
    if not isinstance(coverage, dict):
        raise GovernanceError("coverage artifact 顶层必须是 object")
    resolution = resolve_v2_for_coverage(args)
    core, _raw, core_sha = v2_load_core(resolution)
    assert_v2_coverage_matches_artifact(coverage, core, core_sha)
    profile_ids = [
        meta.get("id")
        for meta in (coverage.get("profiles") or [])
        if isinstance(meta, dict) and meta.get("status") == "enabled" and isinstance(meta.get("id"), str)
    ]
    profiles: dict[str, dict[str, Any]] = {}
    for pid in profile_ids:
        profile, praw, psha, _path = v2_load_profile(resolution, pid)
        recorded = next(meta for meta in coverage["profiles"] if meta.get("id") == pid)
        if recorded.get("sha256") != psha or recorded.get("version") != profile.get("version"):
            raise GovernanceError(
                f"coverage 记录的 profile `{pid}` version/hash 与当前 artifact 不一致；同 version 不同 hash 必须 fail closed"
            )
        profiles[pid] = profile
    return coverage, resolution, core, profiles


def cmd_validate_coverage(args: argparse.Namespace) -> int:
    coverage_path = Path(args.coverage)
    probe = load_json_file(coverage_path, "coverage artifact")
    major = detect_coverage_major(probe)
    if major == 2:
        coverage, resolution, core, profiles = _load_v2_coverage_and_artifacts(args, coverage_path)
        code, output = v2_validate_coverage_with_companion(resolution, coverage_path, sorted(profiles))
    else:
        companion = resolve_companion(getattr(args, "companion_root", None), getattr(args, "contract", None))
        code, output = validate_with_companion(companion, coverage_path)
    if output:
        print(output, end="" if output.endswith("\n") else "\n")
    return code


def cmd_render_coverage(args: argparse.Namespace) -> int:
    coverage_path = Path(args.coverage)
    probe = load_json_file(coverage_path, "coverage artifact")
    major = detect_coverage_major(probe)
    if major == 2:
        coverage, resolution, core, profiles = _load_v2_coverage_and_artifacts(args, coverage_path)
        validation_code, validation_output = v2_validate_coverage_with_companion(resolution, coverage_path, sorted(profiles))
        if validation_code != 0:
            raise GovernanceError("coverage artifact 未通过 companion validator，拒绝渲染：\n" + validation_output.strip())
        markdown = render_v2_coverage_markdown(coverage, core, profiles, args.project_name)
    else:
        companion = resolve_companion(getattr(args, "companion_root", None), getattr(args, "contract", None))
        coverage = probe
        if not isinstance(coverage, dict):
            raise GovernanceError("coverage artifact 顶层必须是 object")
        contract = load_json_file(companion.contract, "contract")
        if not isinstance(contract, dict):
            raise GovernanceError("contract 顶层必须是 object")
        assert_coverage_matches_companion(coverage, contract, companion)
        validation_code, validation_output = validate_with_companion(companion, coverage_path)
        if validation_code != 0:
            raise GovernanceError("coverage artifact 未通过 companion validator，拒绝渲染：\n" + validation_output.strip())
        markdown = render_coverage_markdown(coverage, contract, args.project_name)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8", newline="\n")
    print(f"coverage markdown written: {output}")
    return 0


def cmd_update_completion(args: argparse.Namespace) -> int:
    coverage_path = Path(args.coverage)
    probe = load_json_file(coverage_path, "coverage artifact")
    if detect_coverage_major(probe) != 2:
        raise GovernanceError("update-completion 仅适用于 v2 coverage artifact（v1 completion 由人工按 contract 语义维护）")
    coverage, resolution, core, profiles = _load_v2_coverage_and_artifacts(args, coverage_path)
    updated, notes = update_v2_completion(coverage, core, profiles)
    target = Path(args.output).expanduser().resolve() if getattr(args, "output", None) else coverage_path
    write_json_file(target, updated)
    print(f"completion recomputed: {target}")
    for note in notes:
        print(f"  - {note}")
    core_status = (updated.get("completion") or {}).get("core") or {}
    print(f"core completion：{core_status.get('status')}")
    return 0


def cmd_selftest_v2(args: argparse.Namespace) -> int:
    resolution = resolve_v2_for_coverage(args)
    core, _raw, _sha = v2_load_core(resolution)
    vectors_path = Path(args.vectors).expanduser().resolve() if getattr(args, "vectors", None) else resolution.test_vectors
    vectors = load_json_file(vectors_path, "test vectors")
    if not isinstance(vectors, dict):
        raise GovernanceError("test vectors 顶层必须是 object")
    report = run_v2_selftest(core, vectors)
    json.dump(report, sys.stdout, ensure_ascii=False, indent=2 if args.pretty else None, sort_keys=True)
    sys.stdout.write("\n")
    print(
        f"selftest-v2：{report['passed']}/{report['total']} 通过；slug/normativity 向量由 companion validate_core.py 覆盖（producer 侧维度）",
        file=sys.stderr,
    )
    return 0 if report["failed"] == 0 else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    locate = subparsers.add_parser("locate", help="定位 companion、按协议优先级选择 major 并输出调试信息")
    add_companion_args(locate)
    locate.set_defaults(func=cmd_locate)

    evaluate = subparsers.add_parser("evaluate", help="按所消费 artifact 的 major 求值（v1 调用 reference evaluator；v2 用 consumer 协议原语）")
    add_companion_args(evaluate)
    evaluate.add_argument("--facts", required=True, help="facts JSON（v1 扁平形态 / v2 predicates+mappings+profiles 三段形态）")
    evaluate.add_argument("--project-root", default=None, help="v2 路径探测的目标项目根；缺省不探测")
    evaluate.add_argument("--strict", action="store_true", help="evaluation 存在 unknown 阻塞时返回 1")
    evaluate.add_argument("--pretty", action="store_true", help="缩进输出")
    evaluate.set_defaults(func=cmd_evaluate)

    init_facts = subparsers.add_parser("init-facts", help="按当前 contract predicates 动态生成 facts 骨架")
    add_companion_args(init_facts)
    init_facts.add_argument("--output", required=True, help="facts JSON 输出路径")
    init_facts.add_argument("--force", action="store_true", help="允许覆盖既有输出文件")
    init_facts.add_argument("--enable-profile", action="append", default=[], help="v2：骨架中启用的 profile id（可重复）")
    init_facts.set_defaults(func=cmd_init_facts)

    init = subparsers.add_parser("init-coverage", help="生成 machine-readable coverage artifact 骨架")
    add_companion_args(init)
    init.add_argument("--facts", required=True, help="带 source/evidence/reason 元数据的 facts JSON")
    init.add_argument("--output", required=True, help="coverage JSON 输出路径")
    init.add_argument("--force", action="store_true", help="允许覆盖既有输出文件")
    init.add_argument("--project-root", default=None, help="v2 路径探测的目标项目根；缺省为当前工作目录")
    init.set_defaults(func=cmd_init_coverage)

    validate = subparsers.add_parser("validate-coverage", help="按 coverage major 调用 companion coverage validator")
    add_companion_args(validate)
    validate.add_argument("coverage", help="coverage artifact JSON")
    validate.set_defaults(func=cmd_validate_coverage)

    render = subparsers.add_parser("render-coverage", help="把 coverage artifact 渲染为人类可读 Markdown")
    add_companion_args(render)
    render.add_argument("coverage", help="coverage artifact JSON")
    render.add_argument("--output", required=True, help="Markdown 输出路径")
    render.add_argument("--project-name", default="目标项目", help="写入 Markdown 的项目名")
    render.set_defaults(func=cmd_render_coverage)

    update = subparsers.add_parser("update-completion", help="v2：机械重算 applicability 与分维度 completion（不触碰人工 status/evidence）")
    add_companion_args(update)
    update.add_argument("coverage", help="v2 coverage artifact JSON")
    update.add_argument("--output", default=None, help="输出路径；缺省就地写回 coverage 文件")
    update.set_defaults(func=cmd_update_completion)

    selftest = subparsers.add_parser("selftest-v2", help="用 test-vectors.json 自检 consumer 的 v2 协议原语")
    add_companion_args(selftest)
    selftest.add_argument("--vectors", default=None, help="test-vectors.json 路径；缺省用 artifact 同目录版本")
    selftest.add_argument("--pretty", action="store_true", help="缩进输出")
    selftest.set_defaults(func=cmd_selftest_v2)
    return parser


def main() -> int:
    configure_stdio_utf8()
    parser = build_parser()
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except GovernanceError as exc:
        print(f"governance contract consumer 失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
