# ai-project-discovery 优化方案（待审核）

- 日期：2026-12-03
- 状态：**proposal / 待用户审核**
- 目标目录：`E:\github\ai-project-discovery`
- 审计对象：`C:\Users\tiank\.codex\skills\project-discovery`
- 本文件用途：作为下次在该目录启动项目时的唯一输入方案。当前只建立方案，不初始化 Git、不实现技能、不安装、不创建远端、不 push。

> 如果用户不同意本方案中的推荐项，下次启动时以用户的修改意见为准。

---

## 1. 审计结论摘要

原 `project-discovery` 是一个有价值的第一代初始化技能：它强调先读事实、不覆盖既有规则、区分事实/推断/建议/待确认、为 UI 产品保留粗图→高保真→Demo 人工审核门，并要求最终输出 Review Packet。这些方向是合理的。

但它目前**不适合作为长期维护、跨 agent 统一管理的技能源**。核心问题不是单条文案，而是它诞生后，用户已经沉淀了更新的治理经验（尤其体现在 `agents-md-authoring`、`ai-signature-guard`、`author-drift-guard`、`trilium-knowledge-sync`），原技能尚未吸收这些经验。

综合判断：**保留其“项目发现 + 阶段审核 + 委派编排”核心，重写其治理模型、仓库形态、安装分发、机器验证和角色依赖边界。**

---

## 2. 原技能合理且应保留的部分

1. **事实优先**：要求读取 README、docs、Git、代码结构、配置、测试、CI，而不是凭空选栈。
2. **不覆盖已有规则**：明确先读现有 `AGENTS.md` / override / 父子目录规则。
3. **区分事实、推断、建议和待确认**，并要求证据路径与置信度。
4. **不强行初始化 Git、不编造技术栈、不读取秘密值**。
5. **UI 产品的人工审核门**：粗图、高保真、可点击 Demo 分阶段确认，避免直接进后端实现。
6. **Change Request 思路**：已批准基线的实质变化需要显式变更记录。
7. **Review Packet**：每阶段结束用一页以内说明完成、验证、待决、风险和下一门。
8. `scripts/agency_agents.py` 的安全意识较好：安装前预检冲突、不覆盖本地自定义角色、支持 dry-run、测试覆盖了部分失败/冲突/编码场景；本地实测 10 个单元测试通过。

这些内容应迁移到新技能，但需要重新组织边界。

---

## 3. 主要问题与优化点

### P0-1：没有可维护的源仓库与分发模型

事实：

- `C:\Users\tiank\.codex\skills\project-discovery` 不是 Git 仓库，父目录也不是 Git 仓库。
- 该技能只作为普通目录存在于 `.codex\skills`，没有 junction/symlink 到 `~/.agents/skills`、`%APPDATA%/devin/skills`、`~/.claude/skills`。
- 没有 README、许可证、版本、CHANGELOG、CI、release 或安装脚本。
- 本地无法确认其权威来源、版本、修改历史和是否被其他副本覆盖。

影响：

- 之后修改技能只能靠手工复制，容易出现多份副本失步。
- 无法 code review、CI 验证或回滚。
- 与其他 ai- 技能的“仓库为唯一源头 + 链接安装”模式不一致。

优化：建立 `E:\github\ai-project-discovery` 作为唯一开发源头，采用统一结构 `skill/ai-project-discovery/SKILL.md`，提供 `install.ps1` / `install.sh` 链接安装。

### P0-2：把易变状态写进根 AGENTS，与后续治理经验冲突

原技能要求根 `AGENTS.md` 维护“当前阶段、进行中/待审核/已批准、允许修改目录、产物版本、最近批准、未决项”等状态表；模板还要求在根 AGENTS 的命令表写入“本轮验证状态”。

这与 `agents-md-authoring` 后续沉淀的原则冲突：**AGENTS 是稳定入口，不是状态板**。当前阶段、批准、验证结果和未决事项应写入 `docs/PROJECT_STATUS.md`；批准证据写 `docs/DECISIONS.md`；AGENTS 只保留“先读 PROJECT_STATUS”的稳定规则。

影响：

- 每次阶段/验证变化都要改根规则，根文件快速过期。
- 状态与约束混在一起，约束变更审核面扩大。
- 容易把“文件存在”或“自评通过”误写成批准事实。

