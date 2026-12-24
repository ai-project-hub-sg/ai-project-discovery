---
name: ai-project-discovery
description: 根据 README、Git、代码和用户目标发现项目事实，判断项目类型并配置合适的阶段审核门；与 agents-md-authoring companion 协作生成或重构 AGENTS 与治理文档。用于新项目初始化、工作流改版或显式项目治理调整；普通修复、代码审查和已批准阶段的实现不需要重新建项。
---

# AI Project Discovery

目标是把可复用的项目发现方法变成当前项目可执行、可续接、可审核的工作规则。本 skill 负责**发现与编排层**：事实证据、项目类型、审核门、角色/委派编排、Review Packet。治理层（根 `AGENTS.md` 结构、稳定/易变分离、Git/commit/身份/远端传输、约束区 mutation、机器检查原则）由 companion skill `agents-md-authoring` 负责。

旧版 `project-discovery` 已归档，除追溯旧行为来源外无需阅读；不要把归档文本当作本 skill 的权威行为依据。

## 何时使用

使用本 skill：

- 新项目初始化，需要先发现事实再建立工作规则。
- 用户显式要求调整项目工作流、审核门、文档治理或 AGENTS 生成方式。
- 既有项目需要把散落的规则迁移为稳定/易变分离的文档体系。

不使用本 skill：

- 普通 bug fix、局部重构、代码审查、已批准阶段的实现。
- 用户只要求解释现有代码，不要求改变工作规则。
- 只需要编写或审计 AGENTS 而不需要项目发现/审核编排；此时直接使用 `agents-md-authoring`。

## 不可违反的边界

1. 先读项目事实，再写规则；不得凭空编造技术栈、批准状态、CI 状态、远端配置、运行时角色或验证结果。
2. 不能因为 skill 被调用就覆盖已有 `AGENTS.md`、`AGENTS.override.md` 或项目既有规则。
3. 新空项目没有 Git/README 是事实，不是必须立即 `git init`、联网克隆或编造技术栈的理由。
4. 不读取、复制或记录 `.env`、token、私钥、凭据值或本机敏感路径。
5. 不自动 git init、commit、push、创建远端、安装 hooks、安装到真实技能库或删除旧技能；这些均需用户明确授权。
6. 文件存在、自评通过、用户沉默、超时或“看起来合理”都不是批准。
7. 只要涉及创建/重构根 `AGENTS.md` 和治理文档，就必须遵循 `agents-md-authoring`；缺少该 companion skill 时可继续只读发现，但不得用过时 fallback 静默生成治理文件，应报告缺失并等待用户选择。
8. 本 skill 不复制 `agents-md-authoring` 的治理模板或规则全文；只引用 companion contract，避免形成第二套治理真相。

## 标准流程

### 1. 判定任务类型

先判断任务是：

- 首次建项；
- 工作流改版；
- 沿既有批准阶段继续；
- 单次维护/审计。

只有前两者默认需要完整发现。沿既有阶段继续时，先读项目的状态和决策文档，不回退到发现。单次维护只更新有证据变化的相关规则。

### 2. 项目事实发现

按 [discovery-method](references/discovery-method.md) 执行：

- 读取 README、docs、CONTRIBUTING、SECURITY、设计、API、部署说明。
- 检查 Git 状态/历史/分支、顶层目录、入口、语言、锁文件、配置、迁移、测试、CI、容器、格式化/静态检查和相邻代码风格。
- 从用户信息提取目标、用户、场景、必须做/不做、平台、时间预算、部署、性能、安全和人工审核偏好。
- 把重要判断写为“事实 / 推断 / 建议 / 待确认”，附证据路径和置信度。

### 3. 判定项目类型与审核门

按 [project-type-gates](references/project-type-gates.md) 判断项目类型：产品 UI、CLI/library、后端服务、skill/agent 工具、文档仓库或混合。选择对应验收门；任何“不适用”必须写明理由和何时重新启用，不得静默跳过用户指定审核门。

### 4. 生成或重构项目文档

首次建项默认产物：

