# PROJECT_STATUS

> 使用说明：本文件是阶段、验证快照、远端配置事实和未决事项的权威位置；不要把稳定规则写在这里。生成后删除本说明。

## 状态快照

| 字段 | 值 |
|---|---|
| 快照时间 | `{{DATE}}` |
| 阶段 | `{{CURRENT_STAGE}}` |
| 状态 | `{{STAGE_STATE}}`（进行中 / 待审核 / 已批准 / 阻塞） |
| 当前分支/远端 | `{{BRANCH_REMOTE_STATE}}` |
| 允许修改范围 | `{{ALLOWED_WRITE_SCOPE}}` |
| 下一门 | `{{NEXT_GATE}}` |

## 批准快照

| 批准对象 | 用户 | 日期 | 批准内容 | 证据 |
|---|---|---|---|---|
| `{{APPROVAL_OBJECT_OR_NONE}}` | `{{APPROVER_OR_NONE}}` | `{{APPROVAL_DATE_OR_NONE}}` | `{{APPROVAL_SCOPE_OR_NONE}}` | `{{DECISION_REF_OR_NONE}}` |

文件存在、自评通过、沉默或超时都不是批准；新批准同时写入 `docs/DECISIONS.md`。

## 验证快照

| 时间 | 命令/检查 | 结果 | 限制 |
|---|---|---|---|
| `{{VERIFY_TIME}}` | `{{VERIFY_COMMAND}}` | `{{VERIFY_RESULT}}` | `{{VERIFY_LIMITATION}}` |

未运行的检查必须写“未运行 + 原因”；不得把 CI 结果自指写回仓库。

## 未决事项

1. `{{OPEN_ITEM_1}}`

## 不适用项

| 项 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| `{{NOT_APPLICABLE_ITEM}}` | 不适用 | `{{NOT_APPLICABLE_REASON}}` | `{{REACTIVATE_CONDITION}}` |
