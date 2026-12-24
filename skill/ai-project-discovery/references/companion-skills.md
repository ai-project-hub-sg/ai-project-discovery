# Companion Skill Contract

`ai-project-discovery` 是发现/编排层；`agents-md-authoring` 是治理层。两者边界必须清楚，避免每个项目出现两套互相失步的治理规则。

## 1. 本 skill 负责

- 项目事实发现和证据分类。
- 项目类型判断。
- 阶段审核门和裁剪理由。
- UI/非 UI 替代验收路径。
- 角色/委派编排。
- Review Packet 流程。
- 发现层模板：`PROJECT_DISCOVERY`、`PROJECT_STATUS`、`DECISIONS`、`STAGE_GATES`、UI 条件模板、REVIEW_GUIDE、CR。

## 2. `agents-md-authoring` 负责

- 根 `AGENTS.md` 的稳定入口、约束区/信息区结构。
- 稳定规则与易变状态分离。
- 文档地图和信息权威 registry。
- Git/commit/作者身份/AI 署名/远端传输/分支保护/PR gate 规则。
- 版本号、release tag、CHANGELOG/release notes、发布授权边界和版本一致性机器检查。
- 约束区 mutation guard。
- 通用机器检查脚本和 CI 治理原则。

以上是职责边界示例，不是治理项枚举；治理项、predicates、适用条件和证据要求的唯一机器枚举权威是 `agents-md-authoring/governance-contract.json`。

## 3. 协作规则

1. `ai-project-discovery` 先完成事实发现和项目类型判断。
2. 只要需要创建/重构根 `AGENTS.md`、Git 治理、commit 规范、CI 治理或文档权威体系，就必须调用或遵循 `agents-md-authoring`。
3. 不把 `agents-md-authoring` 的模板、脚本或规则大段复制到本 skill 或目标项目第二位置；应引用其权威位置或由该 skill 生成。
4. 如果运行环境缺少 `agents-md-authoring`：可以继续只读发现和 `PROJECT_DISCOVERY` 草稿，但不得用过时 fallback 静默生成治理文件。报告缺失并等待用户选择：安装/启用 companion、仅交付发现报告，或明确接受降级。
5. 两个 skill 的输出冲突时，先指出冲突并暂停受影响生成；不要自行混合出一套第三规则。

## 4. 输出交接摘要

交给 `agents-md-authoring` 的发现摘要至少包含：

- 项目目标、用户、非目标。
- 项目类型、UI/数据库/后端/部署事实。
- 当前 Git 状态、远端、分支、worktree、历史身份、CI 事实或未知项。
- 并行开发事实，以及用户是否显式 opt-in `ai-project-discovery` 的可选多分支并行治理能力。
- 用户明确批准的 Git/身份/署名/传输/保护政策。
- 适用审核门、裁剪理由和下一人工门。
- 分发/安装/公开/长期维护事实，以及是否需要版本号、tag、release、CHANGELOG 或兼容承诺。
- 需要机器检查的治理风险。

## 5. 治理契约 consumer 流程

首次建项或工作流改版交给用户审核前，必须消费 `agents-md-authoring/governance-contract.json`，逐项枚举其中的 contract items。**不得**在本 reference、模板、脚本或目标项目中硬编码第二份治理项清单，也不得只挑“眼熟”的项。

使用本 skill 根目录下的 consumer helper（实际执行时把 `<skill-root>` 替换为当前宿主加载到的 `ai-project-discovery` 技能目录；该路径只作运行时输入，不写入目标项目文档）：

1. 定位 companion：
   `python <skill-root>/scripts/governance_contract.py locate`
   找不到、多个不同候选、contract 不可解析、reference tools 缺失或 MAJOR 不受支持时必须 fail closed。需要时可用 `--companion-root` / `--contract` 或 `AGENTS_MD_AUTHORING_HOME` / `AGENTS_MD_AUTHORING_CONTRACT` 显式定位。
2. 动态生成 facts 骨架：
   `python <skill-root>/scripts/governance_contract.py init-facts --output tmp/governance-facts.json`
   骨架中的 predicates 来自当前 contract，不从固定模板复制。
3. 收集项目事实并编辑 facts JSON：
   - `true` / `false` 必须有 `source` 为 `repo_evidence`、`user_answer` 或 `host_fact`，并提供非空 `evidence`。
   - `unknown` 必须使用 `source: not_determined` 并写明 `reason`。
   - 未调查不得填 `false`；facts 中出现 contract 未注册 predicate 时必须 fail closed。
4. 调用 reference evaluator 并生成 coverage artifact 骨架：
   `python <skill-root>/scripts/governance_contract.py init-coverage --facts tmp/governance-facts.json --output docs/GOVERNANCE_COVERAGE.json`
   helper 会调用 companion 的 `evaluate_governance_contract.py`，记录 contract version 与 canonical SHA-256。骨架只完成动态枚举；applicable item 初始仍是 `unknown`，不能直接当成果。
5. agent 逐项审核证据并编辑 `docs/GOVERNANCE_COVERAGE.json`：
   - `covered`：适用且已有覆盖，至少一条 evidence。
   - `missing`：适用但未覆盖且没有批准豁免；completion 不得 complete。
   - `waived`：适用但用户明确批准暂缓，必须有 `waiver.approved_by` 与 `waiver.evidence`。
   - `not_applicable`：仅当 contract 求值客观不适用，必须有 reason；不得用它代替 waived。
   - `unknown`：适用性或证据状态未知，completion 必须 blocked。
6. 机器校验：
   `python <skill-root>/scripts/governance_contract.py validate-coverage docs/GOVERNANCE_COVERAGE.json`
   validator 会检查每个 contract item 恰好出现一次、applicability 与 predicates 一致、waived/not_applicable/unknown 语义和 completion 一致性。
