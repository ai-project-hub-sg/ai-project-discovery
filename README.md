# ai-project-discovery

`ai-project-discovery` 是一个 agent skill 源仓库，用于把“项目事实发现、项目类型判断、阶段审核门、companion 治理协作、可选角色编排和 Review Packet”沉淀为可复用工作流。

本仓库是原 `project-discovery` 技能的优化重写源头；原技能只归档用于回溯，不再作为权威实现。

## 边界

- 本技能负责：发现项目事实、判断项目类型、选择适用审核门、组织需求/架构/验收材料、输出一页以内 Review Packet。
- 根 `AGENTS.md` 结构、稳定/易变分离、Git/commit/身份/远端传输与机器化治理原则由 companion skill `agents-md-authoring` 提供；本技能不复制第二套治理真相。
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

## 当前仓库形态

首个 `main` 提交是纯文档基线，只包含治理、需求、架构、开发和许可证材料；skill 实现在受保护分支上完成后再经审核、CI 与 PR 合入。
