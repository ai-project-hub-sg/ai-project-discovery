#!/usr/bin/env python3
"""Check or install selected agency-agents Codex roles without overwriting local roles.

The online upstream is pinned by default. Floating latest is allowed only through
an explicit --allow-floating-upstream flag.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


UPSTREAM = "https://github.com/msitarzewski/agency-agents.git"
PINNED_COMMIT = "8ae6164602c95ca78828b148b9052460ee426885"
CORE_ROLES = (
    "Product Manager",
    "Software Architect",
    "UX Architect",
    "UI Designer",
    "Frontend Developer",
    "Backend Architect",
    "Code Reviewer",
    "Reality Checker",
)
REQUIRED_FIELDS = ("name", "description", "developer_instructions")
RECEIPT_NAME = "agency-agents-install.json"
COMMIT_RE = re.compile(r"[0-9a-f]{40}")


@dataclass(frozen=True)
class Role:
    name: str
    description: str
    body: str
    source: Path

    @property
    def filename(self) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", self.name.lower()).strip("-")
        if not slug:
            raise ValueError(f"Cannot derive filename for role {self.name!r}")
        return f"{slug}.toml"

    def toml(self) -> str:
        result = "".join(
            f"{key} = {json.dumps(value, ensure_ascii=False)}\n"
            for key, value in (
                ("name", self.name),
                ("description", self.description),
                ("developer_instructions", self.body),
            )
        )
        parsed = tomllib.loads(result)
        if (parsed["name"], parsed["description"], parsed["developer_instructions"]) != (
            self.name, self.description, self.body
        ):
            raise ValueError(f"TOML round trip changed {self.name!r}")
        return result


@dataclass(frozen=True)
class Installed:
    path: Path
    data: dict | None
    error: str | None


@dataclass(frozen=True)
class SourceInfo:
    source: str
    commit: str
    dirty: bool | None
    fetched: bool
    local_path: Path

    def line(self) -> str:
        dirty = "unknown" if self.dirty is None else ("yes" if self.dirty else "no")
        return f"source={self.source} commit={self.commit} dirty={dirty} fetched={'yes' if self.fetched else 'no'}"

    def receipt(self) -> dict[str, object]:
        return {
            "source": self.source,
            "commit": self.commit,
            "dirty": self.dirty,
            "fetched": self.fetched,
        }


def scalar(value: str) -> str:
    value = value.strip()
    if value.startswith('"') and value.endswith('"'):
        return json.loads(value)
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    if not value or value in ("|", ">", "|-", ">-"):
        raise ValueError("Unsupported or empty name/description frontmatter scalar")
    return value


def parse_role(path: Path) -> Role | None:
    content = path.read_text(encoding="utf-8-sig")
    lines = content.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return None
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError(f"Unclosed frontmatter: {path}")
    fields: dict[str, str] = {}
    header = [line.rstrip("\r\n") for line in lines[1:end]]
    for index, line in enumerate(header):
        match = re.match(r"^(name|description):\s*(.*)$", line)
        if not match:
            continue
        key, value = match.groups()
        if value.strip().startswith(("|", ">")):
            raise ValueError(f"Unsupported YAML block scalar for {key}: {path}")
        continuation = []
        for following in header[index + 1:]:
            if following and following[0].isspace():
                continuation.append(following.strip())
            else:
                break
        if continuation:
            value = " ".join([value.strip(), *continuation]).strip()
        fields[key] = scalar(value)
    if not fields.get("name") or not fields.get("description"):
        raise ValueError(f"Missing name or description in {path}")
    # Only the first two --- fences delimit metadata. Later --- lines are body.
    body = "".join(lines[end + 1:]).rstrip("\r\n")
    if not body.strip():
        raise ValueError(f"Empty agent body: {path}")
    return Role(fields["name"], fields["description"], body, path)


def source_roles(source: Path) -> dict[str, Role]:
    if not source.is_dir():
        raise ValueError(f"Source directory does not exist: {source}")
    manifest = source / "divisions.json"
    try:
        divisions = json.loads(manifest.read_text(encoding="utf-8"))["divisions"]
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ValueError(f"Invalid agency-agents divisions.json at {manifest}: {exc}") from exc
    if not isinstance(divisions, dict) or not divisions:
        raise ValueError(f"Invalid divisions list in {manifest}")
    roles: dict[str, Role] = {}
    filenames: dict[str, Path] = {}
    for division in divisions:
        if not isinstance(division, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", division):
            raise ValueError(f"Invalid division name in {manifest}: {division!r}")
        directory = source / division
        if not directory.is_dir():
            raise ValueError(f"Missing division directory: {directory}")
        if not directory.resolve().is_relative_to(source.resolve()):
            raise ValueError(f"Division escapes source directory: {directory}")
        for path in sorted(directory.rglob("*.md")):
            if not path.resolve().is_relative_to(source.resolve()):
                raise ValueError(f"Agent file escapes source directory: {path}")
            role = parse_role(path)
            if role is None:
                continue
            if role.name in roles:
                raise ValueError(f"Duplicate source role {role.name!r}: {roles[role.name].source}, {path}")
            filename = role.filename.casefold()
            if filename in filenames:
                raise ValueError(f"Filename collision: {filenames[filename]} and {path} map to {filename}")
            roles[role.name] = role
            filenames[filename] = path
    if not roles:
        raise ValueError(f"No agency-agents roles found under {source}")
    return roles


def installed_roles(directory: Path) -> list[Installed]:
    if directory.exists() and not directory.is_dir():
        raise ValueError(f"Agents path is not a directory: {directory}")
    if not directory.is_dir():
        return []
    result = []
    for path in sorted(directory.glob("*.toml")):
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8-sig"))
            result.append(Installed(path, data, None))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            result.append(Installed(path, None, str(exc)))
    return result


def selected_names(args: argparse.Namespace, source: dict[str, Role] | None = None) -> list[str]:
    if args.all:
        if source is None:
            raise ValueError("--all requires install with a source; check needs explicit --roles")
        return sorted(source)
    if args.roles:
        names = [item.strip() for item in args.roles.split(",")]
        if any(not name for name in names):
            raise ValueError("--roles contains an empty name")
        return list(dict.fromkeys(names))
    return list(CORE_ROLES)


def classify(name: str, entries: list[Installed]) -> tuple[str, list[Installed]]:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".toml"
    by_name = [entry for entry in entries if entry.data and entry.data.get("name") == name]
    by_filename = [entry for entry in entries if entry.path.name.casefold() == slug.casefold()]
    if len(by_name) > 1:
        return "conflict-duplicate-name", by_name
    if by_filename and by_filename[0] not in by_name:
        item = by_filename[0]
        return ("malformed" if item.error else "conflict-filename"), [item]
    if not by_name:
        return "missing", []
    item = by_name[0]
    if any(not isinstance(item.data.get(key), str) or not item.data[key].strip() for key in REQUIRED_FIELDS):
        return "partial", [item]
    return "installed-needs-runtime-check", [item]


def git_output(*args: str, cwd: Path | None = None) -> str:
    command = ["git", *(["-C", str(cwd)] if cwd else []), *args]
    environment = os.environ.copy()
    environment["GIT_TERMINAL_PROMPT"] = "0"
    try:
        result = subprocess.run(
            command,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=environment,
            timeout=180 if args[0] == "clone" else 15,
        )
    except FileNotFoundError as exc:
        raise ValueError("Git executable not found; install Git for online source or use --source with a local checkout") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"Git timed out; use --source with a local agency-agents checkout: {' '.join(command)}") from exc
    if result.returncode:
        raise ValueError(f"git failed: {' '.join(command)}: {result.stderr.strip()}")
    return result.stdout.strip()


def inspect_source(source: Path, fetched: bool) -> SourceInfo:
    try:
        top_level = Path(git_output("rev-parse", "--show-toplevel", cwd=source)).resolve()
        if top_level != source.resolve():
            raise ValueError("Source is not a standalone Git checkout")
        commit = git_output("rev-parse", "HEAD", cwd=source)
        origin = git_output("remote", "get-url", "origin", cwd=source)
        dirty = bool(git_output("status", "--porcelain", "--untracked-files=normal", cwd=source))
        return SourceInfo(origin, commit, dirty, fetched, source)
    except (OSError, ValueError):
        return SourceInfo(str(source), "unknown", None, fetched, source)


def validate_commit(value: str) -> str:
    normalized = value.lower()
    if not COMMIT_RE.fullmatch(normalized):
        raise ValueError("--commit must be a full 40-character lowercase/hexadecimal commit id")
    return normalized


def fetch_upstream(destination: Path, commit: str, allow_floating: bool) -> SourceInfo:
    if allow_floating:
        git_output("clone", "--depth", "1", UPSTREAM, str(destination))
    else:
        git_output("clone", UPSTREAM, str(destination))
        git_output("checkout", "--detach", commit, cwd=destination)
    return inspect_source(destination, fetched=True)


def check(directory: Path, names: list[str]) -> int:
    entries = installed_roles(directory)
    print(f"agents-dir={directory} (disk inspection only; provider=unknown)")
    incomplete = []
    for name in names:
        status, matches = classify(name, entries)
        location = f" path={matches[0].path}" if matches else ""
        print(f"{name}: {status}{location}")
        if status != "installed-needs-runtime-check":
            incomplete.append(name)
    if incomplete:
        print("本阶段缺少或无法使用 agency-agents 角色：" + "、".join(incomplete))
        return 2
    print("磁盘文件完整；请在当前会话角色列表核对是否已加载。")
    return 0


def write_receipt(directory: Path, names: list[str], source: SourceInfo, authorization: str) -> Path:
    path = directory / RECEIPT_NAME
    operations: list[dict[str, object]] = []
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(existing.get("operations"), list):
                operations = existing["operations"]
        except (OSError, UnicodeError, json.JSONDecodeError, AttributeError):
            operations = []
    operations.append(
        {
            "installed_at": datetime.now(timezone.utc).isoformat(),
            "roles": names,
            "source": source.receipt(),
            "authorization": authorization,
        }
    )
    payload = json.dumps({"schema_version": 1, "operations": operations}, ensure_ascii=False, indent=2) + "\n"
    fd, temp_name = tempfile.mkstemp(prefix=".agency-receipt-", suffix=".tmp", dir=directory)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as output:
            output.write(payload)
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return path


def install(directory: Path, names: list[str], source: Path, source_info: SourceInfo, dry_run: bool, authorization: str | None) -> int:
    if not dry_run and not (authorization and authorization.strip()):
        raise ValueError("real install requires --authorization with a short user-approval evidence summary")
    roles = source_roles(source)
    absent = [name for name in names if name not in roles]
    if absent:
        raise ValueError("Source lacks exact role name(s): " + ", ".join(absent))
    entries = installed_roles(directory)
    # Validate every candidate before the first write, including TOML encoding.
    payloads: dict[str, str] = {}
    selected_filenames: set[str] = set()
    for name in names:
        role = roles[name]
        filename = role.filename.casefold()
        if filename in selected_filenames:
            raise ValueError(f"Selected roles collide on filename {role.filename}")
        selected_filenames.add(filename)
        payloads[name] = role.toml()
    plans: list[tuple[Role, Path, str]] = []
    conflicts = []
    for name in names:
        role = roles[name]
        status, matches = classify(name, entries)
        destination = directory / role.filename
        if status == "missing":
            plans.append((role, destination, payloads[name]))
        elif status == "installed-needs-runtime-check":
            item = matches[0]
            if item.data["description"] == role.description and item.data["developer_instructions"] == role.body:
                print(f"SKIP {name}: identical at {item.path}")
            else:
                conflicts.append(f"{name}: existing instructions differ at {item.path}")
        else:
            conflicts.append(f"{name}: {status} at {matches[0].path if matches else destination}")
    if conflicts:
        print("CONFLICT; no files written:", file=sys.stderr)
        for item in conflicts:
            print("  " + item, file=sys.stderr)
        return 2
    for role, destination, _ in plans:
        print(f"{'PLAN' if dry_run else 'INSTALL'} {role.name}: {destination}")
    if dry_run:
        print(f"dry-run: {len(plans)} file(s) planned, 0 written")
        return 0
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    try:
        for role, destination, payload in plans:
            # A same-directory hard link gives an atomic, no-overwrite publish.
            fd, temp_name = tempfile.mkstemp(prefix=".agency-agent-", suffix=".tmp", dir=directory)
            temp_path = Path(temp_name)
            try:
                with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as output:
                    output.write(payload)
                os.link(temp_path, destination)
                written.append(destination)
            finally:
                temp_path.unlink(missing_ok=True)
        receipt = write_receipt(directory, names, source_info, authorization.strip())
    except (OSError, ValueError) as exc:
        print(f"FAIL after {len(written)} role file(s): {exc}", file=sys.stderr)
        print("Partial install; existing files were not rolled back or overwritten.", file=sys.stderr)
        return 1
    if not plans:
        print("Already installed; 0 role files written. Receipt updated. Check current-session role availability separately.")
    else:
        print(f"Installed {len(written)} file(s). Recheck disk and current-session role availability.")
    print(f"receipt={receipt}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "install"))
    parser.add_argument("--agents-dir", type=Path, help="Codex agent directory (default: CODEX_HOME/agents or ~/.codex/agents)")
    parser.add_argument("--roles", help="Exact role names separated by commas; defaults to eight core roles")
    parser.add_argument("--all", action="store_true", help="Install all roles in source; not valid for check")
    parser.add_argument("--source", type=Path, help="Local agency-agents checkout approved by the user")
    parser.add_argument("--commit", help="Full upstream commit id to checkout; defaults to the pinned commit")
    parser.add_argument("--allow-floating-upstream", action="store_true", help="Explicitly allow unpinned upstream HEAD (not recommended)")
    parser.add_argument("--authorization", help="Short user-approval evidence summary required for real install")
    parser.add_argument("--dry-run", action="store_true", help="Show install plan without writing role files")
    args = parser.parse_args(argv)
    if args.action == "check" and (args.source or args.dry_run or args.commit or args.allow_floating_upstream or args.authorization):
        parser.error("--source, --commit, --allow-floating-upstream, --authorization and --dry-run are only valid for install")
    if args.all and args.roles:
        parser.error("Choose --all or --roles")
    if args.action == "check" and args.all:
        parser.error("--all is only valid for install")
    if args.allow_floating_upstream and (args.source or args.commit):
        parser.error("--allow-floating-upstream cannot be combined with --source or --commit")
    home = Path(os.environ["CODEX_HOME"]) if os.environ.get("CODEX_HOME") else Path.home() / ".codex"
    directory = (args.agents_dir or home / "agents").expanduser().resolve()
    try:
        commit = validate_commit(args.commit or PINNED_COMMIT) if args.action == "install" else None
        if args.action == "check":
            return check(directory, selected_names(args))
        if args.source:
            source = args.source.expanduser().resolve()
            source_info = inspect_source(source, fetched=False)
            if args.commit:
                if source_info.commit == "unknown":
                    raise ValueError("--commit cannot be verified because --source is not a standalone Git checkout")
                if source_info.commit.lower() != commit:
                    raise ValueError(f"--source HEAD {source_info.commit} does not match required --commit {commit}")
            print(source_info.line())
            roster = source_roles(source) if args.all else None
            return install(directory, selected_names(args, roster), source, source_info, args.dry_run, args.authorization)
        if args.allow_floating_upstream:
            print("WARNING: using floating upstream HEAD because --allow-floating-upstream was explicitly provided", file=sys.stderr)
        with tempfile.TemporaryDirectory(prefix="agency-agents-source-") as temporary:
            source = Path(temporary) / "agency-agents"
            source_info = fetch_upstream(source, commit, args.allow_floating_upstream)
            print(source_info.line())
            roster = source_roles(source)
            return install(directory, selected_names(args, roster), source, source_info, args.dry_run, args.authorization)
    except (OSError, UnicodeError, ValueError, tomllib.TOMLDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
