# DECISIONS

本文件记录决策、批准证据和替代方案。状态建议值：`proposed`、`approved`、`rejected`、`superseded`。

## D-0001：采用 ai-project-discovery 名称与 companion 边界

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“名称与边界同意”。
- 决策：仓库/技能名为 `ai-project-discovery`；采用“发现/编排层 + `agents-md-authoring` 治理层”的 companion 架构。
- 替代方案：全量自包含合并；直接并入 `agents-md-authoring`。
- 影响：本 skill 不复制治理层模板和规则全文；缺少 companion 时不得静默生成过时治理文件。

## D-0002：agency-agents 保留为可选补强

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“保留为可选项，可以选择从agency-agents拉取觉得的prompt来作为一种补强”。
- 决策：保留 `agency_agents.py` 作为可选工具；角色/子代理不是流程正确性的前提；职责映射优先于第三方角色名。
- 替代方案：彻底移除；维持强依赖。
- 影响：工具需要 pinned commit/显式 floating 例外和安装来源记录。

## D-0003：许可证采用 LGPL-2.1-only

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户先写“开源仓库LGUNP 2.1 only”，随后澄清“授权名称我可能拼错了 就是那个允许动态库链接使用的那个 固定当前版本 不要选那个自动授权未来版本”。
- 决策：许可证为 SPDX `LGPL-2.1-only`，固定 GNU Lesser General Public License 2.1，不采用 `or-later`。
- 替代方案：MIT、GPL-2.0-only、LGPL-2.1-or-later、暂不决。
- 影响：`LICENSE`、README 和未来 package metadata 必须一致。

## D-0004：开发环境使用 uv

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“本项目开发时使用uv管理虚拟环境，避免干扰真正的生成环境Python依赖”。
- 决策：本仓库开发命令通过 uv 环境执行；开发依赖不安装到全局 Python。
- 影响：需要 `pyproject.toml`、锁文件和文档化命令。

## D-0005：Git 身份、SSH transport 与 HTTPS API 凭据边界

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“与其他ai-系列技能一样的git设置”，随后明确“github push使用ssh ，pr main保护设置使用https，token已经设置在windows凭据管理的github-ai”。
- 决策：本地提交作者为 `notebook <ai-project-hub@outlook.com>`；Git push/fetch/pull 用 `git@github-ai` SSH；PR/分支保护 API 用 HTTPS，token 来源为 Windows Credential Manager target `github-ai`；token 不输出、不入库、不写入 remote URL。
- 替代方案：HTTP(S) Git remote；全局继承身份。
- 影响：提交必须逐次显式传入身份；API 脚本必须避免泄漏 token。

## D-0006：纯 docs main 与分支保护流程

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“先提交一份纯docs做mian，然后设置对mian的保护，开分支完成开发、完成后由我审核后经过ci开pr合并入main”。
- 决策：首个 main 提交只放文档/许可证/仓库基础文件；随后配置 main 保护；开发在分支完成；开发完成后先输出 Review Packet 等用户审核，再进入 CI/PR/合并流程。
- 影响：当前阶段不得在用户审核前自行合并 main。

## D-0007：旧 project-discovery 归档边界

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“归档旧 project-discovery到本项目中，再agent中强调已归档，除回溯外，无需阅读，但是不要删除”。
- 决策：旧技能复制到本仓库 `archive/project-discovery/` 作为冻结快照；正常任务不读取，除追溯旧行为外不引用；用户机器上的原目录不删除。
- 影响：AGENTS 和 skill 文档都必须明确归档边界。

## D-0008：main required approving review count 保持 0

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户说“保持0.目前项目没有别的贡献者”。
- 决策：当前 main 保护不要求 GitHub Approve 数量；仍要求 PR、conversation resolution 和 `quality` check。若未来加入第二个有 write 权限的贡献者/身份，应重新评估是否改为 1。
- 替代方案：required approving review count 改为 1；取消 PR 要求。
- 影响：单贡献者项目不会因“PR 作者不能 approve 自己的 PR”而阻塞；人工审核责任由用户流程承担，不由 GitHub approval count 机器强制。

