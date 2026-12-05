# ai-project-discovery

`ai-project-discovery` 是一个 agent skill 源仓库，用于把“项目事实发现、项目类型判断、阶段审核门、companion 治理协作、可选角色编排和 Review Packet”沉淀为可复用工作流。

本仓库是原 `project-discovery` 技能的优化重写源头；原技能只归档用于回溯，不再作为权威实现。

## 边界

- 本技能负责：发现项目事实、判断项目类型、选择适用审核门、组织需求/架构/验收材料、输出一页以内 Review Packet。
- 根 `AGENTS.md` 结构、稳定/易变分离、Git/commit/身份/远端传输与机器化治理原则由 companion skill `agents-md-authoring` 提供；本技能作为 governance contract consumer 逐项枚举 companion contract，不复制第二套治理真相或硬编码治理清单。
- `agency-agents` 角色工具只作为可选补强；角色/子代理不是流程正确性的前提。
- 本仓库不是产品 UI、后端服务或数据库项目。

## 许可证

本项目采用 **LGPL-2.1-only**。许可证全文见 [LICENSE](LICENSE)；选择证据和“固定 2.1、不自动授权未来版本”的决策记录见 [docs/DECISIONS.md](docs/DECISIONS.md)。

## 文档入口

- 每次任务先读 [AGENTS.md](AGENTS.md) 与 [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md)。
- 项目目标与验收：[docs/PRD.md](docs/PRD.md)
- 架构边界：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 开发环境（uv）：[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- 测试计划：[docs/TEST_PLAN.md](docs/TEST_PLAN.md)
- Git 治理：[docs/GIT_GOVERNANCE.md](docs/GIT_GOVERNANCE.md)
- 版本与发布控制：[docs/VERSIONING.md](docs/VERSIONING.md)、[CHANGELOG.md](CHANGELOG.md)

## 安装与开发

安装脚本只创建 junction/symlink，不复制 skill 文件；默认目标包括 `~/.agents/skills`、Devin、Codex 和 Claude 的技能目录。未经用户明确授权，不要在真实技能库执行安装。本项目自身的 runtime link 政策是锚定主 `main` 工作树；feature 开发使用独立 worktree。若未来需要固定版本，应使用 copy 安装并手动管理更新/回滚。

```powershell
# Windows PowerShell：先审阅脚本，再在用户授权后执行
.\install.ps1
```

```bash
# Git Bash / Linux / macOS：可用 -t 指向临时 target root 做 smoke test
./install.sh -t /tmp/ai-project-discovery-skills
```

开发环境使用 `uv`：

```bash
uv sync
uv run python tools/verify.py
uv run python -m unittest discover -s tests -v
```

## 仓库形态

首个 `main` 提交是纯文档基线；后续实现经开发分支、人工审核、CI 与 PR 合入。仓库当前结构、模块边界和归档规则见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)。
