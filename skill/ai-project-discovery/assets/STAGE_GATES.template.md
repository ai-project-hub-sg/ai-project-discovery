# STAGE_GATES

> 使用说明：按项目类型选择审核门。任何“不适用”都必须写明理由和何时重新启用。生成后删除本说明。

- 项目：`{{PROJECT_NAME}}`
- 项目类型：`{{PROJECT_TYPE}}`
- 日期：`{{DATE}}`

## 阶段表

| 阶段 | 产物与验证 | 人工审核重点 | 进入条件 | 状态 |
|---|---|---|---|---|
| 发现/需求/架构 | `{{DISCOVERY_ARTIFACTS}}` | 范围、重大技术选择、阶段配置 | 用户确认 | `{{DISCOVERY_STATUS}}` |
| `{{GATE_2_NAME}}` | `{{GATE_2_ARTIFACTS}}` | `{{GATE_2_REVIEW_FOCUS}}` | `{{GATE_2_ENTRY_CONDITION}}` | `{{GATE_2_STATUS}}` |
| `{{GATE_3_NAME}}` | `{{GATE_3_ARTIFACTS}}` | `{{GATE_3_REVIEW_FOCUS}}` | `{{GATE_3_ENTRY_CONDITION}}` | `{{GATE_3_STATUS}}` |
| 测试/审查/发布检查 | `{{FINAL_ARTIFACTS}}` | 验收结果、高风险项、启动/回滚 | 前一阶段批准 | `{{FINAL_STATUS}}` |

## 裁剪表

| 阶段/机制 | 状态 | 理由 | 何时重新启用 |
|---|---|---|---|
| `{{EXCLUDED_GATE}}` | 不适用 | `{{EXCLUDED_REASON}}` | `{{EXCLUDED_REACTIVATE_CONDITION}}` |

## 审核规则

1. 只有用户明确批准才算批准；文件存在、自评通过、沉默、超时都不是批准。
2. 批准后更新 `docs/PROJECT_STATUS.md` 和 `docs/DECISIONS.md`。
3. 产物实质变化时，评估原批准是否仍适用；影响已批准基线时建立 `docs/changes/CR-<id>.md`。
4. 每阶段结束输出一页以内 Review Packet 并停在人工门。