## D-0009：技能交付包括远端仓库与本地技能库链接安装

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户回答“都需要”，并确认 PR 合并后需要真实安装和真实 agent 试用。
- 决策：开发成果既推送到 GitHub 仓库，也在 PR 合并后链接安装到本地 `.agents`、Devin、Codex、Claude 四个技能库；真实安装使用 junction/symlink，不复制 skill 文件。
- 替代方案：只交付远端仓库；只做本地安装；复制安装。
- 影响：安装脚本必须幂等、不得擅自覆盖已有非链接目录；真实验收需区分“文件可读”和“宿主 runtime 已实际加载”。

## D-0010：PR #1 使用 GitHub merge commit 合入

- 状态：approved
- 日期：2026-12-03
- 批准证据：用户在 PR #1 审核后说“批准，执行吧”。
- 决策：PR #1 通过 GitHub API 以 merge commit 合入 main；GitHub 侧 merge commit author 为 `ai-project-hub-sg <ai-project-hub@outlook.com>`，committer 为 `GitHub <noreply@github.com>`。该身份组合仅适用于用户明确批准的 GitHub PR merge commit，不扩展为本地普通提交身份。
- 替代方案：squash merge、rebase merge、本地合并后推送。
- 影响：Git 治理文档需要把该 merge commit 身份列入允许范围；直接 push main 仍禁止。

## D-0011：采用 VERSIONING 与 governance contract consumer 防止治理遗漏

- 状态：approved
- 日期：2026-12-03（2026-12-05 按用户指示修正设计）
- 批准证据：用户指出 ai- 系列已有版本管理约束，并追问“不仅仅是要补齐……新项目会遇到与我们现在一样的问题吗？要如何避免呢？”；随后明确指出硬编码治理清单缺乏扩展性，并指示“修正cr-0001和d-0011”“按推荐实现”。用户随后明确批准合并 PR #2；PR #2 已合入 main，故转为 approved。
- 决策：本仓库采用根 `VERSION` 作为当前开发目标版本权威，`pyproject.toml` version 只作镜像并由机器检查一致；新增 `docs/VERSIONING.md`、`CHANGELOG.md` 和 `tools/check_version.py`。同时把 `ai-project-discovery` 的治理覆盖设计修正为 `agents-md-authoring/governance-contract.json` consumer：逐项动态枚举 contract items，使用 reference evaluator、coverage artifact、canonical hash/version 校验和 fail-closed 语义；删除静态硬编码治理清单模板，不复制第二份治理权威。
- 替代方案：只在本仓库补版本文件，不改 skill；继续维护 hardcoded 治理覆盖矩阵；复制 `agents-md-authoring` 全部治理模板进本 skill；vendored contract/evaluator 作为 fallback；暂不建立版本管理。
- 影响：公开、分发、安装、库/CLI/skill 或长期维护的新项目不得静默省略版本治理；`agents-md-authoring` MINOR 新增治理项/谓词应自动进入枚举；companion 缺失、歧义、不兼容、hash/version drift、unknown 或 missing 未豁免时不得声称治理生成完成。该变化不改变许可证，不授权自动 release/tag/CD。

## D-0012：runtime link 锚定主 main 工作树

- 状态：approved
- 日期：2026-12-05
- 批准证据：用户在 consumer 实施授权中明确选择“link到main”，并同意按推荐重组 worktree/runtime。
- 决策：本项目的 runtime link 指向唯一主 `main` 工作树中的 `skill/ai-project-discovery`；主工作树保持 checkout `main` 并在远端 merge 后同步；feature/fix 开发使用独立 worktree。若未来需要固定版本，应使用 copy 安装并手动管理更新/回滚，不得用 detached/frozen worktree 加 link 模拟 copy。
- 替代方案：继续 detached/frozen main worktree；copy 安装；直接 link 到开发工作区。
- 影响：已按授权把四个本地 runtime junction 重指到主 `main` 工作树、创建 feature 独立 worktree 并移除 obsolete detached worktree；merge 后同步本地 main 成为必要 closeout 步骤；runtime link 目标变更仍需当次明确授权。

## D-0013：contract v2 双栈消费（agents-md-authoring CR-0038 2c 验证对象）

