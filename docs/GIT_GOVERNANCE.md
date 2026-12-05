# Git 治理

本文件是作者身份、AI 署名、push/merge 权限、远端传输、分支保护和远端操作边界的权威文档。

## 作者身份政策

| 场景 | 允许身份 | 处理方式 |
|---|---|---|
| 本地普通提交 | `notebook <ai-project-hub@outlook.com>` | 提交前检查 author/committer |
| GitHub PR merge commit | author `ai-project-hub-sg <ai-project-hub@outlook.com>`；committer `GitHub <noreply@github.com>` | 仅限用户明确批准的 GitHub PR merge commit；不代表本地普通提交身份 |
| 其他身份 | 无默认允许 | 暂停并询问用户 |

用户要求“与其他 ai- 系列技能一样的 git 设置”。结合既有同组织仓库，本仓库解释为：GitHub 组织/账号侧使用 `ai-project-hub-sg`，SSH host alias 为 `github-ai`，本地提交作者为 `notebook <ai-project-hub@outlook.com>`。

本仓库不假设全局 git 身份正确。当前运行环境禁止修改 git config，因此提交时显式使用：

```bash
git -c user.name=notebook -c user.email=ai-project-hub@outlook.com commit ...
```

不得修改全局 git config；也不把身份写入仓库本地 config，除非用户另行明确授权且运行环境允许。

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