优化：新技能必须采用稳定/易变分离：

- `AGENTS.md`：稳定约束、文档地图、审核门原则。
- `docs/PROJECT_STATUS.md`：当前阶段、状态、验证快照、远端事实、未决事项。
- `docs/DECISIONS.md`：批准证据、替代方案、决策理由。
- `docs/changes/CR-*.md`：已批准基线的实质变化。

### P0-3：缺少后续已确认的 Git/commit/身份/远端治理

原技能的 Git 规则仍停留在较早期 fallback：Conventional Commits、未约定时默认英文提交、短期分支、squash PR。它没有吸收后续已确认的规则：

- agent 创建仓库时必须让用户显式指定具体 `user.name` / `user.email`。
- Git clone/fetch/pull/push 默认 SSH-first，设置 remote 前检查 SSH alias。
- 不得静默 fallback 到 HTTP(S) Git remote；HTTP(S) 只能是显式例外。
- token + HTTPS API/PR 与 Git transport 是两个层面。
- AI 署名政策、贡献者身份政策、push/merge/release 授权边界需要前置。
- commit 默认中文摘要和正文，type 前缀英文机器可读，正文包含为什么、改了什么、边界/影响、验证。
- 主分支保护、PR/CI 门禁、分支 ownership/freshness/open-main-PR gate 在适用时应有归属。

优化：这些治理不再由 `project-discovery` 自行发明，而以 `agents-md-authoring` 为权威来源；新技能只负责发现项目事实并调用/遵循该治理层。

### P1-1：角色委派模型过硬，跨 agent 可执行性不足

原技能默认依赖第三方 `msitarzewski/agency-agents` 角色，并要求核对“当前运行时可调用角色列表”。问题是：

- 技能没有给出跨 Devin/Codex/Claude 的统一运行时角色枚举方法。
- 磁盘检查脚本也明确说明它只能证明磁盘文件存在，不能证明当前会话可调用。
- 在 Devin 当前环境中，子代理能力和用户授权模型与 Codex 不同；不能把 Codex 的角色机制当成通用事实。
- `agents/openai.yaml` 是 Codex/OpenAI 风格的元数据，但缺少验证说明，跨 agent 意义不明。
- 角色委派被写得过强，可能让主流程在角色不可用时频繁阻塞，或诱导 agent 在没有用户授权的情况下依赖子代理。

优化：

- 角色编排改为**可选能力**，不是初始化流程的必要前提。
- 以“职责”而不是第三方角色名为核心：需求、架构、UX、视觉、前端、后端、测试、审查、交付核验。
- 只有在当前宿主明确支持且用户允许委派时才使用子代理；否则由主 agent 执行，并在 Review Packet 中说明未委派。
- `agency_agents.py` 保留为可选工具，不再作为核心路径。

### P1-2：`agency-agents` 上游依赖浮动，存在供应链/复现问题

`agency_agents.py` 默认每次在线 `git clone --depth 1 https://github.com/msitarzewski/agency-agents.git`，即安装时取上游最新 HEAD。虽然它会打印 commit，但技能本身没有锁定或批准某个上游版本。

已核实该上游仓库当前可访问，HEAD 为 `8ae6164602c95ca78828b148b9052460ee426885`（2026-12-03 查询）；但这只证明依赖源存在，不证明原技能自身有源仓库。

优化：

- 若保留该工具，默认使用 pinned commit 或用户显式提供的本地 checkout。
- 浮动 latest 只能作为显式 `--allow-floating-upstream` 的例外。
- 安装记录应包含上游 URL、commit、日期、角色清单和用户授权证据。
- 不执行上游脚本，仅解析 Markdown 源这一原则继续保留。

### P1-3：文档骨架不完整，只有 AGENTS 模板

原技能要求生成 `PROJECT_DISCOVERY`、`PRD`、`ARCHITECTURE`、`DEVELOPMENT`、`TEST_PLAN` 等文档，但仓库只提供 `AGENTS.template.md`。这会导致不同项目生成结构不一致。

优化：新技能提供或引用以下模板：

