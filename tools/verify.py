#!/usr/bin/env python3
"""Unified local verification entry for ai-project-discovery."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", ".venv", "tmp", ".tmp", "__pycache__", ".pytest_cache", ".ruff_cache"}

GOVERNANCE_DIR = "governance"
AUTHORITY_REGISTRY_PATH = f"{GOVERNANCE_DIR}/authority-registry.json"
BRANCH_OWNERSHIP_PATH = "docs/branch-ownership.json"

REQUIRED_FILES = [
    "AGENTS.md",
    "README.md",
    "LICENSE",
    "SECURITY.md",
    "VERSION",
    "CHANGELOG.md",
    "pyproject.toml",
    "uv.lock",
    "install.ps1",
    "install.sh",
    "docs/PRD.md",
    "docs/ARCHITECTURE.md",
    "docs/PROJECT_DISCOVERY.md",
    "docs/PROJECT_STATUS.md",
    "docs/DECISIONS.md",
    "docs/DEVELOPMENT.md",
    "docs/TEST_PLAN.md",
    "docs/GIT_GOVERNANCE.md",
    "docs/COMMIT_MESSAGES.md",
    "docs/CI_CD.md",
    "docs/VERSIONING.md",
    "docs/INFORMATION_AUTHORITY.md",
    AUTHORITY_REGISTRY_PATH,
    "docs/BRANCHING.md",
    BRANCH_OWNERSHIP_PATH,
    "skill/ai-project-discovery/SKILL.md",
    "skill/ai-project-discovery/scripts/agency_agents.py",
    "archive/README.md",
    "archive/project-discovery/SKILL.md",
]

REQUIRED_SKILL_FILES = [
    "assets/PROJECT_DISCOVERY.template.md",
    "assets/PROJECT_STATUS.template.md",
    "assets/DECISIONS.template.md",
    "assets/STAGE_GATES.template.md",
    "assets/WIREFRAMES.template.md",
    "assets/DESIGN_SPEC.template.md",
    "assets/PRODUCT_BASELINE.template.md",
    "assets/REVIEW_GUIDE.template.md",
    "assets/CR.template.md",
    "assets/BRANCHING.template.md",
    "assets/branch-ownership.template.json",
    "references/discovery-method.md",
    "references/project-type-gates.md",
    "references/role-orchestration.md",
    "references/companion-skills.md",
    "references/agency-agents-security.md",
    "references/parallel-development-governance.md",
    "scripts/agency_agents.py",
    "scripts/governance_contract.py",
]

SECRET_PATTERNS = [
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "GitHub PAT"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{20,}"), "GitHub fine-grained PAT"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "OpenAI-style key"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"https://[^\s/<]+@github\.com"), "credential in GitHub HTTPS URL"),
]

TEXT_SUFFIXES = {".md", ".py", ".sh", ".ps1", ".yml", ".yaml", ".json", ".toml", ".txt", ".gitignore", ".gitattributes"}


def iter_files() -> list[Path]:
    result = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(ROOT).parts
        if any(part in EXCLUDED_DIRS for part in rel_parts):
            continue
        result.append(path)
    return sorted(result)


def is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in {"LICENSE", "VERSION", ".gitignore", ".gitattributes"}


def check_required_files() -> list[str]:
    missing = [path for path in REQUIRED_FILES if not (ROOT / path).is_file()]
    return [f"missing required file: {path}" for path in missing]


def check_python_compile() -> list[str]:
    errors = []
    python_files = [path for path in iter_files() if path.suffix == ".py"]
    for path in python_files:
        try:
            source = path.read_text(encoding="utf-8")
            compile(source, str(path), "exec")
        except (SyntaxError, UnicodeDecodeError) as exc:
            errors.append(f"Python compile failed: {path.relative_to(ROOT)}: {exc}")
    return errors


def markdown_links() -> list[str]:
    errors = []
    link_re = re.compile(r"\[[^]]+\]\(([^)\s]+)(?:\s+[^)]*)?\)")
    for path in iter_files():
        if path.suffix.lower() != ".md":
            continue
        rel = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"Markdown is not UTF-8: {rel}")
            continue
        for match in link_re.finditer(text):
            raw = match.group(1).strip("<>")
            if not raw or raw.startswith("#") or "://" in raw or raw.startswith(("mailto:", "tel:")):
                continue
            target = raw.split("#", 1)[0]
            if not target:
                continue
            target = urllib.parse.unquote(target)
            if not (path.parent / target).resolve().exists():
                errors.append(f"broken Markdown link: {rel}: {raw}")
    return errors


def check_secrets() -> list[str]:
    errors = []
    for path in iter_files():
        if not is_text_file(path) or path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = path.relative_to(ROOT)
        for pattern, label in SECRET_PATTERNS:
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                errors.append(f"possible {label}: {rel}:{line}")
    return errors


def parse_frontmatter(text: str) -> dict[str, str]:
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


def check_skill_contract() -> list[str]:
    errors = []
    skill_root = ROOT / "skill" / "ai-project-discovery"
    skill = skill_root / "SKILL.md"
    if not skill.is_file():
        return ["missing skill/ai-project-discovery/SKILL.md"]
    frontmatter = parse_frontmatter(skill.read_text(encoding="utf-8"))
    if frontmatter.get("name") != "ai-project-discovery":
        errors.append("skill frontmatter name must be ai-project-discovery")
    if not frontmatter.get("description"):
        errors.append("skill frontmatter description is empty")
    for rel in REQUIRED_SKILL_FILES:
        if not (skill_root / rel).is_file():
            errors.append(f"missing skill file: {rel}")
    text = skill.read_text(encoding="utf-8")
    for required in ("agents-md-authoring", "Review Packet", "旧版 `project-discovery` 已归档"):
        if required not in text:
            errors.append(f"SKILL.md missing required contract phrase: {required}")
    return errors


def check_templates() -> list[str]:
    errors = []
    assets = ROOT / "skill" / "ai-project-discovery" / "assets"
    for path in sorted(assets.glob("*.template.md")):
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        if "<待填写" in text or "<project" in text.lower():
            errors.append(f"template contains generic unfilled marker: {rel}")
        if "{{" not in text:
            errors.append(f"template has no instantiation placeholders: {rel}")
        if path.name == "PROJECT_STATUS.template.md" and "验证快照" not in text:
            errors.append("PROJECT_STATUS template missing verification snapshot section")
        if path.name == "STAGE_GATES.template.md" and "不适用" not in text:
            errors.append("STAGE_GATES template missing explicit not-applicable rule")
    return errors


def check_license_consistency() -> list[str]:
    errors = []
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8", errors="replace") if (ROOT / "LICENSE").exists() else ""
    readme = (ROOT / "README.md").read_text(encoding="utf-8", errors="replace") if (ROOT / "README.md").exists() else ""
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8", errors="replace") if (ROOT / "pyproject.toml").exists() else ""
    decisions = (ROOT / "docs" / "DECISIONS.md").read_text(encoding="utf-8", errors="replace") if (ROOT / "docs" / "DECISIONS.md").exists() else ""
    if "GNU LESSER GENERAL PUBLIC LICENSE" not in license_text or "Version 2.1, February 1999" not in license_text:
        errors.append("LICENSE is not recognizable LGPL-2.1 text")
    for label, text in (("README.md", readme), ("pyproject.toml", pyproject), ("docs/DECISIONS.md", decisions)):
        if "LGPL-2.1-only" not in text:
            errors.append(f"{label} does not declare LGPL-2.1-only")
    return errors


def check_archive_boundary() -> list[str]:
    errors = []
    archive = ROOT / "archive" / "project-discovery"
    if not archive.is_dir():
        return ["missing archive/project-discovery"]
    for path in archive.rglob("*"):
        if path.is_file() and (path.suffix == ".pyc" or "__pycache__" in path.parts):
            errors.append(f"archive contains generated Python artifact: {path.relative_to(ROOT)}")
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    if "除回溯外不阅读" not in agents and "除追溯旧行为来源外" not in agents:
        errors.append("AGENTS.md does not state archive read restriction")
    return errors


def run_command(command: list[str]) -> tuple[int, str]:
    try:
        result = subprocess.run(command, cwd=ROOT, text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        return result.returncode, result.stdout
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)


def check_scripts_and_lock() -> tuple[list[str], list[str]]:
    errors = []
    notes = []
    if shutil.which("uv"):
        code, output = run_command(["uv", "lock", "--check"])
        if code:
            errors.append("uv lock --check failed: " + output.strip())
        else:
            notes.append("uv lock --check passed")
    else:
        errors.append("uv executable not found")
    code, output = run_command([sys.executable, "tools/check_version.py", "--pyproject", "pyproject.toml"])
    if code:
        errors.append("version check failed: " + output.strip())
    else:
        notes.append("version check passed")
    if shutil.which("bash"):
        code, output = run_command(["bash", "-n", "install.sh"])
        if code:
            errors.append("bash -n install.sh failed: " + output.strip())
        else:
            notes.append("bash -n install.sh passed")
    else:
        notes.append("bash not found; install.sh syntax check skipped")
    shell = shutil.which("pwsh") or shutil.which("powershell")
    if shell:
        command = [shell, "-NoProfile", "-Command", "[ScriptBlock]::Create((Get-Content -Raw './install.ps1')) > $null"]
        code, output = run_command(command)
        if code:
            errors.append("PowerShell parse check failed: " + output.strip())
        else:
            notes.append("PowerShell parse check passed")
    else:
        notes.append("PowerShell/pwsh not found; install.ps1 parse check skipped")
    return errors, notes


def load_authority_registry() -> tuple[dict[str, object] | None, list[str]]:
    path = ROOT / AUTHORITY_REGISTRY_PATH
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, [f"invalid authority registry: {exc}"]
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("facts"), list):
        return None, ["authority registry missing version=1 and facts list"]
    return data, []


def authority_registry_value(data: dict[str, object], key: str) -> object | None:
    for item in data.get("facts", []):
        if isinstance(item, dict) and item.get("key") == key:
            return item.get("authority")
    return None


def check_authority_registry() -> list[str]:
    data, load_errors = load_authority_registry()
    if load_errors:
        return load_errors
    errors = []
    seen_keys = set()
    for item in data["facts"]:
        if not isinstance(item, dict) or not item.get("key") or not item.get("authority"):
            errors.append("authority registry fact missing key/authority")
            continue
        key = item["key"]
        authority = item["authority"]
        if key in seen_keys:
            errors.append(f"authority registry duplicate key: {key}")
        seen_keys.add(key)
        if not isinstance(authority, str) or not (ROOT / authority).exists():
            errors.append(f"authority target missing: {authority}")
    if "identity-roster" not in seen_keys:
        errors.append("authority registry missing identity-roster fact")
    return errors


ROSTER_META_REQUIRED = {"format": "identity-roster", "version": 1}
ROSTER_META_KEYS = {"format", "version", "authority", "mutation_policy"}
ROSTER_ENTRY_KEYS = {"name", "email", "context", "added"}
ROSTER_ENTRY_REQUIRED = {"name", "email"}
ROSTER_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+$")


def check_identity_roster() -> list[str]:
    errors = []
    registry, registry_errors = load_authority_registry()
    if registry_errors:
        return [f"identity roster location unavailable: {error}" for error in registry_errors]
    roster_location = authority_registry_value(registry, "identity-roster")
    if not isinstance(roster_location, str) or not roster_location:
        return ["authority registry missing identity-roster authority"]
    roster_path = Path(roster_location)
    if roster_path.is_absolute() or ".." in roster_path.parts:
        return [f"identity roster authority is not a safe repo-relative path: {roster_location}"]
    path = ROOT / roster_path
    try:
        raw_lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return [f"identity roster unreadable: {exc}"]
    while raw_lines and not raw_lines[-1].strip():
        raw_lines.pop()
    if not raw_lines:
        return ["identity roster is empty"]
    rows = []
    for lineno, line in enumerate(raw_lines, start=1):
        if not line.strip():
            errors.append(f"identity roster line {lineno}: blank line not allowed")
            continue
        try:
            rows.append((lineno, json.loads(line)))
        except json.JSONDecodeError as exc:
            errors.append(f"identity roster line {lineno}: invalid JSONL ({exc})")
    if not rows:
        return errors or ["identity roster has no parseable rows"]
    first_lineno, first = rows[0]
    if first_lineno != 1 or not isinstance(first, dict) or "_meta" not in first:
        errors.append("identity roster line 1 must be the _meta record")
    else:
        meta = first["_meta"]
        if not isinstance(meta, dict):
            errors.append("identity roster _meta must be an object")
        else:
            for key, expected in ROSTER_META_REQUIRED.items():
                if meta.get(key) != expected:
                    errors.append(f"identity roster _meta.{key} must be {expected!r}")
            for key in ("authority", "mutation_policy"):
                if not meta.get(key):
                    errors.append(f"identity roster _meta missing {key}")
            unknown = set(meta) - ROSTER_META_KEYS
            if unknown:
                errors.append(f"identity roster _meta unknown keys: {sorted(unknown)}")
    seen = set()
    for lineno, row in rows[1:]:
        if not isinstance(row, dict):
            errors.append(f"identity roster line {lineno}: entry must be an object")
            continue
        if "_meta" in row:
            errors.append(f"identity roster line {lineno}: _meta not allowed in data rows")
            continue
        missing = ROSTER_ENTRY_REQUIRED - set(row)
        if missing:
            errors.append(f"identity roster line {lineno}: missing required fields {sorted(missing)}")
        unknown = set(row) - ROSTER_ENTRY_KEYS
        if unknown:
            errors.append(f"identity roster line {lineno}: unknown fields {sorted(unknown)}")
        email = row.get("email")
        if isinstance(email, str) and not ROSTER_EMAIL_RE.match(email):
            errors.append(f"identity roster line {lineno}: malformed email")
        pair = (row.get("name"), row.get("email"))
        if None not in pair:
            if pair in seen:
                errors.append(f"identity roster line {lineno}: duplicate name+email entry")
            seen.add(pair)
    return errors


BRANCH_REGISTRY_TOP_KEYS = {"version", "branches", "exceptions"}
BRANCH_ENTRY_KEYS = {"status", "write", "notes"}
BRANCH_EXCEPTION_KEYS = {"branch", "path", "reason", "remove_when"}
BRANCH_STATUSES = {"active", "integrated", "inactive"}


def valid_branch_pattern(value: object) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    if value.startswith("/") or "\\" in value:
        return False
    parts = [part for part in value.split("/") if part]
    return bool(parts) and ".." not in parts


def branch_patterns_overlap(left: str, right: str) -> bool:
    if left == right:
        return True
    for first, second in ((left, right), (right, left)):
        if first.endswith("/**"):
            prefix = first[:-3].rstrip("/")
            if second == prefix or second.startswith(prefix + "/"):
                return True
            if second.endswith("/**") and second[:-3].rstrip("/").startswith(prefix + "/"):
                return True
    return False


def check_branch_ownership_registry() -> list[str]:
    errors: list[str] = []
    path = ROOT / BRANCH_OWNERSHIP_PATH
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"invalid branch ownership registry: {exc}"]
    if not isinstance(data, dict):
        return ["branch ownership registry must be a JSON object"]
    unknown = set(data) - BRANCH_REGISTRY_TOP_KEYS
    if unknown:
        errors.append(f"branch ownership registry unknown top-level keys: {sorted(unknown)}")
    if data.get("version") != 1:
        errors.append("branch ownership registry version must be 1")
    branches = data.get("branches")
    if not isinstance(branches, dict):
        errors.append("branch ownership registry branches must be an object")
        branches = {}
    active: dict[str, list[str]] = {}
    for name, entry in branches.items():
        label = f"branch ownership branch {name!r}"
        if not isinstance(entry, dict):
            errors.append(f"{label}: entry must be an object")
            continue
        unknown_entry_keys = set(entry) - BRANCH_ENTRY_KEYS
        if unknown_entry_keys:
            errors.append(f"{label}: unknown keys {sorted(unknown_entry_keys)}")
        status = entry.get("status")
        if status not in BRANCH_STATUSES:
            errors.append(f"{label}: status must be one of {sorted(BRANCH_STATUSES)}")
        write = entry.get("write")
        if not isinstance(write, list):
            errors.append(f"{label}: write must be an array")
            continue
        invalid = [value for value in write if not valid_branch_pattern(value)]
        if invalid:
            errors.append(f"{label}: invalid write patterns {invalid!r}")
        notes = entry.get("notes")
        if notes is not None and not isinstance(notes, str):
            errors.append(f"{label}: notes must be a string when present")
        if status == "active":
            active[name] = [value for value in write if isinstance(value, str)]
    active_items = list(active.items())
    for index, (left_name, left_patterns) in enumerate(active_items):
        for right_name, right_patterns in active_items[index + 1 :]:
            for left in left_patterns:
                for right in right_patterns:
                    if branch_patterns_overlap(left, right):
                        errors.append(f"overlapping active ownership: {left_name}:{left} vs {right_name}:{right}")
    exceptions = data.get("exceptions")
    if not isinstance(exceptions, list):
        errors.append("branch ownership registry exceptions must be an array")
        return errors
    for index, exception in enumerate(exceptions):
        label = f"branch ownership exception[{index}]"
        if not isinstance(exception, dict):
            errors.append(f"{label}: entry must be an object")
            continue
        unknown_exception_keys = set(exception) - BRANCH_EXCEPTION_KEYS
        if unknown_exception_keys:
            errors.append(f"{label}: unknown keys {sorted(unknown_exception_keys)}")
        for key in ("branch", "path", "reason", "remove_when"):
            if not isinstance(exception.get(key), str) or not exception.get(key):
                errors.append(f"{label}: {key} must be a non-empty string")
        if isinstance(exception.get("path"), str) and not valid_branch_pattern(exception["path"]):
            errors.append(f"{label}: invalid path pattern")
    return errors


def check_workflow_contract() -> list[str]:
    path = ROOT / ".github" / "workflows" / "quality.yml"
    if not path.is_file():
        return ["missing .github/workflows/quality.yml"]
    try:
        import yaml
    except ImportError:
        return ["PyYAML is required for workflow validation; run through uv sync"]
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [f"workflow YAML parse failed: {exc}"]
    errors = []
    if data.get("name") != "quality":
        errors.append("workflow name must be quality")
    triggers = data.get("on") or data.get(True)
    if not isinstance(triggers, dict):
        errors.append("workflow missing trigger map")
    else:
        push = triggers.get("push") or {}
        pull_request = triggers.get("pull_request") or {}
        if "main" not in (push.get("branches") or []):
            errors.append("workflow must trigger on push to main")
        if "feat/**" not in (push.get("branches") or []):
            errors.append("workflow must trigger on push to feat/**")
        if "v*" not in (push.get("tags") or []):
            errors.append("workflow must trigger on push to v* tags")
        if "main" not in (pull_request.get("branches") or []):
            errors.append("workflow must trigger on pull_request to main")
    job = (data.get("jobs") or {}).get("quality") or {}
    if job.get("name") != "quality":
        errors.append("quality job must expose check name 'quality'")
    return errors


def main() -> int:
    checks = [
        ("required files", check_required_files),
        ("Python compile", check_python_compile),
        ("Markdown links", markdown_links),
        ("secrets", check_secrets),
        ("skill contract", check_skill_contract),
        ("templates", check_templates),
        ("license consistency", check_license_consistency),
        ("archive boundary", check_archive_boundary),
        ("authority registry", check_authority_registry),
        ("identity roster", check_identity_roster),
        ("branch ownership registry", check_branch_ownership_registry),
        ("workflow contract", check_workflow_contract),
    ]
    failed = False
    for label, check in checks:
        errors = check()
        if errors:
            failed = True
            print(f"[FAIL] {label}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"[OK] {label}")
    errors, notes = check_scripts_and_lock()
    for note in notes:
        print(f"[OK] {note}")
    if errors:
        failed = True
        print("[FAIL] script/lock checks")
        for error in errors:
            print(f"  - {error}")
    else:
        print("[OK] script/lock checks")
    if failed:
        print("verification failed")
        return 1
    print("verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