- 状态：approved
- 日期：2026-12-14
- 批准证据：用户当次指令「查看issue。实现需求」，远端 issue #4 即需求来源；后续用户裁决拆分、D-0015 验收口径并于 2026-12-24 明确授权 PR-B push/CI/merge 流程，构成设计取舍与证据充分性批准证据。
- 决策：consumer 扩展为 protocol MAJOR `{1, 2}` 双栈，v1 路径行为字节级不变。v2 侧：按设计 §2.2 优先级链选择 protocol major（显式输入 > decision_log 申报+pin_ref > coverage pin > 默认 prefer-v2）；consumer 自实现协议原语（canonical hash、applies_when 三态、capability/mapping 优先级、分维度 completion 三态）并以 producer `test-vectors.json` 自检，最终 coverage 由 companion `validate_coverage.py` 独立重算交叉校验；draft 期 v2 消费仅限显式成对输入 artifact 路径与 skill-root，不从 artifact 位置反推、不探测 `contract-draft/`；profile opt-in 与 decision_log pin 证据由调用方申报，不发明解析器。同时最小调整 `test_skill_contract.py` 守卫 regex：豁免 `.json` 精确后缀（v2 协议强制文件名 `core.json` 是协议事实非治理项 id），属检查脚本契约变化，已在 CR-0002 披露。
- 替代方案：等待 v2 activation 后再建设（违反 issue 证据清单顺序）；直接调用 producer evaluate.py 而不自实现原语（削弱交叉验证，且骨架生成/补全装配仍需原语）；vendored 复制 v2 artifact 进本仓（形成第二份治理权威，违反既有边界）。
- 影响：`governance_contract.py` 扩展双栈分派与 v2 命令面；新增 `tests/test_governance_contract_v2.py` 与 test-vectors fixture；companion-skills reference 增加 v2 消费流程；证据清单（双栈对比、dogfooding）完成后向 ai-project-hub-sg/agents-md-authoring#57 或 issue #4 留言关联需当次授权。详细取舍见 `docs/changes/CR-0002.md`。

## D-0014：allowed roster 单一权威位置与机器治理数据分层

- 状态：approved
- 日期：2026-12-15
- 批准证据：用户当次指令「同意，执行」（含 `_meta`/数据行严格分离校验与两文档术语一致两条修正）；前置裁决链：Q1 修复方向排查后用户批准实施方案、路径与格式两轮确认。
- 决策：allowed roster 单一权威位置定为 `governance/identity-roster.jsonl`（JSONL 格式 v1）；任何文档不复制 roster 条目取值，AGENTS.md 约束区仅以指针引用。机器可读 layer-4 治理数据与散文文档分层，`governance/` 为该类数据目录权威；`authority-registry.json` 同迁。roster mutation_policy 为「增删须用户当次确认，并记录于 docs/GIT_GOVERNANCE.md 变更日志」（原文与文件 `_meta`、GIT_GOVERNANCE 规格节三处一致）。schema 变更纪律：元字段或数据字段集任何变更须同次完成 `_meta.version` 递增、GIT_GOVERNANCE 变更日志记录、verify.py 校验同步。格式规格权威文本见 GIT_GOVERNANCE「allowed roster 单一权威位置与格式规格」节，本记录不复制。
- 替代方案：roster 入 AGENTS.md 约束区外区域（layer-4 实例数据误入稳定规则层，且制造第二权威位置触发结构违规）；roster 留在 GIT_GOVERNANCE 散文表格（散文编辑污染、机器解析脆弱、下游 docs/ 站点生成场景有发布危害）；ad-hoc txt 行格式（自定义语法边角无规范兜底、spec 默认前缀全角冒号对确定性解析器是隐患）；`.config/`/`.agents/`/`.layer-4/` 目录（语义分别为工具配置/agent 工具配置/架构 taxonomy 泄漏，均错位）。
- 影响：`governance/` 目录建立（identity-roster.jsonl + authority-registry.json）；verify.py 增 `check_identity_roster` 检查（检查脚本契约变化，随 commit 披露）；GIT_GOVERNANCE 身份表平台 merge 行改为引用；约束区身份约定块补 roster 指针行（约束区变更，commit 摘要显式声明）。本决策履行 contract v2 pilot profile `allowed-roster-governance` 义务；「消费侧机器 artifact 推荐默认位置+JSONL roster」作为 2c 实证反馈上游未决问题 1。

## D-0015：CR-0002 现阶段验收口径采用 PR validation record + CI fixture tests

