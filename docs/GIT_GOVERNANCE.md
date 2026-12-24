# Git 治理

本文件是作者身份、AI 署名、push/merge 权限、远端传输、分支保护和远端操作边界的权威文档。

## 作者身份政策

| 场景 | 允许身份 | 处理方式 |
|---|---|---|
| 本地普通提交 | repo-local git config 生效取值（机制 2026-12-14 用户裁决；取值不复制于本文，以 `git config` 现场查询为准） | 提交前检查 author 与生效身份一致 |
| GitHub PR merge commit | author 取值按 authority-registry 的 `identity-roster` 条目解析（roster 位置与取值均不复制于本文）；committer `GitHub <noreply@github.com>` | 仅限用户明确批准的 GitHub PR merge commit；不代表本地普通提交身份 |
| 其他身份 | 无默认允许 | 暂停并询问用户 |

用户要求“与其他 ai- 系列技能一样的 git 设置”。结合既有同组织仓库，本仓库解释为：GitHub 组织/账号侧使用 `ai-project-hub-sg`，SSH host alias 为 `github-ai`，本地提交作者身份以 repo-local git config 生效取值为准（取值权威为 git config 本身，本文不复制）。

本仓库身份机制：repo-local config（仓库级 `.git/config` 写入 `user.name`/`user.email`），2026-12-14 用户裁决授权写入，同时覆盖抹除一处既有未授权取值（处置留痕：数量为一，细节按防回泄规则不入库）。「不修改 git config」是 agent 运行环境通用约束（防止未经批准擅改机器状态），不是本仓库治理依据；本仓库写入 repo-local config 已经用户明确授权，与该约束不冲突。不得修改全局 git config。

`git -c user.name=... -c user.email=...` 逐提交显式传入仅作为 repo-local 尚未写入环境的过渡操作，不是本仓库默认形态。

strict device-local 行为红线：本机创作提交的 author 应等于 repo-local git config 生效取值，并与本机推送历史身份保持一致；roster 只是项目级合法性认可，不构成在本机使用的许可，也不构成设备绑定或作者认证。任何不一致都暂停并询问；有意变更经确认留痕后可形成新的基线。该红线当前属于 agent/流程层窄化：apd 尚未安装 author-drift-guard hook/payload，机器层不声称已强制 strict device-local。

### 漂移确认事件记录（事先声明）

若发生身份漂移确认事件（push 前检查命中名单外作者、或与上次推送作者不一致需人为确认），确认结果必须记录到本文件**变更日志**表，格式：

| 字段 | 要求 |
|---|---|
| 日期 | 确认发生日期 |
| 变化 | `漂移确认：<处置>` ——处置用词闭集：`放行并留痕` / `加入 roster 后放行` / `统一改写后重推` / `本次不推` |
| 原因/证据 | 确认理由与触发场景（哪个 push、什么命中） |

防回泄约束：被抹除/拒绝的身份细节**不写入**任何入库内容——表中只写检出数量与处置结果；仅当处置为「加入 roster 后放行」时，该身份才可写入 roster 本身。事件未发生不代表义务豁免：本声明的存在即义务履行（事先义务）。

### allowed roster（允许身份名单）单一权威位置与格式规格

- 单一权威位置：以 authority-registry 的 `identity-roster` 条目登记为准；本文不复制该具体路径。任何文档（含本文件）不复制 roster 条目取值；引用以登记位置的现场内容为准。任何 agent 中介或未来机器执法机制必须解析该登记位置；该指针本身不证明执法机制已满足 profile conformance。
- mutation_policy（与文件 `_meta` 原文一致）：增删须用户当次确认，并记录于 docs/GIT_GOVERNANCE.md 变更日志
- 格式规格 v1：
  - 首行必须是 `_meta` 记录：`format` 值为 `identity-roster`、`version` 值为 `1`、`authority`、`mutation_policy` 四键闭集，不得有未知键。
  - 数据行字段闭集：`name`（必填）、`email`（必填）、`context`（可选）、`added`（可选）；未知字段为格式违规；数据行不得含 `_meta` 键；`name`+`email` 对不得重复。
  - 每行一条合法 JSON（JSONL）；除文件末尾换行外不得有空行。
- schema 变更纪律：元字段或数据字段集的任何变更必须同次完成三件事——`_meta.version` 递增、本文件变更日志记录、`tools/verify.py` 校验同步。
- 机器校验：`tools/verify.py` 的 `check_identity_roster` 在每次 verify 时强制格式合规。

## AI 署名政策

合法枚举必须原样使用，供 hook/脚本解析：

- `允许保留署名推送`
- `push 前必须剥离署名`
- `每次单独询问`

约定：`每次单独询问`

未获用户当次明确同意，不在 commit message 中加入 `Co-Authored-By`、`Generated with`、AI 工具链接、bot 邮箱或表情署名。

## 分支与合并

- 默认分支：`main`。
- 政策：禁止直接 push `main`；功能开发使用短期分支。
- 首个纯 docs 初始提交是建立主干的例外，由用户本轮明确授权直接推送；推送后应立即配置 main 保护。
- 开发分支建议：`feat/skill-foundation`。
- 合并方式：用户审核后通过 PR 与 CI 合入；PR #1 已按用户当次批准使用 GitHub merge commit。后续 merge/squash/rebase 细节仍需在对应 PR 时按用户授权执行。
- 分支删除、强推、历史改写、release/tag 都需当次明确授权。
- 本项目 runtime link 锚定唯一主 `main` 工作树；主工作树保持 checkout `main` 并在远端 merge 后及时 fast-forward。feature/fix 开发使用独立 worktree。若需要固定版本，使用 copy 安装并手动管理更新/回滚；不得用 detached/frozen worktree 加 link 模拟 copy。默认安装脚本在非 main checkout 上必须 fail closed；只有显式测试/例外环境变量或自定义 target root 才可绕过。

