# ai-project-discovery 项目操作规则

<!-- CONSTRAINTS:BEGIN -->
> ⚠️ **AI 署名约定**（AI Signature Policy）
> 记录于 2026-12-03。
> 约定：每次单独询问
> 修改约定请直接编辑本行；详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
>
> ⚠️ **贡献者身份约定**（Author Identity Policy）
> 记录于 2026-12-03。
> 约定：本地提交身份机制为 repo-local git config；身份取值以 git config 现场查询为准，本文不复制取值。本机创作提交的作者应等于本机当前 git config 身份且与本机推送历史身份一致；允许身份名单是项目级合法性认可，不构成在本机使用的许可，其权威位置、变更流程和漂移确认记录见项目治理文档。发现与上述期望不一致的作者时暂停并询问。roster 合法性不构成设备绑定或作者认证。
> 修改约定请直接编辑本行；详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
>
> ⚠️ **远端传输约定**（Remote Transport Policy）
> 记录于 2026-12-03。
> 约定：Git clone/fetch/pull/push 默认优先 SSH；HTTP(S) Git remote 仅允许显式记录的例外；PR/API/分支保护等非 Git transport 操作如获授权，可使用 token + HTTPS。
> 修改约定请直接编辑本行；详细记录、检查流程和变更日志见 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md)。
<!-- CONSTRAINTS:END -->

本文件只保存稳定约束、必读入口和文档地图。阶段、验证结果、批准状态、未决事项和临时工作范围不写在本文，统一读写 [PROJECT_STATUS](docs/PROJECT_STATUS.md)。

## 每次任务开始时的最低阅读

1. 先读 [PROJECT_STATUS](docs/PROJECT_STATUS.md)。
2. 再按任务类型读文档地图中的专门文档。
3. 文件存在、自评通过、用户沉默、超时或“看起来合理”都不是用户批准。
4. 只读审查和局部维护不重启项目发现；影响已批准基线时先走变更控制。
5. `archive/` 若存在，只是冻结回溯材料；除追溯旧行为来源外，不读取、不复制、不把它当作权威实现。

## 项目事实

- 目标：维护可复用 skill `ai-project-discovery`，把项目发现、项目类型判断、阶段审核门、companion 治理协作和 Review Packet 流程产品化。
- 类型：agent skill 源仓库，无产品 UI、无数据库、无后端服务。
- 主要产物：`skill/ai-project-discovery/SKILL.md`、模板、references、可选 `agency_agents.py` 工具、安装脚本、验证工具和测试。
- 主要用户：使用 Devin/Codex/其他 coding agent 初始化或重构项目工作规则的开发者。
- 非目标：复制 `agents-md-authoring` 的治理层、强制所有项目使用同一技术栈、把角色委派当作流程必要前提、删除原 `project-discovery` 旧目录。
- 开发环境：本仓库开发使用 `uv` 管理虚拟环境，避免污染真实生成环境的 Python 依赖。

## 文档地图

| 目的/任务 | 先读 | 修改后记录到哪里 |
|---|---|---|
| 阶段、验证结果、未决事项 | [PROJECT_STATUS](docs/PROJECT_STATUS.md) | [PROJECT_STATUS](docs/PROJECT_STATUS.md) |
| 项目目标、范围、验收标准 | [PRD](docs/PRD.md) | 批准后实质变化先建 `docs/changes/CR-<id>.md` |
| 原技能审计、事实证据、用户补充意见 | [PROJECT_DISCOVERY](docs/PROJECT_DISCOVERY.md)、[PROJECT_PLAN](PROJECT_PLAN.md) | 新证据写入 PROJECT_DISCOVERY；形成选择后同步 [DECISIONS](docs/DECISIONS.md) |
| 仓库结构、skill 组成、companion 边界 | [ARCHITECTURE](docs/ARCHITECTURE.md) | 结构变化时更新 |
| uv 环境、开发命令、验证方式 | [DEVELOPMENT](docs/DEVELOPMENT.md) | 命令或流程变化时更新，验证快照写 PROJECT_STATUS |
| 测试策略与验收设计 | [TEST_PLAN](docs/TEST_PLAN.md) | 测试策略变化时更新，实际结果写 PROJECT_STATUS |
| 决策、批准证据、替代方案 | [DECISIONS](docs/DECISIONS.md) | 新决策或批准立即更新 |
| AI 署名、作者身份、push/merge、SSH/API 边界、分支保护 | [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md) | 政策和证据变化时更新 |
| commit message 规范 | [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md) | 规范变化时更新 |
| CI 触发、质量检查、checkout 例外与 CI/CD 边界 | [CI_CD](docs/CI_CD.md) | workflow 或政策变化时更新；实际运行结果不写回仓库 |
| 版本号、tag、release 流程 | [VERSIONING](docs/VERSIONING.md)、`VERSION` | 版本政策变化时更新；当前验证/发布状态写 PROJECT_STATUS |
| 信息权威来源与防止多点失步 | [INFORMATION_AUTHORITY](docs/INFORMATION_AUTHORITY.md)、`governance/authority-registry.json` | 新增事实类型或权威位置变化时同步更新 |
| skill 使用说明与行为约束 | `skill/ai-project-discovery/SKILL.md` | skill 行为变化时更新 |
| 生成目标项目用的模板 | `skill/ai-project-discovery/assets/` | 模板结构变化时更新 |
| 发现方法、审核门、角色编排、companion contract 细节 | `skill/ai-project-discovery/references/` | 原则或经验变化时更新 |
| 旧版 `project-discovery` 冻结归档 | `archive/` | 冻结只读；仅增加溯源说明，不作为行为依据 |

