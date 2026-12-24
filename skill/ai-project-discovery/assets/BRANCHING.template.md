# BRANCHING

> 使用说明：仅在项目显式 opt-in 多分支并行治理能力后实例化。把所有占位符替换为项目事实；生成后删除本说明。若项目实际串行单线推进，不要创建本文件制造虚假并行治理。

- 项目：`{{PROJECT_NAME}}`
- 默认分支：`{{MAIN_BRANCH}}`
- opt-in 证据：`{{OPT_IN_EVIDENCE}}`
- integration queue 位置：`{{INTEGRATION_QUEUE_LOCATION}}`

## 1. 分支角色

| 分支/工作线 | 角色 | 允许写入边界 | 当前状态 |
|---|---|---|---|
| `{{MAIN_BRANCH}}` | 集成结果与受保护基线 | 只接受经审核、CI 与 PR 的合并；不接受直接功能写入 | 受保护 |
| `{{FEATURE_BRANCH}}` | `{{FEATURE_PURPOSE}}` | 见 `docs/branch-ownership.json` | `{{FEATURE_STATUS}}` |

## 2. 并行门禁

1. 开始或继续 feature 工作前，先查看 integration queue 和以 `{{MAIN_BRANCH}}` 为目标的 open PR；存在无关 open PR 时暂停新并行工作。
2. `{{MAIN_BRANCH}}` 前进后，active 分支必须先同步最新 `{{MAIN_BRANCH}}`，再继续写、push 或发起 PR。
3. active feature 分支只写 `docs/branch-ownership.json` 登记的路径或短期 exception。
4. fix/chore 分支不得修改 active feature 分支已登记的 ownership 路径。
5. 共享治理文件（决策、状态、Git/CI 治理、workflow、检查脚本）默认不属于长期 feature；确需修改时必须登记带截止条件的 exception 或处于 integration closeout。

## 3. integration queue

实时顺序不复制在本文件；权威位置是 `{{INTEGRATION_QUEUE_LOCATION}}`。本文件只固定规则：

- 同一时刻最多一个以 `{{MAIN_BRANCH}}` 为目标的 integration PR 进入最终审核/合并窗口。
- 前一个 PR 合并且 main quality check 通过后，下一分支同步 main，再进入自己的最终审核/合并窗口。
- 合并后把对应分支在 ownership registry 中标为 `integrated`，删除过期 exception。

## 4. ownership registry 使用

registry 位置：`docs/branch-ownership.json`。

- 新增 active feature 分支前，先登记写入边界和目的。
- exception 必须有 `reason` 与 `remove_when`，不得变成永久第二 ownership 表。
- 两个 active 分支不得登记重叠 write pattern；确需协作同一区域时，明确先后集成顺序。

## 5. 机器检查边界

本项目使用：`{{MACHINE_CHECK_APPROACH}}`。

无论使用项目脚本、CI 服务还是 companion 参考实现，都必须项目化路径、分支名、远端查询和失败语义。无法现场查询 open PR 时，本地检查可以警告跳过；CI/PR gate 不得把未查询当作通过。

## 6. 合并后清理

1. 确认 main quality check 与 runtime/验收 closeout。
2. 更新 integration queue 与 ownership registry 状态。
3. 按项目授权删除已合并分支/worktree；分支删除不属于本文件自动授权。
