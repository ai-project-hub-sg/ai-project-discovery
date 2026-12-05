# PROJECT_DISCOVERY

## 1. 输入与证据

| 证据 | 路径/来源 | 结论 |
|---|---|---|
| 优化方案 | [PROJECT_PLAN](../PROJECT_PLAN.md) | 用户已审核；以用户补充意见为准实施 |
| 原技能 | 用户本机 Codex 技能库中的旧 `project-discovery` 目录 | 普通目录，非 Git 仓库；只归档，不作为权威实现；仓库文档不记录私有绝对路径 |
| companion skill | `agents-md-authoring`（逻辑名） | 治理层权威来源，包括 AGENTS 结构、Git/commit/身份/远端传输、版本/tag/release 治理、机器化检查原则和 machine-readable governance contract；仓库文档不记录本机绝对路径 |
| 用户补充 1 | 本轮对话 | 名称与边界同意 |
| 用户补充 2 | 本轮对话 | `agency-agents` 保留为可选补强，可选择拉取 prompt |
| 用户补充 3 | 本轮对话 | 许可证是 LGPL-2.1-only，固定 2.1，不自动授权未来版本 |
| 用户补充 4 | 本轮对话 | 开发时用 uv 管理虚拟环境 |
| 用户补充 5 | 本轮对话 | push 用 SSH；PR/main 保护设置用 HTTPS API；Windows Credential Manager `github-ai` 可作 token 来源 |
| 用户补充 6 | 本轮对话 | 用户指出 ai- 系列已有版本管理约束，并要求不仅补齐本仓库，还要避免新项目重复遗漏 |

## 2. 事实 / 推断 / 建议 / 待确认

### 事实（高置信度）

1. 目标目录在开始时只有 `PROJECT_PLAN.md`，不是 Git 仓库。
2. 原 `project-discovery` 目录包含 `SKILL.md`、一个 AGENTS 模板、两份 references、`scripts/agency_agents.py` 和其测试；不属于 Git 仓库。
3. 原技能强调事实优先、不覆盖既有规则、UI 三阶段审核、CR 和 Review Packet，这些内容有保留价值。
4. 原技能把易变状态写入根 AGENTS，和后续 `agents-md-authoring` 的稳定/易变分离原则冲突。
5. 原技能把第三方角色委派写得过硬；跨 agent 运行时能力不可统一假设。
6. 原 `agency_agents.py` 默认 floating upstream，未固定上游 commit，存在复现与供应链风险。
7. 目标远端 `ai-project-hub-sg/ai-project-discovery` 已存在且为空；SSH alias `github-ai` 可认证到 GitHub 账号/组织 `ai-project-hub-sg`。
8. 本机存在 uv 0.13.6 和 Python 3.14.7；项目开发命令仍应通过 uv 环境执行。
9. `agents-md-authoring` 已包含 `VERSIONING.template.md` 与 `check_version.py`；初版 `ai-project-discovery` 仍遗漏版本治理，证明仅写“遵循 companion”不足以防止治理覆盖缺失。
10. `agents-md-authoring` 后续已提供 governance contract、reference evaluator、coverage artifact schema/validator；硬编码治理矩阵无法随 contract MINOR 演进自动扩展。

### 推断（中置信度）

1. 用户所说“LGUNP 2.1 only”经后续澄清，实际意图是 SPDX `LGPL-2.1-only`。
2. “与其他 ai- 系列技能一样的 git 设置”指：组织 remote 使用 `git@github-ai`，本地作者为 `notebook <ai-project-hub@outlook.com>`，commit 使用中文摘要/正文与英文 type。
3. 用户授权本轮执行初始提交、推送 main、配置 main 保护、开开发分支并推送开发成果；PR 创建/合并在用户审核之后，不属于本阶段自动执行范围。

### 建议

1. 新技能采用 companion contract：`ai-project-discovery` 负责发现与编排，`agents-md-authoring` 负责治理层规则和模板。
2. 角色委派以职责为中心；`agency-agents` 工具保留但加 pinned commit / local source / explicit floating flag。
3. 对 skill/agent 工具，用 fixture 项目、安装 smoke test、真实 agent 试用替代 UI 三阶段审核门。
4. 建立 `tools/verify.py` 统一本地验证入口，CI 使用同一入口或分解步骤。
5. 首次建项/工作流改版必须消费 governance contract 并输出逐项枚举的 coverage artifact；对公开、分发、安装、库/CLI/skill 或长期维护项目，版本/tag/release/CHANGELOG 默认不得裁剪。

### 待确认

1. 开发完成后的 PR 创建与合并时机：按用户表述，先由用户审核分支成果，再经 CI/PR 合入 main。
2. 是否把 `project-discovery` 旧目录替换为链接安装后的新 skill；本阶段不执行，等验收后由用户决定。

## 3. 项目类型与审核门裁剪

本项目是 **skill/agent 工具**。默认审核门为：

1. 纯文档 main 基线与远端保护核验。
2. 仓库骨架、自我治理与 uv 开发环境。
3. skill 迁移/重写、模板/references/可选工具加固。
4. 安装脚本、测试和统一验证。
5. fixture 项目生成结果审查、安装 smoke test、真实 agent 试用。
6. 用户审核、CI、PR、合并。

UI 粗图/高保真/可点击 Demo、数据库迁移和后端联调均不适用；理由记录在 [PROJECT_STATUS](PROJECT_STATUS.md)。

## 4. 风险

| 风险 | 影响 | 缓解 |
|---|---|---|
| companion skill 缺失导致目标项目治理生成不完整 | 生成项目可能退回旧式 AGENTS | 新 skill 必须显式报告缺少 companion，不静默用过时 fallback 生成治理文件 |
| agency-agents 上游 floating | 供应链和复现风险 | pinned commit、显式 `--allow-floating-upstream`、安装记录来源/commit |
| 跨 agent 运行时角色能力不一致 | 角色编排不可用或误报 | 以职责为中心；磁盘检查不等同运行时可调用 |
| 许可证元数据不一致 | 开源分发合规风险 | LICENSE、README、DECISIONS 和未来 package metadata 保持一致 |
| 纯文档 main 与后续实现失步 | 主分支文档过期 | 分支开发同步更新 PROJECT_STATUS/ARCHITECTURE/DEVELOPMENT |
| 治理交接过于笼统或硬编码 | 新项目重复遗漏版本、CI、secrets 等治理项，且 contract 新增项无法自动覆盖 | consumer 逐项枚举 contract items；missing/not applicable/unknown/waived 必须显式进入 coverage artifact 与 Review Packet |
