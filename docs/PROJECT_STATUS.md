# PROJECT_STATUS

本文件是阶段、验证快照、远端配置事实和未决事项的唯一权威位置。`AGENTS.md` 不维护这些易变状态。本快照是时间点记录；最新 PR/CI 状态仍以 GitHub 远端为准。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | 2026-12-03 |
| 阶段 | Phase 6：版本治理与新项目防遗漏机制提案 |
| 状态 | PR #1 已合入 `main`；main quality CI 通过；skill 已链接安装到四个本地技能库；Devin 侧真实加载/调用验证通过；版本治理和治理覆盖矩阵提案已在本地分支实现，等待用户审核 |
| 当前分支/远端 | `main` 已合并到 `63450931ca653730a24d5ab84dc2779375dfa745`；`feat/versioning-governance` 是本地状态/版本治理更新分支，尚未推送 |
| 允许修改范围 | 状态、决策、CR、版本治理、CI tag 检查、companion contract、发现模板和相关测试；不改变许可证、归档边界或真实技能库安装状态 |
| 下一门 | 用户审核 CR-0001/D-0011 与状态更新分支；批准后才可 push/PR/合并 |

## 用户已批准/补充的实施输入

- 接受 `ai-project-discovery` 名称和“发现/编排层 + `agents-md-authoring` 治理层”边界。
- `agency-agents` 保留为可选补强，不作为核心依赖。
- 开源许可证为 LGPL-2.1-only：允许动态库链接使用，固定 2.1，不自动授权未来版本。
- 开发时使用 `uv` 管理虚拟环境，避免干扰真实生成环境 Python 依赖。
- Git push 使用 SSH；PR/main 分支保护设置使用 HTTPS API；Windows Credential Manager 中的 `github-ai` 凭据可用于该类授权 API 操作。
- 旧 `project-discovery` 要归档进本仓库；在 agent 规则中强调它已归档，除回溯外无需阅读，但不要删除原目录。
- main required approving review count 保持 `0`，原因是当前项目没有其他贡献者。
- “提交/安装到技能仓库”包括 GitHub 仓库交付和本地技能库链接安装；PR 合并后需要真实安装和真实 agent 试用。
- 用户审核 PR #1 后明确批准：“批准，执行吧”。
- 用户指出 ai- 系列已有版本管理约束，并要求不仅补齐本仓库，还要避免新项目重复遇到同样问题。

## 远端配置事实

| 项目 | 已核验事实 | 时间 | 证据/限制 |
|---|---|---|---|
| main 初始提交 | `eb1cc901ac09b7946c1c4ddc23e3eea0c14792a7` 已推送到 `origin/main` | 2026-12-03 | `git ls-remote origin refs/heads/main` 曾返回同一 commit；现已被 merge commit 前进 |
| PR #1 | 已通过 GitHub API 合并；merge commit 为 `63450931ca653730a24d5ab84dc2779375dfa745` | 2026-12-03 | API 返回 `merged=true`；本地 `main` 已 fast-forward 到同一 commit |
| main 保护 | 要求 PR；`required_approving_review_count=0`；dismiss stale reviews；enforce admins；禁止 force push/delete；要求 conversation resolution；required check 为 `quality` 且 strict | 2026-12-03 | GitHub API GET `/branches/main/protection` 返回 200；token 未输出 |
| main CI | quality run `47026897693` 在 merge commit `63450931ca653730a24d5ab84dc2779375dfa745` 上成功 | 2026-12-03 | GitHub Actions API 返回 `status=completed`、`conclusion=success` |

## 验证快照

| 时间 | 命令/检查 | 结果 | 限制 |
|---|---|---|---|
| 2026-12-03 | `uv sync` | 通过；CPython 3.11.18，安装 `pyyaml==6.0.2` | 本地 uv 环境，不影响全局 Python |
| 2026-12-03 | `uv run python tools/verify.py` | 通过 | 覆盖必需文件、Python 编译、Markdown 链接、secrets、skill contract、模板、许可证、归档、authority registry、workflow、uv lock、版本、bash/PowerShell 语法 |
| 2026-12-03 | `uv run python -m unittest discover -s tests -v` | 通过：45 tests | 覆盖 agency 工具、commit message、安装 smoke、skill contract、模板、治理覆盖模板、版本/tag/pyproject 一致性 |
| 2026-12-03 | PR #1 quality run `47026649056` | 通过 | 适用于 PR head `2f4f7db966a8a437d233dee826f8bbca9a4a663e` |
| 2026-12-03 | main quality run `47026897693` | 通过 | 适用于 merge commit `63450931ca653730a24d5ab84dc2779375dfa745` |
| 2026-12-03 | `install.ps1` 真实安装 | 通过；四个目标均创建 junction | 目标为 `.agents`、Devin、Codex、Claude 技能库；未复制 skill 文件 |
| 2026-12-03 | `install.ps1` 第二次运行 | 通过；四个目标均为 `already linked` | 验证幂等性 |
| 2026-12-03 | 安装内容验收脚本 | 通过：4 个技能库中的 `SKILL.md` 与仓库源文件一致，references/templates/script 可读 | 不证明 Codex/Claude runtime 已实际加载 |
| 2026-12-03 | Devin 真实 skill 调用 | 通过：available skills 出现并成功调用 `ai-project-discovery`；来源为 `AppData\Roaming\devin\skills\ai-project-discovery\SKILL.md` | 只证明当前 Devin agent 真实加载/调用；不代表其他宿主 runtime 已启动验证 |
| 2026-12-03 | agency-agents 可选工具 `--help` | 通过 | 未安装 agency-agents roles，未联网拉取上游 |

## 版本管理现状

`main` 当前只有 `pyproject.toml` 中的开发版字段 `0.1.0-dev`，没有完整版本管理。本地 `feat/versioning-governance` 分支已按 CR-0001/D-0011 提案补齐：根 `VERSION` 为当前开发目标版本权威，`pyproject.toml` version 镜像它，`docs/VERSIONING.md` 定义 SemVer/tag/release 授权边界，`CHANGELOG.md` 记录变更，`tools/check_version.py` 和 CI/verify 做机器检查。该提案尚未推送、未 PR、未合并，不能视为 main 已建立版本管理。

## 未决事项

1. CR-0001/D-0011 尚未经用户审核；版本治理和治理覆盖矩阵仍未合入 main。
2. 远端 `feat/skill-foundation` 分支尚未删除；分支删除需要用户当次明确授权。
3. Codex、Claude、`.agents` runtime 未实际启动验证；目前只验证安装结构、链接和文件内容。
4. 旧 `project-discovery` 用户级原目录按要求保留；是否在未来禁用/改名/移除需要另行决策。
5. 真实安装采用 junction 指向本仓库工作区；开发分支上的未合并 skill 改动会实时反映到已安装技能。是否需要稳定 main worktree/副本安装策略，需另行决策。

## 不适用项

| 项 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| 产品 UI 三阶段（粗图/高保真/Demo） | 不适用 | 本仓库是 skill/agent 工具，无产品 UI | 若未来增加用户界面 |
| 数据库/迁移 | 不适用 | 无持久化服务 | 若未来增加服务端状态 |
| 后端联调 | 不适用 | 无后端服务 | 若未来增加远端服务 |
