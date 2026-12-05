# PROJECT_STATUS

本文件是阶段、验证快照、远端配置事实和未决事项的唯一权威位置。`AGENTS.md` 不维护这些易变状态。本快照是时间点记录；最新 PR/CI 状态仍以 GitHub 远端为准。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | 2026-12-05 |
| 阶段 | Phase 7：版本治理与 governance contract consumer 已合并并完成 runtime closeout |
| 状态 | PR #1 已合入 `main` 且 main quality CI 曾通过；runtime link 已改为锚定主 `main` 工作树；feature 开发已移到独立 worktree；CR-0001/D-0011 已随 PR #2 批准并合入 main；main CI 通过；主 main 工作树已 fast-forward，runtime 正在消费已审核版本 |
| 当前分支/远端 | `main` 本地/远端已到 PR #2 merge commit `b0d8ce982eb90b5e97b4b68c9cbf1429c4093e50`；`feat/versioning-governance` 本地/远端分支已删除，原 worktree 改为本状态更新分支 |
| 允许修改范围 | 状态、决策、CR、版本治理、CI tag 检查、contract consumer helper/references/templates/tests、安装源 fail-closed 防护；不改变许可证、归档边界或 AGENTS 约束区 |
| 下一门 | 审核并合并本 post-merge 状态更新；之后无治理实施阻塞项 |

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

## 远端配置事实

| 项目 | 已核验事实 | 时间 | 证据/限制 |
|---|---|---|---|
| main 初始提交 | `eb1cc901ac09b7946c1c4ddc23e3eea0c14792a7` 曾推送到 `origin/main` | 2026-12-03 | `git ls-remote origin refs/heads/main` 曾返回同一 commit；现已被 merge commit 前进 |
| PR #1 | 已通过 GitHub API 合并；merge commit 为 `63450931ca653730a24d5ab84dc2779375dfa745` | 2026-12-03 | API 返回 `merged=true`；本地 `main` 曾 fast-forward 到同一 commit |
| PR #2 | 已通过 GitHub API 合并；merge commit 为 `b0d8ce982eb90b5e97b4b68c9cbf1429c4093e50` | 2026-12-05 | API 返回 `merged=true`；合并前 quality 成功且 mergeable_state 为 clean |
| main 保护 | 要求 PR；`required_approving_review_count=0`；dismiss stale reviews；enforce admins；禁止 force push/delete；要求 conversation resolution；required check 为 `quality` 且 strict | 2026-12-03 | GitHub API GET `/branches/main/protection` 返回 200；token 未输出 |
| main CI | quality run `47026897693` 在 merge commit `63450931ca653730a24d5ab84dc2779375dfa745` 上成功 | 2026-12-03 | GitHub Actions API 返回 `status=completed`、`conclusion=success` |

## 验证快照

