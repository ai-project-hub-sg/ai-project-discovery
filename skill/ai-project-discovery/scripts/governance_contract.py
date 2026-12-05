#!/usr/bin/env python3
"""ai-project-discovery 的 governance contract consumer helper。

职责：定位 agents-md-authoring companion、调用其 reference evaluator、生成
machine-readable coverage artifact 骨架、调用 coverage validator，并把 artifact
渲染为人类可读 Markdown。它不在本 skill 中硬编码 governance item 清单。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

SUPPORTED_CONTRACT_MAJOR = 1
COMPANION_NAME = "agents-md-authoring"
ARTIFACT_TYPE = "agents-md-authoring.governance-coverage"
COVERAGE_SCHEMA_VERSION = "1.0.0"
PREDICATE_SOURCES = {"repo_evidence", "user_answer", "host_fact", "not_determined"}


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


def add_companion_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--companion-root", default=None, help="显式 agents-md-authoring skill root；优先于环境变量和宿主查找")
    parser.add_argument("--contract", default=None, help="显式 governance-contract.json 路径；优先于环境变量和宿主查找")


def resolve_from_args(args: argparse.Namespace) -> CompanionResolution:
    return resolve_companion(args.companion_root, args.contract)


def cmd_locate(args: argparse.Namespace) -> int:
    companion = resolve_from_args(args)
    data = {
        "name": COMPANION_NAME,
        "status": "available",
        "source": companion.source,
        "root": str(companion.root),
        "contract": str(companion.contract),
    }
    json.dump(data, sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    companion = resolve_from_args(args)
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
    companion = resolve_from_args(args)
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
    companion = resolve_from_args(args)
    rich_facts = load_facts(Path(args.facts), require_metadata=True)
    evaluation = evaluate_with_companion(companion, Path(args.facts))
    artifact = build_coverage_skeleton(evaluation, rich_facts)
    write_json_file(output, artifact)
    print(f"coverage skeleton written: {output}")
    print("注意：骨架中的 applicable item 仍为 unknown；必须逐项审核证据后再声称完成。")
    return 0


def cmd_validate_coverage(args: argparse.Namespace) -> int:
    companion = resolve_from_args(args)
    code, output = validate_with_companion(companion, Path(args.coverage))
    if output:
        print(output, end="" if output.endswith("\n") else "\n")
    return code


def cmd_render_coverage(args: argparse.Namespace) -> int:
    companion = resolve_from_args(args)
    coverage = load_json_file(Path(args.coverage), "coverage artifact")
    if not isinstance(coverage, dict):
        raise GovernanceError("coverage artifact 顶层必须是 object")
    contract = load_json_file(companion.contract, "contract")
    if not isinstance(contract, dict):
        raise GovernanceError("contract 顶层必须是 object")
    assert_coverage_matches_companion(coverage, contract, companion)
    validation_code, validation_output = validate_with_companion(companion, Path(args.coverage))
    if validation_code != 0:
        raise GovernanceError("coverage artifact 未通过 companion validator，拒绝渲染：\n" + validation_output.strip())
    markdown = render_coverage_markdown(coverage, contract, args.project_name)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown, encoding="utf-8", newline="\n")
    print(f"coverage markdown written: {output}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    locate = subparsers.add_parser("locate", help="定位 companion 并输出调试信息")
    add_companion_args(locate)
    locate.set_defaults(func=cmd_locate)

    evaluate = subparsers.add_parser("evaluate", help="调用 companion reference evaluator")
    add_companion_args(evaluate)
    evaluate.add_argument("--facts", required=True, help="facts JSON")
    evaluate.add_argument("--strict", action="store_true", help="evaluation.status 非 complete 时返回 1")
    evaluate.add_argument("--pretty", action="store_true", help="缩进输出")
    evaluate.set_defaults(func=cmd_evaluate)

    init_facts = subparsers.add_parser("init-facts", help="按当前 contract predicates 动态生成 facts 骨架")
    add_companion_args(init_facts)
    init_facts.add_argument("--output", required=True, help="facts JSON 输出路径")
    init_facts.add_argument("--force", action="store_true", help="允许覆盖既有输出文件")
    init_facts.set_defaults(func=cmd_init_facts)

    init = subparsers.add_parser("init-coverage", help="生成 machine-readable coverage artifact 骨架")
    add_companion_args(init)
    init.add_argument("--facts", required=True, help="带 source/evidence/reason 元数据的 facts JSON")
    init.add_argument("--output", required=True, help="coverage JSON 输出路径")
    init.add_argument("--force", action="store_true", help="允许覆盖既有输出文件")
    init.set_defaults(func=cmd_init_coverage)

    validate = subparsers.add_parser("validate-coverage", help="调用 companion coverage validator")
    add_companion_args(validate)
    validate.add_argument("coverage", help="coverage artifact JSON")
    validate.set_defaults(func=cmd_validate_coverage)

    render = subparsers.add_parser("render-coverage", help="把 coverage artifact 渲染为人类可读 Markdown")
    add_companion_args(render)
    render.add_argument("coverage", help="coverage artifact JSON")
    render.add_argument("--output", required=True, help="Markdown 输出路径")
    render.add_argument("--project-name", default="目标项目", help="写入 Markdown 的项目名")
    render.set_defaults(func=cmd_render_coverage)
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
