# BRANCHING

本文件是 `ai-project-discovery` 仓库多分支并行治理政策的权威文本。机器可读写入边界见 `docs/branch-ownership.json`；实时 integration queue 嵌入 `docs/PROJECT_STATUS.md` 的「集成队列」小节，不另建 `docs/INTEGRATION_QUEUE.md`。

- 默认分支：`main`
- opt-in 证据：`docs/DECISIONS.md` D-0016 与 `docs/changes/CR-0003.md`
- 当前 active feature：`feat/contract-v2-consumer`

## 1. 分支角色

| 分支/工作线 | 角色 | 写入边界 |
|---|---|---|
| `main` | 集成结果、runtime link 锚点和受保护基线 | 不接受直接功能写入；只接受经人工审核、CI 与 PR 的合并 |
| `feat/contract-v2-consumer` | contract v2 consumer 与可选多分支治理能力开发线 | 见 `docs/branch-ownership.json` |
| `feat/identity-governance` | 本仓身份治理整改的短生命周期修复线（拆分后使用） | 不得写 active feature 登记的 ownership 路径 |

主 `main` 工作树只做 fast-forward/同步和 runtime 锚定，不作为独立开发线。feature/fix 工作在独立 worktree 中推进。

## 2. 并行门禁

1. 开始或继续 feature 工作前，先查看 `PROJECT_STATUS` 的 integration queue 和以 `main` 为目标的 open PR；存在无关 open PR 时，暂停新的并行 feature 工作。
2. `main` 前进后，active 分支必须先同步最新 `main`，再继续写、push 或发起 PR。
3. active feature 分支只写 ownership registry 登记的路径或短期 exception。
4. fix/chore 分支不得修改 active feature 分支已登记的 ownership 路径。
5. 共享治理文件（`AGENTS.md`、`docs/DECISIONS.md`、`docs/PROJECT_STATUS.md`、`docs/GIT_GOVERNANCE.md`、CI workflow、`tools/verify.py` 等）默认不属于任何长期 feature。确需修改时，必须在 registry 中登记带 `reason` 与 `remove_when` 的 exception，或处于明确 integration closeout。

## 3. integration queue

实时顺序、当前阻塞和下一动作以 `docs/PROJECT_STATUS.md#集成队列` 为准。固定规则：

- 同一时刻最多一个以 `main` 为目标的 integration PR 进入最终审核/合并窗口。
- 前一个 PR 合并且 main quality check 通过后，下一分支同步 main，再进入自己的最终审核/合并窗口。
- 身份治理整改先于 consumer/多分支治理能力线集成；consumer 线合并前必须基于包含身份治理整改的最新 main 重新验证。
- 合并后把对应分支在 ownership registry 中标为 `integrated`，删除过期 exception。

## 4. ownership registry 使用

registry 位置：`docs/branch-ownership.json`，schema v1 规则见 `skill/ai-project-discovery/references/parallel-development-governance.md`。该文件是跨项目 branch-check 接口 artifact 和 v1 兼容路径；它是 D-0014 `governance/` 分层原则的显式例外，不表示其他内部机器治理数据应回流 `docs/`。

- 新增 active feature 分支前，先登记写入边界和目的。
- exception 必须有 `reason` 与 `remove_when`，不得变成永久第二 ownership 表。
- 两个 active 分支不得登记重叠 write pattern；确需协作同一区域时，明确先后集成顺序。
- 当前拆分过渡期允许 registry 记录计划中的 `feat/identity-governance` 顺序，但它不表示该远端分支已经存在；实际存在性以 git/GitHub 现场查询为准。

## 5. 机器检查边界

当前仓库机器检查覆盖两层：

1. `tools/verify.py` 验证 `docs/branch-ownership.json` schema v1、active ownership 不重叠和 exception 必要字段。
2. CI/unittest 验证模板、reference 与 artifact 链接关系。

完整写入边界、main freshness 与 open-main-PR gate 需要基于 git diff 和远端现场状态执行；它们不能被仓库内静态文本证明。需要强制时使用项目化后的 ownership/freshness/open-PR 检查脚本或等价 CI 服务。无法现场查询 open PR 时，本地检查只能警告跳过，CI/PR gate 不得把未查询当作通过。

## 6. 合并后清理

1. 确认 main quality check、runtime link 和必要验收 closeout。
2. 更新 integration queue 与 ownership registry 状态。
3. 删除已合并分支/worktree 需要当次明确授权；本文件不自动授权分支删除。