| 时间 | 命令/检查 | 结果 | 限制 |
|---|---|---|---|
| 2026-12-03 | PR #1 quality run `47026649056` | 通过 | 适用于 PR head `2f4f7db966a8a437d233dee826f8bbca9a4a663e` |
| 2026-12-03 | main quality run `47026897693` | 通过 | 适用于 merge commit `63450931ca653730a24d5ab84dc2779375dfa745` |
| 2026-12-03 | `install.ps1` 真实安装与二次运行 | 通过；四个目标均创建 junction，二次运行为 `already linked` | 当时安装语义仍指向开发工作区；该历史观察已被 2026-12-05 runtime 纠正取代 |
| 2026-12-03 | Devin 真实 skill 调用 | 通过：available skills 出现并成功调用 `ai-project-discovery` | 只证明当次 Devin agent 真实加载/调用；不代表其他宿主 runtime 已启动验证 |
| 2026-12-05 | worktree/runtime 重组 | 通过：主工作树 checkout `main`；feature 在独立 worktree；四个 runtime junction 重指主 `main` 工作树；obsolete detached worktree clean 后移除 | 这是当次现场观察；runtime 当前状态以后仍需现场查询，不写绝对路径 |
| 2026-12-05 | `uv run python tools/verify.py` | 通过 | 覆盖必需文件、Python 编译、Markdown 链接、secrets、skill contract、模板、许可证、归档、authority registry、workflow、uv lock、版本、bash/PowerShell 语法 |
| 2026-12-05 | `uv run python -m unittest discover -s tests -v` | 通过：57 tests | 覆盖 agency 工具、commit message、安装 smoke、非 main 安装源 fail-closed、skill contract、模板、governance consumer fixture、版本/tag/pyproject 一致性 |
| 2026-12-05 | real companion smoke：`init-facts`、`evaluate`、`init-coverage`、`validate-coverage`、`render-coverage` | 通过：contract 1.3.0、13 个 predicates、14 个 items、coverage validator 通过、Markdown 渲染成功 | 使用本机当前 `agents-md-authoring` runtime 只读调用；不代表目标项目已完成证据审核；canonical hash 为 `d5ebfaba5d352e7f078c0b2532fed55323cf47b3a7f21aed93a16ad959e622d2` |
| 2026-12-05 | 非 main checkout 默认安装防护手工复现 | 通过：feature checkout 上 `bash install.sh` 未触碰默认 runtime，exit 1 并提示必须从 main 安装 | 同一行为已由 bash 与 PowerShell 自动化测试覆盖；手工复现只验证 bash 路径 |
| 2026-12-05 | PR #2 quality runs | 通过：push run `47501073389` 与 pull_request run `47501076533` 均在 head `63047ab9bc0db44352893b183e6c92bc9f18957c` 上成功 | 首次 run 曾因跨平台 PowerShell git 探测失败；已由 `63047ab` 修复并重新通过 |
| 2026-12-05 | main post-merge quality run `47501690386` | 通过 | 适用于 merge commit `b0d8ce982eb90b5e97b4b68c9cbf1429c4093e50` |
| 2026-12-05 | post-merge runtime closeout | 通过：主 main 工作树 fast-forward 到 merge commit；四个 runtime junction 仍指向主 main 工作树；consumer helper 存在且 `locate` 成功 | 只证明当次本机 runtime 状态；之后仍需现场查询 |

## 版本与 consumer 治理现状

`main` 已建立版本治理：根 `VERSION` 为当前开发目标版本权威，`pyproject.toml` version 镜像它，`docs/VERSIONING.md` 定义 SemVer/tag/release 授权边界，`CHANGELOG.md` 记录变更，`tools/check_version.py` 和 CI/verify 做机器检查。

`main` 也已建立 governance contract consumer：`skill/ai-project-discovery/scripts/governance_contract.py` 动态定位 `agents-md-authoring/governance-contract.json`、生成 facts/coverage 骨架、调用 reference evaluator/validator、渲染 Markdown；静态 `GOVERNANCE_COVERAGE.template.md` 已删除。CR-0001/D-0011 已批准并随 PR #2 合入。

## 未决事项

1. 远端 `feat/skill-foundation` 分支尚未删除；分支删除需要用户当次明确授权。
2. Codex、Claude、`.agents` runtime 未实际启动验证；目前只验证安装结构、链接和文件内容。
3. 旧 `project-discovery` 用户级原目录按要求保留；是否在未来禁用/改名/移除需要另行决策。
4. 其他 ai- 系列技能的 runtime 安装源是否逐一整改，不属于本 CR 范围；如需处理应分别决策。

## 不适用项

| 项 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| 产品 UI 三阶段（粗图/高保真/Demo） | 不适用 | 本仓库是 skill/agent 工具，无产品 UI | 若未来增加用户界面 |
| 数据库/迁移 | 不适用 | 无持久化服务 | 若未来增加服务端状态 |
| 后端联调 | 不适用 | 无后端服务 | 若未来增加远端服务 |
