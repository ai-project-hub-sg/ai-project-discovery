# TEST_PLAN

## 1. 测试目标

验证对象不是业务 UI，而是 skill 仓库契约、模板、脚本、安装行为和文档治理。

## 2. 测试层级

| 层级 | 内容 | 工具/命令 |
|---|---|---|
| 语法 | Python 脚本编译、PowerShell/Bash 安装脚本解析 | `uv run python -m py_compile`、PowerShell parser、`bash -n` |
| 单元 | `agency_agents.py` 的角色解析、pin/floating 策略、冲突、安全写入、Windows 路径 | `uv run python -m unittest discover -s tests -v` |
| 契约 | skill frontmatter、必备文件、references/assets 存在、链接目标存在 | `tests/test_skill_contract.py` |
| 模板 | 模板可实例化、必要占位符替换、生成骨架不污染 AGENTS | `tests/test_templates.py` |
| 安全 | secrets 扫描、禁止 token 写 remote URL、归档不误标为权威 | `tools/verify.py` |
| 版本 | SemVer、`VERSION` 与 pyproject 镜像一致、release tag 一致且禁止 dev tag | `tests/test_check_version.py`、`tools/check_version.py` |
| governance consumer | companion 定位、动态枚举 MINOR 新 item、unknown fail-closed、ambiguous fail-closed、hash drift、coverage init/validate/render | `tests/test_governance_contract.py` |
| 安装 smoke | 临时 target root 中创建链接、幂等、无 force 不覆盖旧副本；默认安装源在非 main checkout 上 fail closed，显式环境例外可测试 | `tests/test_install_scripts.py` |
| CI | GitHub Actions quality workflow | 远端实际运行结果以 Actions 为准 |

## 3. fixture 验收

开发完成后至少用两个临时 fixture 项目验证：

1. 空产品 UI 项目：应保留需求/架构、粗图、高保真、可点击 Demo 三个人工门。
2. 无 UI CLI/library 或 skill 项目：应使用 API/CLI contract、可运行示例、安装 smoke test 等替代验收门，并显式记录 UI 门不适用理由。

检查生成结果：

- `AGENTS.md` 不包含阶段、验证结果、批准状态。
- `docs/PROJECT_STATUS.md` 和 `docs/DECISIONS.md` 存在或有明确裁剪理由。
- 治理生成遵循 `agents-md-authoring`；companion 缺失时不静默 fallback。
- `GOVERNANCE_COVERAGE.json` 逐项枚举 contract items 且每个 item 恰好出现一次；公开/分发/安装/长期维护项目不得静默省略版本/tag/release/CHANGELOG 治理。

## 4. 发布前冒烟

- `uv run python tools/verify.py` 通过。
- 所有单元测试通过。
- 安装脚本在临时目录 smoke test 通过。
- Git diff 无 whitespace 错误。
- 无秘密材料。
- CI 未实际运行前，不得在状态文档或聊天中宣称 CI 通过。