- `PROJECT_DISCOVERY`：事实/证据/推断/待确认。
- `PROJECT_STATUS`：阶段、验证、批准快照、未决项。
- `DECISIONS`：决策、批准证据、替代方案。
- `WIREFRAMES` / `DESIGN_SPEC` / `PRODUCT_BASELINE`：UI 三阶段条件模板。
- `REVIEW_GUIDE`：面向非专业审核者的可理解审核材料。
- `CR`：变更请求模板。

通用 `AGENTS`、Git、commit、文档权威模板不重复造一份，优先引用 `agents-md-authoring`。

### P1-4：缺少机器化验证与 CI

原技能只有角色安装器测试，没有对以下内容的机器检查：

- skill frontmatter / 必备文件 / 本地链接。
- 模板是否可实例化、是否残留占位符。
- Markdown 链接、secrets、高置信度敏感信息。
- commit message 结构。
- 安装脚本语法与链接行为。
- 生成文档的文档地图完整性。

优化：新仓库建立统一 `tools/verify.py` 或等价入口，并配置 GitHub Actions quality CI。可复用/项目化 `agents-md-authoring` 中已有参考脚本，但要记录来源与修改边界。

### P2-1：UI 三阶段审核有价值，但需要更显式裁剪

原技能已经提到无 UI 项目可替代，但主导结构仍偏产品 UI。对于 CLI、库、后端服务、skill 仓库，粗图/高保真/Demo 不应成为默认阻塞。

优化：初始化时先判定项目类型：

- 产品 UI：保留三阶段人工门。
- CLI/library/backend：用可运行示例、API contract、demo command、migration rehearsal 等替代验收门。
- skill/agent 工具：用 fixture 项目、生成结果审查、安装 smoke test、真实 agent 试用作为验收门。

所有裁剪必须写入 `PROJECT_STATUS` 或决策文档，不允许静默跳过。

### P2-2：缺少许可证、版本和变更管理

原技能没有 LICENSE、版本号、CHANGELOG，也没有“何时可以公开/分发”的决策。

优化：新仓库至少在创建时把许可证列为待决项；如果准备公开或给他人复用，必须由用户明确选择许可证，并保证 LICENSE/README/metadata 一致。

---

## 4. 远端仓库审计结论

已执行的事实核查：

1. 本地目录 `C:\Users\tiank\.codex\skills\project-discovery` 不是 Git 仓库。
2. 该目录不是链接，是普通复制目录。
3. 其他技能库未发现 `project-discovery` 安装副本。
4. 通过 SSH 只读检查以下候选远端，均返回 `Repository not found`：
   - `git@github-ai:ai-project-hub-sg/project-discovery.git`
   - `git@github-ai:ai-project-hub-sg/ai-project-discovery.git`
   - `git@github-ai:ai-project-hub-sg/ai-project-init.git`
   - `git@github-ai:ai-project-hub-sg/project-init.git`
5. 公开网页搜索未发现与该技能文本匹配的权威源仓库。
6. `msitarzewski/agency-agents` 存在，但它是角色依赖上游，不是 `project-discovery` 技能本身的仓库。

结论：**未发现可验证的远端仓库或权威源仓库**。不能绝对排除“其他 owner/其他名称的私有仓库”存在，但当前证据应按“无源仓库、无远端”处理。

---

## 5. 新项目定位与推荐边界

### 推荐名称

- 仓库目录：`E:\github\ai-project-discovery`
- 技能名：`ai-project-discovery`
- 远端建议名：`ai-project-hub-sg/ai-project-discovery`（仅建议；创建远端和 push 以后另行授权）

理由：与 `ai-signature-guard` 等 ai- 项目统一管理；同时保留 `project-discovery` 语义，明确它是原技能的优化版。

### 推荐架构：做“编排层”，不复制治理层

推荐把职责拆成两层：

| 层 | 归属 | 职责 |
|---|---|---|
| 治理层 | `agents-md-authoring` | AGENTS 结构、稳定/易变分离、文档权威、Git/commit/身份/远端传输、约束区 mutation、CI/机器检查原则 |
| 发现/编排层 | `ai-project-discovery` | 项目事实发现、需求/架构证据、项目类型判断、阶段审核门、UI/非 UI 替代验收、角色/委派编排、Review Packet 流程 |

推荐规则：

