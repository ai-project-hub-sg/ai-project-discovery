# CR-0002 validation record

- 记录日期：2026-12-22；2026-12-24 复核并更新 author-drift-guard 状态、roster 零路径 refinement、upstream CR-0039 后 artifact re-enumeration 与 PR-A merge 后同步状态
- 状态：`approved` 作为本轮 PR 审核证据；验收口径由 D-0015 与用户 2026-12-24 PR-B 交付授权确认，CI/merge 结果仍以 GitHub 外部事实为准
- 验收口径决策：D-0015——本轮采用 **PR validation record + CI fixture/unit tests**；有问题再升级为 pinned upstream 可复现 CI/artifact。

## 1. pinned inputs

| 输入 | pin |
|---|---|
| 本仓验证基线 | PR #6 merge commit `4ed959a3ffba0cc968e2d2d967f5b4d99b50d6e6`；PR-B commit 已 rebase 到该 main 快照。为避免自指，本文不记录自身 commit hash；精确 head、PR 与 CI 状态以 GitHub 现场查询为准 |
| upstream `agents-md-authoring` commit | 当前 pin `fe6d61f0676e6d2967e70dd4fb27b1cff122cc49`（CR-0039 阶段 1 merge）；原始 pin `67482dff48ab637df16e3d2d71a98c6966755f3c`。2026-12-24 upstream 先到 `276cc051ce16f64080e714091705dbfc2c04faff` 且 artifact hash 未变，随后 PR #69/#70 使 profile `1.0.0→1.0.1`；已复核该 diff 仅 description 重字笔误修正与 PATCH 版本递增，spec prose hash 不变，并据此重枚举 |
| v1 contract | version `1.6.0`；SHA-256 `b4cacb2b8fc1a61f7155fa787f77b1211e7e15eb55275908731b300e3b801930` |
| v2 core draft artifact | version `2.0.0`；SHA-256 `d6430e85142a48b0b67e7f6a2c59b0f8a0c1697adda50c729b5e1847d3393293` |
| pilot profile `git-identity-governance` | version `1.0.1`；SHA-256 `fb4f174a738695703658b7b59f8cad78bf85488447d345f651632696f1e13313`；spec SHA-256 `4292304f49af43267921d9b57a51295950e6ba03bac6b45d9766dadfffbb7f1c` |
| v2 test vectors | SHA-256 `68feabed2e3dd62741506060543c7a9d741adcc18161eb76f949ebc8e0cfe18c`；本仓 fixture 与 upstream artifact 字节一致 |

本文不记录本机绝对路径。命令中的 `<apd-repo>`、`<producer-repo>`、`<companion-skill-root>` 是逻辑占位符；hash 与 commit 是 artifact identity。

## 2. 执行结果

| 证据项 | 命令/方式 | 结果 |
|---|---|---|
| 仓库统一验证 | `cd <apd-repo> && uv run python tools/verify.py` | 通过；含 authority registry、identity roster（经 registry 条目间接解析）、branch ownership registry、Markdown links、secrets、workflow、uv lock、version、安装脚本语法 |
| 单元/契约测试 | `cd <apd-repo> && uv run python -m unittest discover -s tests -v` | 通过：94 tests |
| v2 协议原语 selftest | `governance_contract.py selftest-v2 --v2-core <producer-repo>/contract-draft/v2/core.json --companion-root <companion-skill-root>` | 通过：43/43（tri_state 15、completion 12、compat 7、mapping 5、hash 4）；slug/normativity 归 producer `validate_core.py` 维度 |
| fixture 防漂移 | 比较 `tests/fixtures/contract-v2/test-vectors.json` 与 upstream `contract-draft/v2/test-vectors.json` 原始字节 | 字节一致，SHA-256 均为 `68feabed…cfe18c` |
| v1 coverage 校验 | `validate-coverage tmp/v2-evidence/coverage-v1.json`（显式 v1 contract） | companion validator 通过；completion `complete` |
| v2 apd coverage 校验 | `update-completion` 后 `validate-coverage tmp/v2-evidence/coverage-v2-apd.json`（成对显式输入 draft core + companion root） | companion validator 通过；core `complete`；profile `incomplete`，唯一缺口 `identity-drift-enforcement` |
| v2 agents-md-authoring coverage 校验 | `validate-coverage tmp/v2-evidence/coverage-v2-ama.json`（同上） | companion validator 通过；core `complete`；profile `incomplete`，唯一缺口 `identity-drift-enforcement`（上游 CR-0039 后其余三项已覆盖） |
| Markdown 渲染 | `render-coverage` 分别渲染 v1/v2 apd/v2 ama coverage | 三份渲染成功 |

2026-12-24 复核：上述 verify、94 tests、selftest-v2 43/43、v1/v2 coverage validate/render 与 diff check 已按当前工作区重跑并通过。upstream main 前进到 `fe6d61f` 后，profile `1.0.0→1.0.1` 曾触发 fail-closed hash 检查；已复核 diff（仅 description 重字笔误修正与 PATCH 版本递增，spec prose hash 不变）并重枚举 coverage，validate/render 再次通过。

