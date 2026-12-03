# PRODUCT_BASELINE

> 使用说明：本文件记录可点击 Demo 批准后的产品基线。Demo 必须可运行、可点击、使用模拟数据，并提供正常/空/加载/错误状态切换入口；静态图不能冒充 Demo。生成后删除本说明。

- 项目：`{{PROJECT_NAME}}`
- 基线版本：`{{BASELINE_VERSION}}`
- 日期：`{{DATE}}`
- 批准状态：`{{BASELINE_APPROVAL_STATUS}}`

## 运行方式

```bash
{{DEMO_START_COMMAND}}
```

- Demo 路径：`{{DEMO_PATH_OR_URL}}`
- 模拟数据位置：`{{MOCK_DATA_PATH}}`
- 状态切换入口：`{{STATE_SWITCH_ENTRY}}`

## 基线范围

| 页面/流程 | 结构 | 文案 | 交互 | 状态覆盖 | 对应设计稿 |
|---|---|---|---|---|---|
| `{{PAGE_OR_FLOW}}` | `{{STRUCTURE_BASELINE}}` | `{{COPY_BASELINE}}` | `{{INTERACTION_BASELINE}}` | `{{STATE_COVERAGE}}` | `{{DESIGN_REF}}` |

## 冻结规则

1. 后端/联调保持已批准的结构、视觉、文案、交互和正常/空/加载/错误状态。
2. 对基线的实质变化先建立 `docs/changes/CR-<id>.md` 并重开相应审核门。
3. 文件存在、自评通过、沉默或超时都不是批准。

## 验收映射

| 验收项 | Demo 证明 | 后续真实实现测试 |
|---|---|---|
| `{{ACCEPTANCE_ITEM}}` | `{{DEMO_EVIDENCE}}` | `{{REAL_TEST_MAPPING}}` |