- `ai-project-discovery` 独立完成发现报告和项目类型评估。
- 只要涉及创建/重构根 `AGENTS.md` 和治理文档，就必须遵循 `agents-md-authoring`。
- 不把 `agents-md-authoring` 的模板和规则大段复制进新 skill，避免形成第二套治理真相。
- 如果运行环境缺少 `agents-md-authoring`，可以继续只读发现，但不得用过时 fallback 静默生成治理文件；应报告缺少 companion skill 并等待用户选择。

### 备选架构（不推荐，但供审核）

1. **全量合并**：把 `agents-md-authoring` 的治理内容复制进 `ai-project-discovery`，使其完全自包含。优点是安装简单；缺点是两套规则长期必然失步。
2. **只做 agents-md-authoring 的补丁**：不建新技能，把 project-discovery 的阶段审核能力并入 `agents-md-authoring`。优点是少一个仓库；缺点是 AGENTS 编写治理与产品发现/审核编排的职责混杂。

推荐仍采用“两层 companion skill”。

---

## 6. 目标仓库结构草案

下次实现时建议形成以下结构（可按审核意见调整）：

```text
ai-project-discovery/
├── AGENTS.md
├── README.md
├── install.ps1
├── install.sh
├── .gitattributes
├── .gitignore
├── .github/
│   └── workflows/quality.yml
├── docs/
│   ├── PRD.md
│   ├── ARCHITECTURE.md
│   ├── PROJECT_DISCOVERY.md
│   ├── PROJECT_STATUS.md
│   ├── DECISIONS.md
│   ├── DEVELOPMENT.md
│   ├── TEST_PLAN.md
│   ├── GIT_GOVERNANCE.md
│   ├── COMMIT_MESSAGES.md
│   └── CI_CD.md
├── skill/
│   └── ai-project-discovery/
│       ├── SKILL.md
│       ├── assets/
│       │   ├── PROJECT_DISCOVERY.template.md
│       │   ├── PROJECT_STATUS.template.md
│       │   ├── DECISIONS.template.md
│       │   ├── STAGE_GATES.template.md
│       │   ├── WIREFRAMES.template.md
│       │   ├── DESIGN_SPEC.template.md
│       │   ├── PRODUCT_BASELINE.template.md
│       │   ├── REVIEW_GUIDE.template.md
│       │   └── CR.template.md
│       ├── references/
│       │   ├── discovery-method.md
│       │   ├── project-type-gates.md
│       │   ├── role-orchestration.md
│       │   ├── companion-skills.md
│       │   └── agency-agents-security.md
│       └── scripts/
│           └── agency_agents.py   # 可选工具；仅保留时强化 pin/授权模型
├── tests/
│   ├── test_agency_agents.py      # 如保留该工具则迁移并扩展
│   ├── test_skill_contract.py
│   └── test_templates.py
└── tools/
    └── verify.py                  # 本仓库统一验证入口
```

说明：

- `docs/` 是本仓库自身治理文档，不是生成到目标项目的模板。
- `skill/.../assets/` 是生成到目标项目时使用的模板。
- 通用 `AGENTS` / Git / commit 模板优先由 `agents-md-authoring` 提供；如确需复制检查脚本，必须记录来源、版本和项目化修改。
- 不保留原 `agents/openai.yaml`，除非下次能验证它仍被当前 Codex 技能体系实际消费；否则不携带未验证元数据。

---

## 7. 统一安装与管理设置

与现有 ai-/skill 项目保持一致：

1. 仓库是唯一开发源头。
2. 安装脚本只创建 junction/symlink，不复制 skill 文件。
3. 默认目标：
   - `~/.agents/skills/ai-project-discovery`
   - `%APPDATA%/devin/skills/ai-project-discovery`（Linux/macOS 对应 `~/.config/devin/skills/...`）
   - `~/.codex/skills/ai-project-discovery`
   - `~/.claude/skills/ai-project-discovery`
4. `install.ps1` / `install.sh` 参考 `trilium-knowledge-sync` 的健壮版本，而不是最初的简化版本：
   - 支持 `-Force` / `-f` 才替换旧副本或错误链接。
   - 卸载默认只移除链接，不静默删除真实目录副本。
   - 支持自定义 target root。
   - 安装前检查 `skill/ai-project-discovery/SKILL.md` 存在。
5. 原版 `project-discovery` 在新技能验收前**不删除、不覆盖**。验收后由用户决定是否退休旧目录。