<!-- CONSTRAINTS:BEGIN -->
## 核心不变量

1. `AGENTS.md` 是入口和稳定规则，不是项目日记、状态板、完整开发手册或长篇模板堆砌。
2. 一条事实只有一个权威来源；其他文档引用，不重复维护。
3. 规则尽量机器可检查；不能完全机器化的风险必须明示边界。
4. 不虚构批准、验证结果、运行时角色、CI 状态、远端配置或命令。
5. 默认使用中文 commit 摘要和正文；type 前缀保持英文机器可读。详细规范见 [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md)。
6. 不提交 token、密钥、凭据、真实私有配置或本机隐私路径。
7. 不擅自 push、merge、发布、改写历史、清理分支、创建 release/tag 或修改远端仓库设置；这些操作按当次明确授权执行。
8. `AGENTS*.md` 约束区内任何变更（含新增）都必须被用户明确点名、已批准提案或对应 D/CR 记录覆盖；“修正”“按规范处理”“继续”等模糊指令不构成约束变更授权，必须先展示原约束到新约束的最小 diff 并获确认；guard 脚本自身修改视同约束变更。
9. `agents-md-authoring` 是治理层 companion skill；本仓库不得复制出第二套会失步的治理权威。
10. 旧版 `project-discovery` 归档材料不得删除，不得重写为似乎仍在维护的形态；除回溯外不阅读。

## Git 与提交约束

- 默认分支：`main`。
- 政策上禁止直接 push `main`；功能开发使用短期分支，经人工审核、CI 与 PR 合入。实际远端保护配置以 [GIT_GOVERNANCE](docs/GIT_GOVERNANCE.md) 和远端平台证据为准。
- push、PR、merge、release、分支保护和远端设置变更需当次明确授权。
- 提交信息必须符合 [COMMIT_MESSAGES](docs/COMMIT_MESSAGES.md)；不得写 `update`、`fix`、`misc` 等无信息量摘要。
- 提交前检查工作区、diff、staged diff、作者身份、AI 署名和敏感信息。
- agent 创建本地仓库时，首次提交前必须让用户显式指定具体 `user.name`/`user.email`；不得静默继承全局身份。
- 设置远端前检查 OpenSSH `Host` alias；无可用 SSH 配置时不得静默 fallback 到 HTTP(S) Git remote。
- Git clone/fetch/pull/push 使用 SSH；PR、分支保护、API 操作按用户授权可使用 HTTPS API 与 Windows Credential Manager 中的 `github-ai` 凭据，但不得输出或提交 token。
- 约束区变更必须在 commit 摘要中显式声明，不得藏在无信息量摘要里。
<!-- CONSTRAINTS:END -->

## 编码与验证

- 本仓库主要是 Markdown、Python 脚本和 shell/PowerShell 安装辅助脚本。
- Python 开发命令必须通过 `uv` 环境执行；不得把开发依赖安装进真实生成环境的全局 Python。
- Python 脚本需能用 `python -m py_compile` 编译；统一验证入口和测试命令见 [DEVELOPMENT](docs/DEVELOPMENT.md)。
- 未运行不宣称通过；验证快照写 [PROJECT_STATUS](docs/PROJECT_STATUS.md)。

## 变更控制

对已批准 skill 行为、模板契约、companion 边界、commit 规范、检查脚本契约或许可证的实质变化，先建立 `docs/changes/CR-<id>.md`；用户明确授权的当次变更可作为批准证据。仅创建 CR 不等于批准。

## Definition of Done 与审核包

每次完成输出一页以内 Review Packet：完成内容和产物入口、验证与置信度、至多三项待决定、风险/未完成事项、当前审核门与下一步。审核门处暂停，不自行进入下一阶段。
