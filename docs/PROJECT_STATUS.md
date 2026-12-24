# PROJECT_STATUS

本文件是阶段、验证快照、远端配置事实和未决事项的唯一权威位置。`AGENTS.md` 不维护这些易变状态。本快照是时间点记录；最新 PR/CI 状态仍以 GitHub 远端为准。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | 2026-12-24 |
| 阶段 | 身份治理整改先行 PR 审核门 |
| 状态 | 本 PR 将 allowed roster registry 间接解析、repo-local 身份机制说明、`governance/` 机器治理数据分层和 verify/roster 机器检查拆成先行线；contract v2 consumer 与可选多分支治理能力保留在后续 feature PR |
| 当前分支/远端 | 本 PR 基于 main PR #3 merge commit `a1678c2853c79e50823ba166ebdb3318e29c72a3`；merge/CI 最新事实以远端和 Checks 为准 |
| 允许修改范围 | 身份治理、roster/registry 分层、约束区身份机制指针、verify 检查和相关状态/决策记录；不实现 contract v2 consumer、不改变版本号、不授权 release/tag |
| 下一门 | 人工审核本 PR diff、约束区最小 diff、验证结果和 commit/AI 署名；合并后再 rebase 后续 feature PR |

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
- 用户指出硬编码治理清单缺乏扩展性，要求 consumer 协议化；在阅读 `agents-md-authoring` 新迭代后明确指示：`1.link到main 2.修正cr-0001和d-0011 3.按推荐实现 4.同意`。
- 2026-12-14/15 用户裁决身份治理修复方向：repo-local git config 机制、约束区身份取值去值、allowed roster 单一权威位置 `governance/identity-roster.jsonl`、机器治理数据迁入 `governance/`；实施时用户明确说“同意，执行”。
- 2026-12-22 用户裁决当前工作拆成两个 PR：身份治理整改先行，contract v2 consumer 与后续能力随后。
- 2026-12-24 用户裁决 roster/authority-registry refinement 采用“只做零路径”：registry 保持 `governance/`，新增 `identity-roster` 登记，约束区与政策规范节不复制 roster 具体路径。
- 2026-12-24 用户裁决 author-drift-guard 集成走后续独立 PR；本 PR 不安装 hook/payload、不新增机制 config。
- 2026-12-24 用户在多源头冲突盘点后裁决贡献者身份约束采用 strict device-local 表述：取值零硬编码、roster 不构成本机使用许可、baseline/当前身份不一致暂停；机器强制边界如实保留到后续集成 PR。

## 远端配置事实

| 项目 | 已核验事实 | 时间 | 证据/限制 |
|---|---|---|---|
| main 保护 | 要求 PR；`required_approving_review_count=0`；dismiss stale reviews；enforce admins；禁止 force push/delete；要求 conversation resolution；required check 为 `quality` 且 strict | 2026-12-03 | GitHub API GET `/branches/main/protection` 返回 200；token 未输出；当前状态需现场查询 |
| PR #1 | 已通过 GitHub API 合并；merge commit 为 `63450931ca653730a24d5ab84dc2779375dfa745` | 2026-12-03 | API 返回 `merged=true`；本地 `main` 曾 fast-forward 到同一 commit |
| PR #2 | 已通过 GitHub API 合并；merge commit 为 `b0d8ce982eb90b5e97b4b68c9cbf1429c4093e50` | 2026-12-05 | API 返回 `merged=true`；合并前 quality 成功且 mergeable_state 为 clean |
| PR #3 | 已通过 GitHub API 合并；merge commit 为 `a1678c2853c79e50823ba166ebdb3318e29c72a3` | 2026-12-05 | API 返回 `merged=true`；本 PR 以该 commit 为基线 |

## 验证快照

| 时间 | 命令/检查 | 结果 | 限制 |
|---|---|---|---|
| 2026-12-05 | `uv run python tools/verify.py` | 通过 | 适用于 PR #2 时代工作区；历史快照 |
| 2026-12-05 | `uv run python -m unittest discover -s tests -v` | 通过：57 tests | 适用于 PR #2 时代工作区；历史快照 |
| 2026-12-24 | `uv run python tools/verify.py`（本 PR 预览） | 通过 | 覆盖迁移后的 authority registry、registry 间接解析的 identity roster 检查；尚未含后续 feature PR 的 branch registry 检查 |
| 2026-12-24 | `uv run python -m unittest discover -s tests -v`（本 PR 预览） | 通过：57 tests | 本 PR 不含 contract v2/多分支治理测试 |
| 2026-12-24 | `git diff --check`（本 PR 预览） | 待实际提交前复核 | 预览目录非 git diff；实际拆分时必须重新运行，不代表 CI 已通过 |

## 版本与 consumer 治理现状

`main` 已建立版本治理：根 `VERSION` 为当前开发目标版本权威，`pyproject.toml` version 镜像它，`docs/VERSIONING.md` 定义 SemVer/tag/release 授权边界，`CHANGELOG.md` 记录变更，`tools/check_version.py` 和 CI/verify 做机器检查。

`main` 也已建立 v1 governance contract consumer。contract v2 双栈 consumer、CR-0002 validation record 与可选多分支治理能力不在本 PR 内，后续 feature PR 需要在 main 前进后 rebase 并重新验证。

## 未决事项

1. 本 PR 的 diff、约束区最小 diff、commit message 和 AI 署名仍需当次人工确认；未确认前不得 commit/push/PR。
2. contract v2 consumer 与可选多分支治理能力后续 PR 尚未拆分/审核；其证据和 approval 不由本 PR 继承。`DECISIONS.md` 中 D-0013/D-0015/D-0016 编号由该并行 consumer 线预先分配，本先行 PR 暂时出现编号空洞是拆分集成顺序结果，后续 PR 补齐。
3. 远端 `feat/skill-foundation` 分支尚未删除；分支删除需要用户当次明确授权。
4. Codex、Claude、`.agents` runtime 未实际启动验证；目前只验证安装结构、链接和文件内容。
5. 旧 `project-discovery` 用户级原目录按要求保留；是否在未来禁用/改名/移除需要另行决策。
6. 其他 ai- 系列技能的 runtime 安装源是否逐一整改，不属于本 PR 范围；如需处理应分别决策。

## 不适用项

| 项 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| 产品 UI 三阶段（粗图/高保真/Demo） | 不适用 | 本仓库是 skill/agent 工具，无产品 UI | 若未来增加用户界面 |
| 数据库/迁移 | 不适用 | 无持久化服务 | 若未来增加服务端状态 |
| 后端联调 | 不适用 | 无后端服务 | 若未来增加远端服务 |