---

## 8. 新技能行为设计要点

### 8.1 项目发现

保留并强化：

- 读取 README、docs、Git、构建配置、测试、CI、部署、锁文件、相邻代码风格。
- 输出事实/推断/建议/待确认，附证据路径和置信度。
- 新项目没有 Git/README 是事实，不是编造技术栈或立即 git init 的理由。
- 不读取 `.env`、token、私钥等秘密值。
- 关键问题一次最多问 1–3 个；不阻塞不受影响的只读工作。

新增：

- 明确项目类型：产品 UI、CLI、库、后端服务、skill/agent 工具、文档仓库、混合。
- 明确适用的验收门和裁剪理由。
- 输出结构化“发现结果摘要”，供 `agents-md-authoring` 生成/重构 AGENTS 使用。

### 8.2 AGENTS/治理生成

- 遵循 `agents-md-authoring`。
- 根 AGENTS 不写当前阶段、验证结果、批准状态、远端当前状态。
- 顶部约束区至少考虑：AI 署名、贡献者身份、远端传输、主分支保护、秘密信息、push/merge/release 授权。
- 状态写 `docs/PROJECT_STATUS.md`；批准证据写 `docs/DECISIONS.md`。
- commit 默认中文摘要/正文、英文 type、正文写清为什么/改了什么/边界影响/验证。
- 对生成项目不自动 git init、commit、push、创建远端或安装 hooks；这些均需用户授权。

### 8.3 阶段审核门

按项目类型选择：

| 项目类型 | 默认审核/验收门 |
|---|---|
| 产品 UI | 需求/架构 → 粗图 → 高保真 → 可点击 Demo → 后端/联调 → 测试/发布检查 |
| CLI/library | 需求/架构 → API/CLI contract → 可运行示例 → 测试/发布检查 |
| 后端服务 | 需求/架构 → API/data contract → migration/rollback 方案 → 联调示例 → 测试/发布检查 |
| skill/agent 工具 | 需求/架构 → fixture 项目生成结果 → 安装 smoke test → 真实 agent 试用 → 测试/发布检查 |
| 文档仓库 | 信息架构 → 样例章节 → 链接/权威检查 → 发布检查 |

所有“不适用”必须显式记录理由和何时重新启用。

### 8.4 角色/委派

- 角色只是一种可选执行资源，不是流程正确性的前提。
- 先定义职责，再映射到当前宿主真实可用能力。
- 未验证运行时可调用时，不声称角色可用。
- 用户未允许委派或宿主不支持委派时，主 agent 可以执行，但必须在 Review Packet 写明。
- 不静默使用 default/generic 替代请求角色。
- `agency_agents.py` 如保留，仅作为 Codex/agency-agents 用户的可选安装工具。

### 8.5 Review Packet

继续保留一页以内审核包，但格式固定：

1. 本阶段完成内容和产物入口。
2. 已验证事实、命令结果和置信度；未运行项明确说明。
3. 至多三项必须人工决定的问题。
4. 风险和未完成事项。
5. 当前停在哪个审核门，通过后允许做什么。

---

## 9. 实施阶段建议

### Phase 0：用户审核方案

当前停留在本阶段。用户审核本文件，确认或修改：

- 名称/边界。
- 是否采用 companion skill 架构。
- 是否保留 agency-agents 可选工具。
- 许可证/公开性方向。

### Phase 1：仓库骨架与自我治理

在下一次启动时执行：

1. 创建上述目录骨架。
2. 编写本仓库自身 `AGENTS.md` 与 docs 治理文件。
3. 首次 Git 操作前询问用户本仓库显式 `user.name` / `user.email`；不得静默继承全局身份。
4. 暂不创建远端、不 push。
5. 决定是否初始化 Git；即使用户要求初始化，也不自动提交，除非明确授权。

### Phase 2：迁移与重写 skill 内容

1. 迁移原 skill 的发现有价值内容。
2. 删除/改写与新治理冲突的内容。
3. 建立项目类型与审核门映射。
4. 建立与 `agents-md-authoring` 的 companion contract。
5. 编写模板和 references。

### Phase 3：可选 agency 工具加固（若保留）

