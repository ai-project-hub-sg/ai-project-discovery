# PROJECT_STATUS

本文件是阶段、验证快照、远端配置事实和未决事项的唯一权威位置。`AGENTS.md` 不维护这些易变状态。本快照是时间点记录；最新 PR/CI 状态仍以 GitHub 远端为准。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | 2026-12-25 |
| 阶段 | CR-0002 contract v2 consumer 与 CR-0003 多分支治理能力已随 PR #7 合入 main；当前进行 post-merge 状态 reconciliation |
| 状态 | PR #6 与 PR #7 均已合入；main 为 `c27ba88`，`quality` check 现场查询为 success；上游 issue #4 已按完成信号关闭，issue #5 保留到本状态 reconciliation 合入后关闭 |
| 当前分支/远端 | `main` 与 `origin/main` 对齐于 `c27ba88`；feature 分支、PR 与 CI 最新事实仍以 git/GitHub 现场查询为准 |
| 允许修改范围 | post-merge 状态 reconciliation：只修正本文件中已过期的阶段、队列、远端事实、验证快照和未决事项；不改变治理语义、许可证、归档边界、版本号、约束区或 skill 行为 |
| 下一门 | 本状态 reconciliation 合入 main 后关闭 issue #5；author-drift-guard 集成评估按 D-0018 后续独立决策 |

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
- 用户裁决本轮推进方式：拆成两个顺序 PR；CR-0002 验收口径先采用 PR validation record + CI fixture tests；多分支治理能力属于本项目，下游显式 opt-in 后可获得，本仓需补 artifact 并真正 covered。
- 用户随后授权执行两阶段交付：merge PR-A、更新 main、同步/处理冲突后 push PR-B，并完成 PR-B 的 CI/merge 流程；两笔 commit 均不加入 AI 署名。


## 集成队列

本小节是 v1 多分支治理 integration queue 的嵌入实现；实时 PR/CI 状态仍以 GitHub 现场查询为准。规则文本权威见 [BRANCHING](BRANCHING.md)，active 分支写入边界见 `docs/branch-ownership.json`。

| 顺序 | 分支 | 范围 | 当前状态 | 下一动作 |
|---|---|---|---|---|
| 1 | `feat/identity-governance` | 仓内身份治理整改：约束区 strict device-local 身份机制、JSONL roster、`governance/` 数据分层、GIT_GOVERNANCE/D-0014/D-0017/D-0019/verify | 已随 PR #6 合入 main；merge commit `4ed959a`；main quality run `51599304333` success | 已完成；无需后续动作 |
| 2 | `feat/contract-v2-consumer` | CR-0002 contract v2 consumer + CR-0003 可选多分支治理能力 | 已随 PR #7 合入 main；merge commit `c27ba88`；main `quality` check success | 已完成；分支清理需另行授权 |

## 远端配置事实

