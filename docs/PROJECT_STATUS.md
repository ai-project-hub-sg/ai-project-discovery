# PROJECT_STATUS

本文件是阶段、验证快照、远端配置事实和未决事项的唯一权威位置。`AGENTS.md` 不维护这些易变状态。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | 2026-12-03 |
| 阶段 | Phase 4：实现验证与开发分支交付 |
| 状态 | skill 重写、模板、references、可选工具、安装脚本、测试、统一验证和 CI workflow 已完成并推送到开发分支；等待用户审核 |
| 当前分支/远端 | `feat/skill-foundation` 跟踪 `origin/feat/skill-foundation`；`main` 已推送纯文档提交 `eb1cc901ac09b7946c1c4ddc23e3eea0c14792a7` |
| 允许修改范围 | 开发分支上的 skill、archive、tests、tools、workflow、安装脚本和相关文档更新 |
| 下一门 | 用户审核开发分支 Review Packet；通过后再进入 PR/CI/合并流程 |

## 用户已批准/补充的实施输入

- 接受 `ai-project-discovery` 名称和“发现/编排层 + `agents-md-authoring` 治理层”边界。
- `agency-agents` 保留为可选补强，不作为核心依赖。
- 开源许可证为 LGPL-2.1-only：允许动态库链接使用，固定 2.1，不自动授权未来版本。
- 开发时使用 `uv` 管理虚拟环境，避免干扰真实生成环境 Python 依赖。
- Git push 使用 SSH；PR/main 分支保护设置使用 HTTPS API；Windows Credential Manager 中的 `github-ai` 凭据可用于该类授权 API 操作。
- 旧 `project-discovery` 要归档进本仓库；在 agent 规则中强调它已归档，除回溯外无需阅读，但不要删除原目录。

## 远端配置事实

| 项目 | 已核验事实 | 时间 | 证据/限制 |
|---|---|---|---|
| main 初始提交 | `eb1cc901ac09b7946c1c4ddc23e3eea0c14792a7` 已推送到 `origin/main` | 2026-12-03 | `git ls-remote origin refs/heads/main` 返回同一 commit |
| main 保护 | 要求 PR；`required_approving_review_count=0`；dismiss stale reviews；enforce admins；禁止 force push/delete；要求 conversation resolution；required check 为 `quality` 且 strict | 2026-12-03 | GitHub API GET `/branches/main/protection` 返回 200；token 未输出 |
| required check `quality` | 已在保护规则中配置 | 2026-12-03 | workflow 已在本分支创建，但远端 CI 尚未实际运行，不能宣称 CI 通过 |

## 验证快照

| 时间 | 命令/检查 | 结果 | 限制 |
|---|---|---|---|
| 2026-12-03 | `uv sync` | 通过；CPython 3.11.18，安装 `pyyaml==6.0.2` | 本地 uv 环境，不影响全局 Python |
| 2026-12-03 | `uv run python tools/verify.py` | 通过 | 覆盖必需文件、Python 编译、Markdown 链接、secrets、skill contract、模板、许可证、归档、authority registry、workflow、uv lock、bash/PowerShell 语法 |
| 2026-12-03 | `uv run python -m unittest discover -s tests -v` | 通过：37 tests | 覆盖 agency 工具、commit message、安装 smoke、skill contract、模板 |
| 2026-12-03 | `ssh -o BatchMode=yes -T git@github-ai` | GitHub 认证为 `ai-project-hub-sg` | GitHub 无 shell，退出码 1 属预期 |
| 2026-12-03 | GitHub API repo GET | 200，仓库为 public | 只证明 API 凭据可用和仓库存在 |
| 2026-12-03 | GitHub Actions quality run `47025163706` | 通过 | 适用于 commit `80eb9a18582bd484e0b928578e6de6853a9363ba`；若后续状态文档更新产生新提交，最新 CI 状态以远端 Actions 为准 |
| 2026-12-03 | 真实技能库安装 | 未运行 | 安装只在临时 target root smoke test 中验证；未经用户审核不安装到真实技能库 |
| 2026-12-03 | 真实 agent 试用 | 未运行 | 需用户审核后再决定是否安装/试用 |

## 未决事项

1. 用户尚未审核本阶段 Review Packet。
2. PR 尚未创建；CI 尚未在远端运行；main 尚未合并实现。
3. fixture 项目生成结果已有模板/契约测试覆盖，但真实 agent 试用未执行。

## 不适用项

| 项 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| 产品 UI 三阶段（粗图/高保真/Demo） | 不适用 | 本仓库是 skill/agent 工具，无产品 UI | 若未来增加用户界面 |
| 数据库/迁移 | 不适用 | 无持久化服务 | 若未来增加服务端状态 |
| 后端联调 | 不适用 | 无后端服务 | 若未来增加远端服务 |
