# CR-{{CR_ID}}：`{{CHANGE_TITLE}}`

> 使用说明：对已批准页面数量、核心流程、数据模型、权限、API、数据库、部署方式或基线交互/文案的实质变化使用本模板。创建 CR 本身不等于批准。生成后删除本说明。

- 状态：`proposed`（proposed / approved / rejected / superseded）
- 日期：`{{DATE}}`
- 提出者：`{{PROPOSER}}`
- 关联决策：`{{DECISION_REF_OR_NONE}}`

## 原因

`{{REASON}}`

## 原行为 / 新行为

| 项 | 原行为 | 新行为 |
|---|---|---|
| `{{CHANGE_ITEM}}` | `{{OLD_BEHAVIOR}}` | `{{NEW_BEHAVIOR}}` |

## 影响范围

| 范围 | 影响 |
|---|---|
| 文件/模块 | `{{FILES_MODULES_IMPACT}}` |
| 前端/后端/API | `{{STACK_IMPACT}}` |
| 数据/迁移/回滚 | `{{DATA_MIGRATION_ROLLBACK_IMPACT}}` |
| 测试/验收 | `{{TEST_IMPACT}}` |
| 已批准基线 | `{{BASELINE_IMPACT}}` |

## 需要重审的门

- `{{GATES_TO_REOPEN_OR_NONE}}`

## 批准证据

`{{APPROVAL_EVIDENCE_OR_PENDING}}`
