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
- 需要机器检查的治理风险。

## 5. 版本与失步风险

Companion contract 是行为契约，不是版本锁定。若宿主无法确认 `agents-md-authoring` 版本，应记录“版本未知”，不得声称已遵循某个具体版本。若发现 companion 规则更新，本 skill 应优先引用而不是复制。