- 状态：approved
- 日期：2026-12-22
- 批准证据：用户当次裁决「cr-0002验收口径先按推荐的PR validation record + CI fixture tests 先往下推，有问题再来改。这个可以备注一下」。
- 决策：CR-0002 当前 2c consumer validation 证据采用固定 validation record + 现有 CI fixture/unit tests 口径：PR/CR 中必须记录 pinned upstream commit、core/profile/test-vector hash、执行命令、结果、终态和限制；现有 CI 负责防止 consumer 实现与入库 fixture 回归，不要求本轮新增 pinned upstream clone CI。若 PR 审核、上游反馈或后续事实表明该口径不足，再变更为更强的可复现 CI/artifact 方案。
- 替代方案：本轮即增加 pinned upstream clone/workflow 独立复现；只写“本地通过”不给 hash/命令/限制；把 gitignored tmp 证据原样入库。
- 影响：`docs/changes/CR-0002-validation.md` 成为本次 PR 审核证据入口；CI fixture tests 不声称独立复现真实上游 draft artifact；该决策不改变 upstream activation 标准，也不授权 issue 留言或关闭 issue #4。

## D-0016：多分支并行治理作为 ai-project-discovery 的可选能力

- 状态：approved
- 日期：2026-12-22
- 批准证据：用户当次裁决「多分支治理能力是本项目的能力，与上游无关。下游如果opt-in本项目。将可选获得多分支治理能力。需要**补 artifact，真正 covered**」。
- 决策：多分支并行治理是 `ai-project-discovery` 自己提供的可选编排/实现能力，不等待上游 v2 core/profile 另行定义。下游项目只有在显式 opt-in 后获得该能力；启用后实例化 `docs/BRANCHING.md`、`docs/branch-ownership.json` 和 integration queue。`ai-project-discovery` 本仓采用同一 artifact 集，目标是把 v1 `branch.parallel-governance` 从 missing 修复为真实 covered。v2 core 未枚举该维度时，coverage 以 `apd.parallel-development-governance` 记录在 `project_specific_extensions`，不冒充 core/profile obligation。
- 替代方案：把本仓 predicate 改判不适用；批准 waived；等待上游未来 profile；接受 v1 incomplete 到兼容窗口结束；复制 companion 整套通用 Git 治理权威进本 skill。
- 影响：建立 CR-0003、`references/parallel-development-governance.md`、`BRANCHING.template.md`、`branch-ownership.template.json`、本仓 `docs/BRANCHING.md` 与 `docs/branch-ownership.json`，并在 PROJECT_STATUS 嵌入 integration queue。该能力是实现/编排层能力，不取代 companion contract 的通用 Git/身份/transport 治理，也不硬编码 contract item registry；两者冲突时必须暂停并走变更控制。`docs/branch-ownership.json` 作为跨项目 branch-check 接口 artifact 和 v1 兼容路径，是 D-0014 `governance/` 分层原则的显式例外；该例外仅限此 registry。

## D-0017：roster 位置采用 registry 间接解析（零路径约束区）

- 状态：approved
- 日期：2026-12-24
- 批准证据：用户在拆分审核门对「是否在 commit 前采纳 roster/authority-registry 设计 refinement？」明确选择「只做零路径」。
- 决策：保留 D-0014 的 `governance/` 分层与 `authority-registry.json` 位置，不迁回 `docs/`；同时在 authority-registry 中新增 `identity-roster` 条目，作为 roster 具体路径的唯一机器可解析登记。AGENTS.md 约束区和 GIT_GOVERNANCE 规范节只承载行为规则与逻辑指针，不复制 roster 具体路径；agent 或未来机器执法机制必须经 registry 条目解析位置。历史决策、变更日志和 coverage 证据中的路径引用属于事实记录或证据定位，不作为规范值复制。因 registry 仍位于 `governance/`，v1 `info.single-authority` 的固定路径偏差继续显式披露，不伪造旧路径覆盖。
- 替代方案：完整对齐上游 CR-0039 形态并把 authority-registry 迁回 `docs/`（可消除 v1 固定路径偏差，但会推翻 D-0014 已批准分层的一部分并扩大重做范围）；保持当前多路径复制（单事实多点维护，失步风险高）。
- 影响：约束区身份约定块改为无具体机器路径措辞（约束区变更，commit 摘要显式声明）；`governance/authority-registry.json` 新增 `identity-roster` 条；GIT_GOVERNANCE 身份表与 roster 规范节改为逻辑指针；INFORMATION_AUTHORITY 登记 roster 实例数据归属；ARCHITECTURE 增补 `governance/` 实例数据层说明；`tools/verify.py` 改为经 registry 解析 roster 位置并强制 `identity-roster` 键存在（检查脚本契约变化，随 commit 披露）。