1. 固定上游 commit 或要求显式 `--commit` / `--source`。
2. 默认禁止 floating latest；显式参数才允许。
3. 扩充测试：pin、拒绝浮动、来源记录、Windows 路径、异常输入。
4. 明确它只处理磁盘安装，不证明运行时角色可调用。

### Phase 4：安装器与机器验证

1. 编写 `install.ps1` / `install.sh`。
2. 编写 `tools/verify.py`。
3. 本地验证：模板、链接、secrets、脚本编译、单元测试、安装 dry-run/smoke。
4. 配置 GitHub Actions quality workflow；CI-only checkout HTTP(S) 例外需要用户单独批准，不能沿用其他仓库的批准。

### Phase 5：真实验收与迁移

1. 用两个 fixture/临时项目验收：
   - 一个空 UI 产品项目。
   - 一个无 UI 的 CLI/library 或 skill 项目。
2. 检查生成结果是否正确使用 PROJECT_STATUS/DECISIONS，而不是污染 AGENTS。
3. 用户确认后，才决定是否：
   - 创建远端 `ai-project-hub-sg/ai-project-discovery`。
   - 配置 SSH remote。
   - commit / push。
   - 安装到四个技能库。
   - 退休旧 `project-discovery` 目录。

---

## 10. 验证计划

实现后至少执行：

```bash
python -m py_compile skill/ai-project-discovery/scripts/*.py tools/*.py tests/*.py
python tools/verify.py
python tests/test_agency_agents.py
python tests/test_skill_contract.py
python tests/test_templates.py
```

安装脚本验证：

- PowerShell 语法检查。
- bash `bash -n install.sh`。
- 在临时 HOME/target root 中执行安装 smoke test，确认只创建链接、不写真实用户技能库。
- 验证无 `-Force` 时不会删除旧副本。

生成结果验证：

- 模板实例化后无未替换占位符。
- 本地 Markdown 链接有效。
- 生成项目骨架中 `AGENTS.md` 不包含当前状态/验证结果。
- 生成项目骨架包含或可裁剪说明 `PROJECT_STATUS`、`DECISIONS`、`GIT_GOVERNANCE`、`COMMIT_MESSAGES`。
- secrets 扫描通过。

CI 验证：

- 首版至少 Ubuntu；如安装脚本复杂，增加 Windows runner。
- Actions 实际运行前不得宣称 CI 通过。

---

## 11. 需要用户审核的三项关键决定

### D1：名称和架构边界

推荐：接受 `ai-project-discovery` 名称，并采用“发现/编排层 + `agents-md-authoring` 治理层”的 companion 架构。

备选：全量自包含合并，或直接并入 `agents-md-authoring`。

### D2：agency-agents 角色工具去留

推荐：保留为可选工具，但从核心流程移除，并增加 pinned commit/授权模型。

备选：彻底移除角色安装器，只保留职责映射文档；或维持现有强依赖模式（不推荐）。

### D3：分发与许可证方向

推荐：先按私有/内部工具开发，LICENSE 暂不决；一旦准备公开或给第三方复用，再由用户明确选择许可证。

备选：立即选择 MIT/其他许可证并按公开仓库标准补齐治理。

---

## 12. 下次启动建议提示词

用户审核后，进入 `E:\github\ai-project-discovery` 开新会话，可使用类似提示词：

```text
请阅读 PROJECT_PLAN.md。用户已审核该方案；以下补充/修改意见为准：<在这里填写审核意见，若无则写“无”>。
请按方案在该目录启动项目实现。先做仓库骨架与自我治理，再迁移/重写 skill。
不要创建远端、不要 push、不要安装到真实技能库、不要删除旧 project-discovery。
如需初始化 Git 或提交，先按方案询问显式 user.name/user.email，并只在本轮明确授权范围内执行。
完成后输出 Review Packet，并停在下一个需要人工审核的门。
```

---

## 13. 当前已做/未做边界

已做：

- 审计原 skill 全部文件。
- 运行原角色安装器单元测试：10 项通过。
- 核查本地 Git/远端线索和现有 ai-/skill 项目结构。
- 创建本目录并写入本方案。

未做：

- 未初始化 Git。
- 未创建远端。
- 未 push。
- 未复制原 skill。
- 未实现新 skill。
- 未修改或删除旧 `project-discovery`。
- 未安装任何东西到真实 agent 技能库。
