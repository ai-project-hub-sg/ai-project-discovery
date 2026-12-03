#!/usr/bin/env python3
"""Validate project commit messages.

Format contract lives in docs/COMMIT_MESSAGES.md.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

TYPES = "feat|fix|docs|style|refactor|test|chore|ci|perf|revert"
SUBJECT_RE = re.compile(rf"^(?:{TYPES})(?:\([a-z0-9-]+\))?: .+")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
AI_SIGNATURE_RE = re.compile(r"co-authored-by|generated (with|by)|🤖|\[bot\]", re.IGNORECASE)
FORBIDDEN_SUMMARIES = {"更新文档", "修复问题", "优化结构", "misc", "wip", "update", "fix"}


def decode_stdin_bytes(payload: bytes, fallbacks: list[str] | None = None) -> str:
    encodings = ["utf-8-sig", *(fallbacks or []), "gb18030"]
    seen = set()
    for encoding in encodings:
        if encoding in seen:
            continue
        seen.add(encoding)
        try:
            return payload.decode(encoding)
        except UnicodeDecodeError:
            continue
    return payload.decode("utf-8", errors="replace")


def validate_message(message: str) -> list[str]:
    errors: list[str] = []
    normalized = message.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    subject = lines[0].strip() if lines else ""
    if not SUBJECT_RE.fullmatch(subject):
        errors.append("首行必须是 `<type>(<scope>): <中文摘要>`，type 使用英文小写")
    if len(subject) > 72:
        errors.append("摘要超过 72 字符")
    summary_text = subject.split(":", 1)[1].strip() if ":" in subject else ""
    if summary_text in FORBIDDEN_SUMMARIES:
        errors.append("摘要信息量过低")
    if summary_text and not CJK_RE.search(summary_text):
        errors.append("摘要应使用中文")
    if len(lines) < 3 or not lines[1].strip() == "" or not any(line.strip() for line in lines[2:]):
        errors.append("正文不能为空，且首行后应有一个空行")
    if not any(line.startswith("验证：") for line in lines):
        errors.append("缺少必填的 `验证：` 行")
    if AI_SIGNATURE_RE.search(normalized):
        errors.append("包含疑似 AI 署名；本项目署名政策要求每次单独询问，未获当次同意不得提交")
    return errors


def git_messages(range_spec: str, repo: Path) -> list[tuple[str, str]]:
    hashes = subprocess.run(
        ["git", "log", "--format=%H", range_spec],
        cwd=repo,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    ).stdout.splitlines()
    result = []
    for commit in hashes:
        message = subprocess.run(
            ["git", "show", "-s", "--format=%B", commit],
            cwd=repo,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        ).stdout
        result.append((commit, decode_stdin_bytes(message)))
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--stdin", action="store_true", help="read one commit message from stdin")
    source.add_argument("--file", type=Path, help="read one commit message from file")
    source.add_argument("--git-range", help="validate commits in git range, e.g. origin/main..HEAD or HEAD")
    parser.add_argument("--repo", type=Path, default=Path("."), help="repository root for --git-range")
    args = parser.parse_args(argv)

    messages: list[tuple[str, str]]
    if args.stdin:
        messages = [("stdin", decode_stdin_bytes(sys.stdin.buffer.read(), [sys.stdin.encoding or "utf-8"]))]
    elif args.file:
        messages = [(str(args.file), decode_stdin_bytes(args.file.read_bytes()))]
    else:
        try:
            messages = git_messages(args.git_range, args.repo.resolve())
        except subprocess.CalledProcessError as exc:
            print(f"[FAIL] unable to read git range {args.git_range}: {exc.stderr or exc}", file=sys.stderr)
            return 2

    failed = False
    for label, message in messages:
        errors = validate_message(message)
        if errors:
            failed = True
            print(f"[FAIL] {label}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"[OK] {label}")
    if not messages:
        print("[OK] no commits in range")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
