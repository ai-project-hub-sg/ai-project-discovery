"""Tests for the project commit message checker."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "check_commit_messages.py"


def load_module():
    spec = importlib.util.spec_from_file_location("check_commit_messages", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load check_commit_messages")
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_commit_messages"] = module
    spec.loader.exec_module(module)
    return module


class CommitMessageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.module = load_module()

    def test_valid_chinese_commit_message(self) -> None:
        message = (
            "feat(skill): 建立项目发现审核门\n"
            "\n"
            "为什么：需要统一项目初始化流程。\n"
            "改了什么：加入模板和 references。\n"
            "\n"
            "验证：uv run python -m unittest discover -s tests -v 通过。\n"
        )
        self.assertEqual(self.module.validate_message(message), [])

    def test_missing_verification_line_fails(self) -> None:
        message = "fix: 修复模板链接\n\n说明变更。\n"
        errors = self.module.validate_message(message)
        self.assertIn("缺少必填的 `验证：` 行", errors)

    def test_english_or_low_information_summary_fails(self) -> None:
        english = self.module.validate_message("fix: fix template\n\nbody\n\n验证：已检查。\n")
        low = self.module.validate_message("fix: 修复问题\n\nbody\n\n验证：已检查。\n")
        self.assertIn("摘要应使用中文", english)
        self.assertIn("摘要信息量过低", low)

    def test_ai_signature_fails_without_separate_approval(self) -> None:
        message = "fix: 修复模板链接\n\nbody\n\n验证：已检查。\n\nCo-Authored-By: bot <bot@example.com>\n"
        errors = self.module.validate_message(message)
        self.assertTrue(any("AI 署名" in error for error in errors))

    def test_decode_utf8_before_gbk_fallback(self) -> None:
        message = "fix: 修复中文提交\n\n正文\n\n验证：已检查。\n"
        self.assertEqual(self.module.decode_stdin_bytes(message.encode("utf-8"), ["gbk"]), message)
        self.assertEqual(self.module.decode_stdin_bytes(message.encode("gb18030"), ["gb18030"]), message)


if __name__ == "__main__":
    unittest.main()