## push / merge / 发布授权边界

以下操作不随“完成任务”自动授权，必须按当次明确授权执行：

- `git push`
- 创建或合并 PR
- 改写历史、强推
- 删除分支
- 创建 release/tag
- 修改远端仓库设置、分支保护、secrets

本轮用户已明确授权并执行的范围：纯 docs main 初始提交并推送、配置 main 保护、开开发分支完成开发并推送到远端、创建 PR #1、在用户审核批准后合并 PR #1。后续 push、PR、分支删除、release/tag 或远端设置变化仍需当次明确授权。

## 远端传输与凭据边界

| 操作类型 | 默认方式 | 凭据边界 | 说明 |
|---|---|---|---|
| Git clone/fetch/pull/push | SSH | SSH key/agent | 使用 `git@github-ai:ai-project-hub-sg/ai-project-discovery.git`；已核验 `github-ai` 的高层 HostName 为 `github.com` |
| HTTP(S) Git remote | 无默认允许 | credential helper/平台凭据 | SSH 不可用时必须暂停询问；只有用户明确批准后才能作为本仓库例外，并记录范围/原因 |
| GitHub PR/API/分支保护操作 | HTTPS API | Windows Credential Manager `github-ai` | 用户本轮明确授权；token 只在进程内存中使用，不输出、不写入 remote URL、不提交 |
| GitHub Actions checkout fetch | CI-only HTTP(S) 例外 | GitHub 平台 token | 用户要求经 CI/PR 流程，并按 ai- 系列仓库设置实施；仅限 GitHub-hosted runner 内只读 checkout，不授权本地 HTTP(S) Git push/pull |

禁止把 token、密码或敏感 userinfo 写入 remote URL，例如 `https://<token>@github.com/...`。不得在日志、文档、截图或 commit message 中输出 token。

## 远端配置核对

| 项目 | 政策 | 状态/证据 | 更新时间 |
|---|---|---|---|
| 远端仓库 | `git@github-ai:ai-project-hub-sg/ai-project-discovery.git` | 本地 `origin` 已配置为该 SSH URL；main 已到 PR #1 merge commit `63450931ca653730a24d5ab84dc2779375dfa745` | 2026-12-03 |
| 默认分支保护 | 禁止直接 push main，要求 PR 与检查 | GitHub API 已核验：要求 PR、enforce admins、禁止 force push/delete、要求 conversation resolution；approving review count 保持 0 | 2026-12-03 |
| required checks | 至少 quality workflow | GitHub API 已核验 required check `quality`、strict；main merge commit 的 quality run `47026897693` 已成功 | 2026-12-03 |
| HTTP(S) Git remote 例外 | 无默认允许 | 本地无 HTTP(S) remote；HTTPS API 仅用于 PR/保护/merge | 2026-12-03 |

## 变更日志

| 日期 | 变化 | 原因/证据 |
|---|---|---|
| 2026-12-03 | 初始记录 | 用户要求按 PROJECT_PLAN 启动实现，并补充 git/凭据边界 |
| 2026-12-03 | 配置 SSH origin、推送纯 docs main、设置 main 保护 | 用户明确授权先提交纯 docs main、设置保护并开分支开发；GitHub API 已核验保护规则 |
| 2026-12-03 | 合并 PR #1 并记录 merge commit 身份 | 用户审核后明确批准“执行吧”；GitHub API 返回 merged=true，main quality CI 成功 |
| 2026-12-05 | 确立 runtime link 锚定主 main 工作树与安装脚本 fail-closed 政策 | 用户明确选择“link到main”；D-0012 |
| 2026-12-14 | 身份机制迁移为 repo-local config；约束区身份取值去除（去值）；覆盖抹除一处 repo-local 未授权取值 | 用户裁决 J3 修复方向并选择机制迁移选项（选项 2）；contract v2 pilot profile dogfooding 发现约束区结构违规后的修复；防回泄规则下未授权取值细节不入库 |
| 2026-12-14 | 新增漂移确认事件记录事先声明（位置=本表，格式见作者身份政策节） | 用户裁决 Q2 选项 B；contract v2 pilot profile `drift-confirmation-recording` 义务（事先义务）履行 |
| 2026-12-15 | 确立 allowed roster 单一权威位置 `governance/identity-roster.jsonl`（格式 v1）及 schema 变更纪律；身份表平台 merge 行改为引用；`authority-registry.json` 同迁 `governance/` | 用户裁决 Q1 修复方向并批准实施方案；contract v2 pilot profile `allowed-roster-governance` 义务履行；机器可读 layer-4 治理数据与散文文档分层 |
| 2026-12-24 | roster 位置改为经 authority-registry 的 `identity-roster` 条目间接解析；约束区与本文件规范节不再复制具体路径 | 用户裁决“只做零路径”；D-0017；`authority-registry.json` 保持 `governance/` 位置不迁回 `docs/` |
| 2026-12-24 | 约束区身份行改为 strict device-local 表述：取值零硬编码、roster 不构成本机使用许可、baseline 不一致暂停；明确当前为 agent/流程层窄化，不冒充机器强制 | 用户在多源头冲突盘点后选择 strict device-local；D-0019；对齐 author-drift-guard consumer-adoption 指南与 upstream CR-0039 方向 |
