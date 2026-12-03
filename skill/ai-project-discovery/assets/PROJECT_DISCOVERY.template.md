# PROJECT_DISCOVERY

> 使用说明：把 `{{PROJECT_NAME}}`、`{{DATE}}` 和所有占位符替换为项目事实。无法确认的内容保留在“待确认”，不要编造。生成后删除本说明。

- 项目：`{{PROJECT_NAME}}`
- 发现日期：`{{DATE}}`
- 任务类型：`{{TASK_TYPE}}`（首次建项 / 工作流改版 / 沿既有阶段继续 / 单次维护）

## 1. 输入与证据

| 证据 | 路径/来源 | 结论 | 置信度 |
|---|---|---|---|
| 用户目标 | `{{USER_GOAL_SOURCE}}` | `{{USER_GOAL_SUMMARY}}` | 高/中/低 |
| README/文档 | `{{DOC_EVIDENCE_PATHS}}` | `{{DOC_FACTS}}` | 高/中/低 |
| Git 状态/历史 | `{{GIT_EVIDENCE}}` | `{{GIT_FACTS}}` | 高/中/低/不适用 |
| 代码/配置 | `{{CODE_EVIDENCE_PATHS}}` | `{{CODE_FACTS}}` | 高/中/低 |
| 测试/CI | `{{TEST_CI_EVIDENCE}}` | `{{TEST_CI_FACTS}}` | 高/中/低/不适用 |
| 分发/版本 | `{{DISTRIBUTION_VERSION_EVIDENCE}}` | `{{DISTRIBUTION_VERSION_FACTS}}` | 高/中/低/不适用 |

## 2. 事实 / 推断 / 建议 / 待确认

### 事实（高置信度）

1. `{{FACT_1}}`
2. `{{FACT_2}}`

### 推断（注明依据）

1. `{{INFERENCE_1}}`（依据：`{{INFERENCE_1_EVIDENCE}}`，置信度：高/中/低）

### 建议

1. `{{RECOMMENDATION_1}}`

### 待确认

1. `{{OPEN_QUESTION_1}}`

## 3. 技术判断

| 项 | 结论 | 证据 | 置信度 | 是否保持/变更 |
|---|---|---|---|---|
| 语言/版本 | `{{LANGUAGE_VERSION}}` | `{{LANGUAGE_EVIDENCE}}` | 高/中/低 | `{{LANGUAGE_DECISION}}` |
| 框架/入口 | `{{FRAMEWORK_ENTRY}}` | `{{FRAMEWORK_EVIDENCE}}` | 高/中/低 | `{{FRAMEWORK_DECISION}}` |
| 构建/启动 | `{{BUILD_RUN}}` | `{{BUILD_EVIDENCE}}` | 高/中/低 | `{{BUILD_DECISION}}` |
| 持久化 | `{{PERSISTENCE_DECISION}}` | `{{PERSISTENCE_EVIDENCE}}` | 高/中/低/不适用 | `{{PERSISTENCE_FOLLOWUP}}` |
| 前端复杂度 | `{{FRONTEND_COMPLEXITY}}` | `{{FRONTEND_BASIS}}` | 高/中/低/不适用 | `{{FRONTEND_IMPACT}}` |
| 分发/版本/发布 | `{{DISTRIBUTION_VERSION_DECISION}}` | `{{DISTRIBUTION_VERSION_EVIDENCE_DETAIL}}` | 高/中/低/不适用 | `{{VERSIONING_FOLLOWUP}}` |

## 4. 项目类型与审核门

- 项目类型：`{{PROJECT_TYPE}}`
- 适用审核门：`{{APPLICABLE_GATES}}`
- 显式裁剪：`{{EXCLUDED_GATES_AND_REASONS}}`

详细阶段表写入 `docs/STAGE_GATES.md`；裁剪理由同步写入 `docs/PROJECT_STATUS.md` 或决策文档。

## 5. 风险

| 风险 | 影响 | 缓解 | 状态 |
|---|---|---|---|
| `{{RISK_1}}` | `{{RISK_1_IMPACT}}` | `{{RISK_1_MITIGATION}}` | open/closed |
