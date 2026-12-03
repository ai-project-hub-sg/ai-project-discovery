# PROJECT_STATUS

本文件是阶段、验证快照、远端配置事实和未决事项的唯一权威位置。`AGENTS.md` 不维护这些易变状态。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | 2026-12-03 |
| 阶段 | Phase 1：纯文档 main 基线 |
| 状态 | 初始提交准备完成；远端分支保护尚未核验 |
| 当前分支/远端 | 本地仓库尚未初始化；目标远端仓库存在且为空（`git ls-remote` 无 refs，退出码 0） |
| 允许修改范围 | 纯文档、许可证、仓库级 `.gitignore`/`.gitattributes`；不包含 skill 实现代码 |
| 下一门 | 用户授权后的纯 docs main 提交/推送与 main 保护配置核验 |

## 用户已批准/补充的实施输入

- 接受 `ai-project-discovery` 名称和“发现/编排层 + `agents-md-authoring` 治理层”边界。
- `agency-agents` 保留为可选补强，不作为核心依赖。
- 开源许可证为 LGPL-2.1-only：允许动态库链接使用，固定 2.1，不自动授权未来版本。
- 开发时使用 `uv` 管理虚拟环境，避免干扰真实生成环境 Python 依赖。
- Git push 使用 SSH；PR/main 分支保护设置使用 HTTPS API；Windows Credential Manager 中的 `github-ai` 凭据可用于该类授权 API 操作。
- 旧 `project-discovery` 要归档进本仓库；在 agent 规则中强调它已归档，除回溯外无需阅读，但不要删除原目录。

## 验证快照

| 时间 | 命令/检查 | 结果 | 限制 |
|---|---|---|---|
| 2026-12-03 | `uv --version` | 通过：uv 0.13.6 | 只证明本机有 uv，不证明项目环境已创建 |
| 2026-12-03 | `python --version` | 通过：Python 3.14.7 | 只证明系统 Python 存在；开发仍须用 uv 环境 |
| 2026-12-03 | `ssh -G github-ai` | `hostname github.com`、`user git` | 只记录高层配置事实，不读取私钥 |
| 2026-12-03 | `ssh -o BatchMode=yes -T git@github-ai` | GitHub 认证为 `ai-project-hub-sg` | GitHub 无 shell，退出码 1 属预期 |
| 2026-12-03 | `git ls-remote git@github-ai:ai-project-hub-sg/ai-project-discovery.git` | 退出码 0 且无 refs | 表明远端存在且为空；不代表可 push 或保护已配置 |
| 2026-12-03 | `git ls-remote https://github.com/ai-project-hub-sg/ai-project-discovery.git` | 退出码 0 且无 refs | 只用于核验远端存在；不作为 Git transport 例外 |

## 未决事项

1. 纯 docs 初始提交尚未创建、推送或核验。
2. main 分支保护尚未配置或核验。
3. skill 实现、安装脚本、CI、归档和验证尚未开始。

## 不适用项

| 项 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| 产品 UI 三阶段（粗图/高保真/Demo） | 不适用 | 本仓库是 skill/agent 工具，无产品 UI | 若未来增加用户界面 |
| 数据库/迁移 | 不适用 | 无持久化服务 | 若未来增加服务端状态 |
| 后端联调 | 不适用 | 无后端服务 | 若未来增加远端服务 |