| 文件 | 模板 | 需要回答的问题 |
|---|---|---|
| `docs/PROJECT_DISCOVERY.md` | [PROJECT_DISCOVERY.template](assets/PROJECT_DISCOVERY.template.md) | 事实、证据、技术/数据库判断、复杂度、风险和未决项 |
| `docs/PROJECT_STATUS.md` | [PROJECT_STATUS.template](assets/PROJECT_STATUS.template.md) | 阶段、验证快照、批准状态、未决事项 |
| `docs/DECISIONS.md` | [DECISIONS.template](assets/DECISIONS.template.md) | 决策、批准证据、替代方案 |
| `docs/STAGE_GATES.md` | [STAGE_GATES.template](assets/STAGE_GATES.template.md) | 项目类型对应审核门、裁剪理由、进入条件 |
| `docs/GOVERNANCE_COVERAGE.json` | `scripts/governance_contract.py init-coverage` 动态生成 | machine-readable companion 治理覆盖 artifact、逐项证据、裁剪/豁免状态（首次建项/工作流改版） |
| `docs/GOVERNANCE_COVERAGE.md` | `scripts/governance_contract.py render-coverage` 动态渲染 | 面向人工审核的治理覆盖摘要；不得手工维护成第二份清单 |
| `docs/WIREFRAMES.md` | [WIREFRAMES.template](assets/WIREFRAMES.template.md) | 产品 UI 低保真页面/跳转/状态索引（条件适用） |
| `docs/DESIGN_SPEC.md` | [DESIGN_SPEC.template](assets/DESIGN_SPEC.template.md) | 产品 UI 高保真视觉规格（条件适用） |
| `docs/PRODUCT_BASELINE.md` | [PRODUCT_BASELINE.template](assets/PRODUCT_BASELINE.template.md) | 可点击 Demo 与产品基线（条件适用） |
| `docs/REVIEW_GUIDE.md` | [REVIEW_GUIDE.template](assets/REVIEW_GUIDE.template.md) | 面向人工审核者的可理解说明 |
| `docs/changes/CR-<id>.md` | [CR.template](assets/CR.template.md) | 已批准基线的实质变化 |
| `docs/BRANCHING.md` | [BRANCHING.template](assets/BRANCHING.template.md) | 多分支并行治理政策（仅在显式 opt-in 时生成） |
| `docs/branch-ownership.json` | [branch-ownership.template](assets/branch-ownership.template.json) | active 分支写入 ownership registry（仅在显式 opt-in 时生成） |

这些模板只覆盖发现/编排层。根 `AGENTS.md`、Git 治理、commit 规范、信息权威 registry 和通用机器检查模板由 `agents-md-authoring` 提供或审计；不要从本 skill 复制第二套。多分支并行治理是本 skill 提供的可选编排能力：发现并行风险后必须按 [parallel-development-governance](references/parallel-development-governance.md) 询问用户 opt-in，不得默认启用，也不得把它伪装成 companion core/profile obligation。

### 5. 治理契约 consumer 核对（首次建项/工作流改版强制）

治理生成完成前，必须按 [companion-skills](references/companion-skills.md) 的 consumer 流程消费 `agents-md-authoring` 的治理契约 artifact（v1 `governance-contract.json` 或 v2 protocol `core.json`），逐项枚举当前 contract items / obligations。consumer 支持 MAJOR 1 与 2 双栈；protocol major 选择优先级与 v2 draft 成对输入要求见 companion-skills reference。不得在本 skill、模板或目标项目中硬编码第二份治理项清单；contract MINOR 新增项必须无需修改本 skill 即进入覆盖 artifact。

标准产物是 `docs/GOVERNANCE_COVERAGE.json`（machine-readable artifact）和由它渲染的 `docs/GOVERNANCE_COVERAGE.md`（人类审核摘要）。使用 `scripts/governance_contract.py` 完成 companion 定位、facts 骨架生成、reference evaluator 求值、coverage 校验和 Markdown 渲染。Markdown 摘要不得手工维护成另一份权威清单。

每个 contract item 必须恰好出现一次。`not_applicable` 只能表示 `applies_when` 客观为 false；适用但暂缓必须标记 `waived` 并记录用户批准证据；未知事实必须保持 `unknown`，不得当成 false。项目特有扩展只能放入 `project_specific_extensions`。

如果 companion 缺失或歧义、contract/version/hash 不兼容、存在影响判断的 unknown，或适用项仍 `missing` 且未获豁免，不得把治理生成声称为完成；必须在 Review Packet 中列出缺口并停在人工门。

### 6. 阶段推进与人工审核

每个阶段结束都停在人工门，输出一页以内 Review Packet。产品 UI 项目默认保留：需求/架构 → 粗图 → 高保真 → 可点击 Demo → 后端/联调 → 测试/发布检查。非 UI 项目使用 [project-type-gates](references/project-type-gates.md) 中的替代验收门。

不要用 Markdown 描述代替图稿，也不要用静态图冒充可操作 Demo。已批准项目的局部修复不重做原型；只有影响基线的变化才重开相应审核门。

### 7. 角色/委派（可选）

角色只是一种可选执行资源，不是流程正确性的前提。按 [role-orchestration](references/role-orchestration.md) 先定义职责，再映射到当前宿主真实可用能力：

- 未验证运行时可调用时，不声称角色可用。
- 用户未允许委派或宿主不支持委派时，主 agent 可以执行，但必须在 Review Packet 写明未委派。
- 不静默使用 default/generic 替代请求角色。
- `scripts/agency_agents.py` 是可选磁盘安装/检查工具，只处理 agency-agents Markdown 到 Codex role TOML 的安装，不证明运行时角色可调用。安全与 pin 规则见 [agency-agents-security](references/agency-agents-security.md)。

## Review Packet 固定格式

每阶段结束输出一页以内：

1. 本阶段完成内容和产物入口。
2. 已验证事实、命令结果和置信度；未运行项明确说明。
3. 至多三项必须人工决定的问题；没有则写无。
4. 风险和未完成事项。
5. 当前停在哪个审核门，通过后允许做什么。

审核门处暂停，不自行进入下一阶段。