| 项目 | 已核验事实 | 时间 | 证据/限制 |
|---|---|---|---|
| main 初始提交 | `eb1cc901ac09b7946c1c4ddc23e3eea0c14792a7` 曾推送到 `origin/main` | 2026-12-03 | `git ls-remote origin refs/heads/main` 曾返回同一 commit；现已被 merge commit 前进 |
| PR #1 | 已通过 GitHub API 合并；merge commit 为 `63450931ca653730a24d5ab84dc2779375dfa745` | 2026-12-03 | API 返回 `merged=true`；本地 `main` 曾 fast-forward 到同一 commit |
| PR #2 | 已通过 GitHub API 合并；merge commit 为 `b0d8ce982eb90b5e97b4b68c9cbf1429c4093e50` | 2026-12-05 | API 返回 `merged=true`；合并前 quality 成功且 mergeable_state 为 clean |
| PR #3 | 已通过 GitHub 合并；merge commit 为 `a1678c2853c79e50823ba166ebdb3318e29c72a3` | 2026-12-05 | commit 记录 PR #3 quality success 与 clean mergeable；2026-12-22 `git ls-remote origin refs/heads/main` 返回同一 commit |
| PR #6 | 已通过 GitHub API 合并；merge commit 为 `4ed959a3ffba0cc968e2d2d967f5b4d99b50d6e6` | 2026-12-24 | API 返回 `merged=true`；PR head `fe5bd7516896d8277b93ae112882fb450e9c63fd`；合并前两个 quality check 均 success 且 mergeable_state 为 clean |
| PR #7 | 已通过 GitHub API 合并；merge commit 为 `c27ba8832f629b0120089c7ebf6eee0e9ae894bb` | 2026-12-24 | API/PR 现场记录为 merged；PR head `94d40f2e662f505fc07bf1d0e4d94d9a83b3bdea`；consumer v2 与并行治理能力进入 main |
| main 保护 | 要求 PR；`required_approving_review_count=0`；dismiss stale reviews；enforce admins；禁止 force push/delete；要求 conversation resolution；required check 为 `quality` 且 strict | 2026-12-03 | GitHub API GET `/branches/main/protection` 返回 200；token 未输出 |
| main CI | quality run `47026897693` 在 merge commit `63450931ca653730a24d5ab84dc2779375dfa745` 上成功 | 2026-12-03 | GitHub Actions API 返回 `status=completed`、`conclusion=success` |
| main CI after PR #6 | quality run `51599304333` 在 merge commit `4ed959a3ffba0cc968e2d2d967f5b4d99b50d6e6` 上成功 | 2026-12-24 | GitHub Actions API 返回 `status=completed`、`conclusion=success` |
| main CI after PR #7 | `quality` check 在 merge commit `c27ba8832f629b0120089c7ebf6eee0e9ae894bb` 上成功 | 2026-12-25 | GitHub check-runs 现场查询返回 `status=completed`、`conclusion=success` |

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
| 2026-12-14 | `uv run python tools/verify.py`（feature worktree `ai-project-discovery-wt-contract-v2`） | 通过 | CR-0002 分支未合并状态；覆盖全部既有检查项 |
| 2026-12-14 | `uv run python -m unittest discover -s tests`（feature worktree） | 通过：87 tests | 含新增 `test_governance_contract_v2.py` 30 tests；v1 回归 9 tests 语义未变 |
| 2026-12-14 | `selftest-v2` 对真实 draft artifact（`contract-draft/v2/core.json` 2.0.0） | 通过：43/43 向量（tri_state 15、completion 12、compat 7、mapping 5、hash 4） | slug/normativity 向量归 producer 侧 validate_core；contract sha256 `03065155…` |
| 2026-12-15 | 双栈 dogfooding：本仓 v1/v2 coverage + agents-md-authoring v2 coverage | 终态：apd v1 incomplete（branch.parallel-governance missing）；apd v2 core complete / profile incomplete（仅 identity-drift-enforcement missing——layer-3 机制缺口，非项目侧）；ama v2 core complete / profile incomplete（3 missing 未动） | 三项 project-side 义务修复经人工裁决实施（D-0014 等）；enforcement 缺口经人工 conformance 审核确认并纠偏——coverage 终态已经人工审核；证据包见 worktree `tmp/v2-evidence/`（gitignored） |
| 2026-12-22 | `uv run python tools/verify.py`（拆分前收尾工作区） | 通过 | 含新增 branch ownership registry schema 检查；仍属未提交工作区验证 |
| 2026-12-22 | `uv run python -m unittest discover -s tests` | 通过：94 tests | 含新增 branch governance/template/guard regex 测试；CI 尚未运行 |
| 2026-12-22 | `selftest-v2` 对 pinned upstream draft artifact | 通过：43/43 | core sha256 `d6430e85…`；fixture 与 upstream test-vectors 字节一致，详见 `docs/changes/CR-0002-validation.md` |
| 2026-12-22 | v1/v2 coverage validate + render | 通过：apd v1 complete；apd v2 core complete / profile incomplete（仅 identity-drift-enforcement missing）；ama v2 core complete / profile incomplete | raw evidence 在 gitignored `tmp/v2-evidence/`；可审核记录为 `docs/changes/CR-0002-validation.md` |
| 2026-12-22 | `git diff --check` / `git diff --cached --check` | 通过 | 只检查当前未提交工作区 whitespace/error，不代表 PR diff 已通过 CI |
| 2026-12-24 | `uv run python tools/verify.py` + `uv run python -m unittest discover -s tests -v` | 通过：94 tests | 2026-12-24 复核运行；仍属未提交工作区验证，CI 尚未运行 |
| 2026-12-24 | `selftest-v2`、v1/v2 coverage validate + render、`git diff --check` | 通过：43/43；apd v1 complete；apd v2 core complete / profile incomplete（仅 identity-drift-enforcement missing）；ama v2 core complete / profile incomplete（仅 identity-drift-enforcement missing）；diff check 通过 | upstream pin 已重枚举为 `fe6d61f` / profile `1.0.1`；apd missing 性质为尚未部署/启用 conforming implementation，ama missing 性质为 D-0047 人工桥不满足 §6 conformance |
| 2026-12-24 | PR-B rebase 后 `uv run python tools/verify.py` + `uv run python -m unittest discover -s tests -v` | 通过：94 tests | 适用于 rebase 到 PR #6 merge commit `4ed959a` 后的 PR-B 本地快照；精确 commit hash 与 CI 为外部事实 |
| 2026-12-25 | activation 后 active artifact 复核：`locate --protocol-major 2`、`selftest-v2`、v2 coverage validate | 通过：active v2 `draft=false`；selftest 43/43；apd/ama v2 coverage 结构校验与 completion 重算通过 | 使用上游 active 位置 artifact；core sha256 保持 `d6430e85…`；profile 仍因 `identity-drift-enforcement` missing 而 incomplete |

## 版本与 consumer 治理现状

`main` 已建立版本治理：根 `VERSION` 为当前开发目标版本权威，`pyproject.toml` version 镜像它，`docs/VERSIONING.md` 定义 SemVer/tag/release 授权边界，`CHANGELOG.md` 记录变更，`tools/check_version.py` 和 CI/verify 做机器检查。

`main` 也已建立 governance contract consumer：`skill/ai-project-discovery/scripts/governance_contract.py` 动态定位 `agents-md-authoring/governance-contract.json`、生成 facts/coverage 骨架、调用 reference evaluator/validator、渲染 Markdown；静态 `GOVERNANCE_COVERAGE.template.md` 已删除。CR-0001/D-0011 已批准并随 PR #2 合入。

## 未决事项

0. post-merge reconciliation：issue #5 暂保持 open，待本状态整理合入 main 后关闭；author-drift-guard 集成评估按 D-0018 后续独立 PR/决策处理，不把 `identity-drift-enforcement` 纸面改成 covered。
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
