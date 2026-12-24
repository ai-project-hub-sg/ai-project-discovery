# 可选多分支并行治理能力

本参考定义 `ai-project-discovery` 自己提供的可选治理能力：当项目可能出现多条 feature/fix 线并行推进时，帮助下游项目显式 opt-in、实例化分支治理 artifact，并把该选择记录进治理覆盖证据。它不是所有项目的默认要求，也不等待上游 contract/profile 另行定义后才存在。

## 1. 层定位与边界

1. 本能力属于发现/编排层的**可选实现能力**：发现并行开发风险、询问用户是否启用、生成 artifact、提示审核与集成顺序。
2. 它不取代 `agents-md-authoring` 的通用 Git/commit/身份/远端传输治理，也不重新枚举 companion contract。contract item 仍必须由 consumer 动态枚举。
3. 当 companion contract 对当前项目动态枚举出相关多分支治理义务时，本能力生成的 artifact 可以作为该义务的覆盖证据；两者冲突时暂停并走变更控制，不得平均出一套第三规则。
4. 当 v2 core 不枚举该维度时，已启用能力不得静默消失；按本参考第 7 节记录为 `project_specific_extensions`。该扩展是项目实例选择，不冒充 core/profile obligation。

## 2. 何时向用户提供 opt-in

发现到下列任一事实时，应在 Review Packet 中询问是否启用：

- 同时存在或计划存在多条 active feature/fix 分支、worktree 或 agent 工作线。
- 多贡献者、多 agent 或人机混合推进，可能并发修改共享治理文件。
- main 前进后其他分支需要明确同步顺序，或曾发生旧基线返工/冲突。
- 用户明确要求分支写入边界、integration queue 或 open-main-PR gate。

确认项目实际为串行单 feature、main 只被动同步时，不得为了提高覆盖率而虚构并行风险；可记录为不适用或未启用。

## 3. opt-in 决策要求

启用必须是显式决策，不得从“使用了 feature branch”自动推导。决策记录至少包含：

- 启用范围：仅本仓自我治理，还是下游生成默认提供该选项。
- 批准证据：用户当次回答或已批准 CR/D 编号。
-  revisit 触发条件：例如贡献者数量变化、并行线取消、工件路径调整。
- 是否要求机器检查仅作本地验证，还是进入 CI/PR gate。

未 opt-in 的项目不得生成 ownership registry 充当既成事实；已 opt-in 的项目也不得把 registry 写成从未批准的永久状态。

## 4. 标准 artifact 集

启用后最少实例化三类 artifact：

| artifact | 推荐位置 | 作用 |
|---|---|---|
| 分支治理政策 | `docs/BRANCHING.md` | 分支角色、open-main-PR gate、main freshness、共享文件例外、merged 分支清理 |
| 写入 ownership registry | `docs/branch-ownership.json` | 机器可读地登记 active 分支允许写入的路径与例外 |
| integration queue | `docs/PROJECT_STATUS.md` 内小节，或单独 `docs/INTEGRATION_QUEUE.md` | 哪条分支先进 main、当前阻塞、main 前进后的同步责任 |

推荐模板：`assets/BRANCHING.template.md` 与 `assets/branch-ownership.template.json`。模板只是实例化起点；必须替换为项目事实，不得保留占位符。

## 5. ownership registry schema v1

`docs/branch-ownership.json` 是跨项目 branch-check 接口 artifact，因此默认放在 `docs/`；它是本能力对 v1 兼容路径与下游可复制检查接口的显式例外，不改变项目把其他内部机器治理数据放入 `governance/` 的分层原则。其顶层结构：

```json
{
  "version": 1,
  "branches": {
    "feat/example": {
      "status": "active",
      "write": ["src/**", "docs/example.md"],
      "notes": "为何该分支拥有这些路径"
    }
  },
  "exceptions": [
    {
      "branch": "feat/example",
      "path": "docs/PROJECT_STATUS.md",
      "reason": "integration closeout 需要更新状态",
      "remove_when": "对应 PR 合并后"
    }
  ]
}
```

规则：

1. `version` 必须为 `1`；`branches` 为对象，`exceptions` 为数组。
2. 分支状态只允许 `active` / `integrated` / `inactive`；只有 active 分支参与并行写入边界。
3. `write` 使用相对 POSIX path glob；不得使用绝对路径、反斜杠或 `..`。
4. 两个 active 分支的 write pattern 不得重叠；确需共享的文件不写入长期 ownership，而用带 `reason` 和 `remove_when` 的短期 exception。
5. exception 是例外不是第二 ownership 表；必须能在 integration closeout 时删除。

## 6. 运行规则

1. 开始或继续 feature 工作前，先看 integration queue 与 open main PR；存在无关 open main PR 时暂停新并行工作。
2. main 合并前进后，active 分支必须先同步最新 main，再继续写或发起 PR。
3. active feature 分支只写 registry 登记路径或短期 exception；fix/chore 分支不得抢占 active feature 已登记路径。
4. 共享治理文件（例如决策、状态、Git/CI 治理、workflow、检查脚本）默认不属于任何长期 feature；只有明确 exception 或 integration closeout 可以修改。
5. PR 合并后把分支状态改为 `integrated`，删除过期 exception，并按项目政策清理分支/worktree。

机器检查可以用项目自写脚本、CI 服务或 companion 提供的参考实现；无论用哪种，都必须项目化路径、分支名、远端查询和失败语义。无法现场查询 open PR 时，本地检查可以警告跳过，但 CI/PR gate 不得静默视为通过。

## 7. coverage 记录方式

- v1 coverage：如果 companion contract 动态枚举出相关义务，按该 contract 的要求把上述 artifact 作为证据；不要在本 skill 内复制或硬编码 contract item registry。
- v2 coverage：core 未枚举该维度时，在 `project_specific_extensions` 记录：

```json
{
  "id": "apd.parallel-development-governance",
  "status": "covered",
  "evidence": [
    {"type": "decision", "value": "docs/DECISIONS.md D-<id>", "note": "用户 opt-in 批准证据"},
    {"type": "target_path", "value": "docs/BRANCHING.md", "note": "分支治理政策"},
    {"type": "target_path", "value": "docs/branch-ownership.json", "note": "active 分支写入 ownership"},
    {"type": "target_path", "value": "docs/PROJECT_STATUS.md#integration-queue", "note": "integration queue"}
  ],
  "notes": "ai-project-discovery optional capability schema v1；不属于 core/profile obligation"
}
```

`status` 使用与 coverage 相同的审慎语义：`covered` 只在 artifact 真实存在且内容项目化后使用；未启用不是 `waived`，通常不记录扩展或在 notes 中说明未启用。

## 8. Review Packet 披露

启用或变更该能力时，Review Packet 必须说明：

1. 触发事实与 opt-in 证据。
2. 生成的 artifact 路径、active 分支、exception 列表。
3. 机器检查是否运行；open PR/远端状态是否为现场查询。
4. integration queue 中下一分支，以及 main 前进后的同步责任。