7. 生成人类可读审核摘要：
   `python <skill-root>/scripts/governance_contract.py render-coverage docs/GOVERNANCE_COVERAGE.json --output docs/GOVERNANCE_COVERAGE.md --project-name <项目名>`
   Markdown 是 JSON artifact 的渲染结果，不是另一份手工维护的治理清单。

目标项目文档只允许记录逻辑名 `agents-md-authoring`、contract version 和 canonical SHA-256；不得写入本机绝对路径、环境变量值或宿主私有目录。项目特有扩展只能放入 `project_specific_extensions`，不得冒充 contract item。

## 6. 版本、hash 与失步风险

- consumer 支持 contract MAJOR `1` 与 protocol MAJOR `2`（双栈）；遇到更高 MAJOR 必须 fail closed，等待本 skill 显式升级。
- protocol major 选择优先级：显式输入（`--protocol-major`）> decision_log 记录（须给 `--pin-ref`）> 既有 coverage pin（`--existing-coverage`）> 默认 prefer-v2。选择来源写入 coverage `protocol.selected_by`。
- 新增治理项或非破坏 predicate 是 MINOR 演进，应通过动态枚举自动进入覆盖 artifact，不需要在本 skill 手工补一行；v2 MINOR 演进同样要求重新枚举。
- 同一 contract version 但 canonical hash 不同，说明 artifact 漂移或 producer 版本纪律失效；必须 fail closed，不得当作无害格式化差异。canonical hash 是原始字节 SHA-256，行尾/空白属于身份一部分。
- 重新运行时如果 version/hash 与既有 coverage artifact 不同，必须重新枚举并明确更新 artifact；禁止用复制/内置旧 contract 作为静默 fallback。
- 若 companion 缺失、多个候选冲突、contract/version/hash 不兼容、存在影响判断的 unknown，或适用项仍 missing 且未获豁免，不得声称治理生成完成；Review Packet 必须列出缺口并停在人工门。

## 7. v2 protocol consumer 流程（draft 消费期）

v2 artifact 在 producer 激活前处于 draft 位置（`contract-draft/v2/core.json`），位于 skill 分发树之外。draft 消费必须**成对显式输入**：`--v2-core <artifact 路径>` 与 `--companion-root <skill root>` 同时给出；consumer 不得从 artifact 位置反推 skill root。v2 协议规范权威见 producer 仓 `skills/agents-md-authoring/references/governance-contract-v2.md`。

v2 与 v1 的关键差异（consumer 视角）：

- facts 从扁平形态变为三段形态：`predicates`（三态求值输入）、`mappings`（capability 映射值与证据）、`profiles`（启用状态、opt-in 来源与证据）。
- obligation 唯一键是 `(scope, id)` 元组；core 与 profile 各有独立 scope，不做跨 scope 合并。
- capability/mapping 取代 v1 的 `target_path`；mapping 是覆盖的一等维度，来源枚举为 `core_default` / `profile_default` / `project_custom`。
- 三态逻辑：`unknown ≠ false`；`all` 中 false 优先于 unknown，`any` 中 true 优先；引用未注册 predicate 必须 fail closed。
- completion 按维度分别计算：core 与每个 profile 独立；profile blocked 不阻塞 core。`unknown` 一律阻塞（含 recommended 级）；`waived` 必须有 waiver 三元组否则计 missing；recommended 缺失不计入 incomplete。
- 未知 requirement 类型优雅降级为 unknown（非 schema 失败）；`extensions` 键必须原样透传。

v2 流程（与 v1 平行，命令按所消费 artifact 的 major 自动分派）：

1. 定位与选择 major：
   `python <skill-root>/scripts/governance_contract.py locate --v2-core <core.json 路径> --companion-root <skill root>`
   输出所选 major、来源与 draft 状态；draft artifact 缺少配对输入时 fail closed。
2. 动态生成 facts 骨架：
   `python <skill-root>/scripts/governance_contract.py init-facts --v2-core ... --companion-root ... --enable-profile <profile-id> --output tmp/governance-facts.json`
   profile 启用必须写 `opt_in_source`（`explicit_input` / `decision_log` / `reconfirmed_prompt`）与证据；无默认的 capability 必须显式映射。
3. 收集事实并编辑 facts JSON（规则同 v1：true/false 必须有 source+evidence，unknown 必须 not_determined+reason）。
4. 生成 coverage 骨架：
   `python <skill-root>/scripts/governance_contract.py init-coverage --facts ... --output docs/GOVERNANCE_COVERAGE.json --v2-core ... --companion-root ...`
5. agent 逐项审核证据并编辑 coverage（status 语义同 v1）；编辑后机械重算：
   `python <skill-root>/scripts/governance_contract.py update-completion docs/GOVERNANCE_COVERAGE.json --v2-core ... --companion-root ...`
   该命令只重算 applicability 与分维度 completion，不触碰人工 status/evidence。
6. 机器校验与渲染：`validate-coverage` / `render-coverage` 按 coverage 的 major 自动调用对应 validator/renderer。
7. 协议原语自检（consumer 升级或怀疑漂移时）：
   `python <skill-root>/scripts/governance_contract.py selftest-v2 --v2-core ... --companion-root ...`
   用 producer 发布的 `test-vectors.json` 核对三态求值、completion、映射、hash 与兼容行为；任何失败必须 fail closed。

兼容窗口内 v1 路径保持激活不变；v2 能力建设不改变 v1 行为。同一项目可分别生成 v1/v2 coverage 供人工对比，对比差异清单是 producer 激活决策的证据之一。
