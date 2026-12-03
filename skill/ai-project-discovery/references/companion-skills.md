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
- 当前 Git 状态、远端、分支、历史身份、CI 事实或未知项。
- 用户明确批准的 Git/身份/署名/传输/保护政策。
- 适用审核门、裁剪理由和下一人工门。
- 分发/安装/公开/长期维护事实，以及是否需要版本号、tag、release、CHANGELOG 或兼容承诺。
- 需要机器检查的治理风险。

## 5. 治理覆盖矩阵

首次建项或工作流改版交给用户审核前，必须逐项核对以下治理覆盖。状态只能是 `covered`、`not applicable`、`missing`、`companion unavailable` 之一；`not applicable` 必须有理由和重新启用条件。生成目标项目时使用 `assets/GOVERNANCE_COVERAGE.template.md` 作为核对表，不把本参考复制成第二套治理规则。

| 治理项 | 默认要求 | 发现层必须交接的事实 |
|---|---|---|
| AGENTS 与文档权威 | 长期维护项目默认需要 | 项目类型、文档数量、既有规则、冲突事实 |
| Git 身份/署名/远端传输 | 只要会提交/推送就需要 | 当前 git config、历史作者、SSH alias、remote、用户批准边界 |
| commit 规范 | 只要会提交就需要 | 既有 commit 风格、语言、机器检查现状 |
| 分支/PR/CI | 会协作或保护 main 时需要 | 当前分支、远端保护、CI 配置、merge 授权 |
| 信息权威/registry | 多文档或长期维护项目推荐 | 文档数量、重复事实、失步风险 |
| secrets/安全 | 有凭据、外部服务、安装脚本或供应链下载时需要 | 秘密入口（不记录值）、外部服务、安装/下载行为 |
| 许可证/分发合规 | 公开、分发或第三方复用时需要 | public/private、分发方式、许可证偏好、only/or-later |
| 版本/tag/release/CHANGELOG | 公开、分发、安装、库/CLI/skill 或长期维护项目默认需要 | 是否有用户/下游、兼容性承诺、发布节奏、当前 VERSION/tag/package metadata |
| 安装/部署边界 | 有安装脚本、服务或部署时需要 | 安装目标、覆盖风险、部署/回滚事实 |

版本治理是最常被遗漏的一项：不能因为项目“还小”就静默省略。只有一次性、不公开、不分发、不安装且无下游消费者的项目，才可能标记 `not applicable`；该裁剪必须显式写出并由用户批准。

## 6. 版本与失步风险

Companion contract 是行为契约，不是版本锁定。若宿主无法确认 `agents-md-authoring` 版本，应记录“版本未知”，不得声称已遵循某个具体版本。若发现 companion 规则更新，本 skill 应优先引用而不是复制。