## D-0018：author-drift-guard 集成后续独立 PR

- 状态：approved
- 日期：2026-12-24
- 批准证据：用户在拆分审核门对「author-drift-guard conforming implementation 何时集成到 apd？」明确选择「后续独立PR」。
- 决策：当前身份治理 PR 与 CR-0002/CR-0003 PR 不纳入 author-drift-guard 集成；`identity-drift-enforcement` 在 CR-0002 evidence 中继续诚实记 `missing`，缺口性质为 apd 尚未部署/启用 conforming implementation。当前两 PR 之后，另建独立 CR/PR 评估并实施 `author-drift-guard.json`、hook/payload 安装、coverage 更新与 confirmation event 落库路径；hook 安装属于本机部署动作，必须另行当次授权。
- 替代方案：扩大当前身份治理 PR 立即集成（混入机器部署与新机制配置，扩大 review 面）；暂不决定且不承诺后续（缺口无限期悬空）。
- 影响：CR-0002 validation record 的 incomplete 不是实现仓 conformance 缺失；author-drift-guard runtime skill 的存在不等于 apd 项目实例已有机器强制层。后续集成不得预授权 push、hook 安装、roster mutation 或 decision_log 写入。

## D-0019：贡献者身份约束采用 strict device-local 表述

- 状态：approved
- 日期：2026-12-24
- 批准证据：用户在 consumer-adoption 多源头冲突盘点后，对展示的当前行与 strict device-local 候选行明确选择「strict device-local」。
- 决策：AGENTS 约束区身份行采用 strict device-local 表述：身份取值以 git config 现场查询为准；本机创作提交 author 应等于本机当前 git config 身份且与本机推送历史身份一致；roster 只是项目级合法性认可，不构成在本机使用许可、设备绑定或作者认证；不一致即暂停并询问。该 strict 要求是 apd 行为/流程层窄化；在 author-drift-guard hook/payload 集成前，不声称机器层已强制 strict device-local。
- 多源头冲突盘点：
  1. profile spec / upstream CR-0039：要求机制+指针、取值零硬编码；upstream 实例采用 device-local 严格红线。
  2. author-drift-guard consumer-adoption（2026-12-24 runtime 指南）：推荐 baseline 约束不写取值/机器路径，明确 baseline mismatch 与 roster 非设备绑定；strict device-local 可作为项目行为层窄化，但不得冒充 hook 已机器强制。
  3. apd D-0017 既有零路径行：无取值/路径硬编码，但“其他作者身份”未明确名单外、baseline 与 roster 内 wrong-device 三类边界。
  4. apd GIT_GOVERNANCE 原有表：本地普通提交 author 应与 repo-local 生效身份一致，政策语义已偏 strict。
  5. author-drift-guard legacy fallback：未安装 `author-drift-guard.json` 的项目只能用精确三枚举表达项目级 policy；strict device-local 行不是该 legacy 枚举措辞。由于 D-0018 已明确当前两 PR 不安装 hook/payload、不进入机器强制层，本 PR 不把它伪装成 legacy 机器可解析配置；后续集成 PR 必须在同次设计中处理 config 落位与 legacy/配置模式衔接。
  裁决：采用 strict device-local，因为它最准确表达 apd 既有本地身份政策；同时把 machine/baseline enforcement 边界写入 GIT_GOVERNANCE，不把未来机制能力提前宣称。
- 替代方案：保持 D-0017 零路径行（最小 churn 但语义不精确）；采用 consumer-adoption baseline（符合工具推荐但比 apd 本地身份政策弱）。
- 影响：AGENTS 约束区身份行变更（约束区变更，commit 摘要显式声明）；GIT_GOVERNANCE 增 strict device-local 行为红线说明与变更日志。verify.py/roster schema 不变；本决策不集成 author-drift-guard、不安装 hook、不写 author-drift-guard.json、不修改 roster。