2026-12-24 PR-A merge 后同步复核：PR-B 已 rebase 到 PR #6 merge commit `4ed959a`；rebase 本身未改变文件树，consumer 代码、测试与 fixture 与已验证快照一致。同步/状态收尾后 `uv run python tools/verify.py` 与 94 tests 再次通过；精确 PR-B head、PR 与 CI 状态以 GitHub 外部事实为准。

## 3. coverage 终态摘要

### apd v1

- completion：`complete`。
- `branch.parallel-governance`：`covered`。证据为 D-0016、`docs/BRANCHING.md`、`docs/branch-ownership.json`、`PROJECT_STATUS` 嵌入 integration queue、verify.py registry schema 检查。
- `info.single-authority`：`covered`，但存在一项**固定路径偏差披露**：v1 contract 记载 `docs/authority-registry.json`；D-0014 已把机器可读 layer-4 治理数据迁到 `governance/authority-registry.json`，D-0017 明确保留该位置并仅做 roster 零路径 refinement。coverage 不按旧路径伪造 artifact，而是按实质 artifact + 显式迁移决策记录覆盖。该等效证据解释已由用户 2026-12-24 PR-B 交付授权确认；若后续 upstream 或独立 reviewer 不接受该解释，应另行裁决而不是回写伪造旧路径。

### apd v2

- core completion：`complete`。
- profile `git-identity-governance` completion：`incomplete`；唯一 missing 是 `identity-drift-enforcement`。
- 该 missing 不是 consumer validation 失败。2026-12-15 审核时它曾是 layer-3 mechanism conformance 缺口；2026-12-23 author-drift-guard `0.1.0` 已形成 self-assessed conforming 证据链。2026-12-24 现场复查 apd 仍未安装 hook/payload、仓库根无 `author-drift-guard.json`；D-0018 已明确当前两 PR 不集成，后续独立 PR 再评估/实施。因此当前 missing 的准确含义是 **apd 项目实例尚未部署/启用 conforming implementation**。
- `project_specific_extensions` 记录 `apd.parallel-development-governance=covered`；该扩展不属于 v2 core/profile obligation，不影响 core/profile completion。

### agents-md-authoring v2 dogfooding

- core completion：`complete`。
- profile completion：`incomplete`；唯一 missing 是 `identity-drift-enforcement`。upstream CR-0039 阶段 1 已覆盖 `identity-value-hygiene`、`allowed-roster-governance`、`drift-confirmation-recording`；剩余缺口的性质是 D-0047 project_custom 人工桥不满足 §6 conformance（inert config 不构成机器强制），属 upstream 仓自身治理决策，不由本仓修复或代偿。

## 4. 本地证据 artifact pin

原始 evidence 仍位于 gitignored `tmp/v2-evidence/`；按 D-0015 不原样入库。以下 hash 固定当次本地 artifact identity，供审核者需要时现场比对：

| artifact | SHA-256 |
|---|---|
| `coverage-v1.json` | `26f18913af0c7a0793aed3b869ca66c229cdfbdbc0eee56efa2a27bcbd457e4e` |
| `coverage-v2-apd.json` | `eb52e8102139eb909ca2a7a722d38f8dba48eef04f2daa1d1fcd629f69f0420d` |
| `coverage-v2-ama.json` | `e153d2aee40e0cc5b9743753ad705d87c43893900eb133882b42d7d0e6f918fc` |

## 5. 口径限制

1. 现有 CI 不 clone upstream pinned draft artifact；CI 验证 consumer 实现、入库 fixture、模板与仓库质量。真实 upstream draft 的 dogfooding 证据由本 validation record 固定 commit/hash、命令、结果和限制构成。
2. upstream draft artifact 一旦变化，version/hash fail-closed 规则要求重新枚举；本记录不声称覆盖未来 upstream 版本。
3. open-main-PR 与 main freshness 是外部可变事实，不能由仓库内静态文本证明；多分支治理能力 disclosure 要求继续开发/PR 前现场查询或用 CI gate 查询。
4. 本记录不授权关闭 issue #4、不授权在 upstream issue/tracking 留言，也不把 author-drift-guard 的 self-assessed conformance 当作 apd 已部署/启用证据。
5. 若 reviewer 或 upstream 认为“PR validation record + CI fixture tests”不足，应按 D-0015 的 revisit 条款升级为 pinned upstream 可复现 CI/artifact，而不是把本记录解释为永久充足标准。
6. 2026-12-23 upstream D-0043 已把 consumer validation 从 activation 阻塞前置降为平行验证轨道；本记录仍是 CR-0002/issue #4 的 consumer validation 证据，但不再应被表述为 upstream activation 的 blocking gate。

## 6. 本轮结论

在 D-0015 批准的口径下，CR-0002 的四项 issue 证据已经形成可审核记录：v2 发现/解析、43/43 test vectors、本仓 v1/v2 双栈对比、apd 与 upstream 仓 dogfooding。剩余最关键缺口是 apd 尚未部署/启用已具备 self-assessed conformance 证据的 author-drift-guard；D-0018 已明确该集成走后续独立 PR，当前不通过纸面修改 apd coverage 来凑绿。
