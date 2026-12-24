# ARCHITECTURE

## 1. 总体架构

仓库采用两层 companion 架构：

| 层 | 归属 | 职责 |
|---|---|---|
| 治理层 | `agents-md-authoring` | AGENTS 结构、稳定/易变分离、文档权威、Git/commit/身份/远端传输、版本/tag/release 治理、约束区 mutation、机器检查原则 |
| 发现/编排层 | 本仓库 `ai-project-discovery` | 项目事实发现、项目类型判断、审核门选择、角色/委派编排、Review Packet 流程、可选多分支并行治理编排 |

本仓库不复制治理层规则全文；它作为 governance contract consumer 读取 companion 的 `governance-contract.json`，逐项枚举治理项并在缺失、歧义、不兼容或 hash/version drift 时停止治理生成并报告。

## 2. 目标目录结构

```text
ai-project-discovery/
├── AGENTS.md
├── README.md
├── LICENSE
├── VERSION
├── CHANGELOG.md
├── install.ps1
├── install.sh
├── pyproject.toml
├── uv.lock
├── .github/workflows/quality.yml
├── docs/
│   └── changes/
├── governance/
├── skill/ai-project-discovery/
│   ├── SKILL.md
│   ├── assets/
│   ├── references/
│   └── scripts/
│       ├── agency_agents.py
│       └── governance_contract.py
├── tests/
├── tools/verify.py
├── tools/check_version.py
└── archive/project-discovery/
```

首个纯 docs main 提交只包含文档、许可证和仓库级基础文件；skill 实现在开发分支完成后，经人工审核、CI 与 PR 合入。以上是合并后目标结构。

## 3. 模块边界

- `skill/ai-project-discovery/SKILL.md`：agent 触发入口和高层行为约束。
- `assets/`：生成目标项目时使用的模板，不包含本仓库自身状态。
- `references/`：发现方法、项目类型审核门、角色编排、companion contract、agency-agents 安全模型、可选多分支并行治理能力。
- `scripts/agency_agents.py`：可选磁盘安装/检查工具，只证明磁盘文件状态，不证明运行时角色可调用。
- `scripts/governance_contract.py`：governance contract consumer helper；定位 companion、生成 facts/coverage 骨架、调用 reference evaluator/validator 并渲染 Markdown，不内置治理项清单。
- `tests/`：单元测试和契约测试，使用临时目录，不触碰真实技能库。
- `tools/verify.py`：本仓库统一验证入口。
- `VERSION`、`pyproject.toml` version、`tools/check_version.py`：版本单一权威、镜像元数据和一致性机器检查。
- `archive/project-discovery/`：旧技能冻结归档，仅供回溯，不参与执行。
- `docs/`：本仓库自身治理，不是生成目标项目的模板。
- `governance/`：机器可读 layer-4 治理实例数据（例如 roster 与 authority registry）；不是散文政策权威，政策仍归 `docs/` 中对应文档。


可选多分支并行治理能力是发现/编排层的 opt-in 实现能力：它负责发现并行开发风险、询问用户、实例化分支治理 artifact 并在 coverage extension 中记录项目选择。它不替代 companion contract 的通用 Git/身份/transport 治理，也不硬编码 contract item registry；contract 枚举结果与本能力冲突时必须暂停并走变更控制。

## 4. 技术与依赖

- 开发语言：Python 3.11+（使用标准库 `tomllib`）。
- 开发环境：`uv` 管理 `.venv` 和依赖解析；不得依赖全局 Python 安装开发工具。
- 运行时依赖目标：尽量只使用 Python 标准库，降低 skill 工具安装成本。
- 安装脚本：PowerShell + Bash；Windows 优先 junction，Unix 使用 symlink。

## 5. 安全边界

1. 不读取或复制 `.env`、token、私钥、Windows Credential Manager 秘密值到仓库或文档。
2. `agency_agents.py` 只解析上游 Markdown，不执行上游脚本，不使用 `curl | sh`。
3. 默认使用 pinned upstream commit；浮动上游必须是显式例外。
4. 安装脚本默认只创建链接；卸载默认不删除真实目录副本。
5. CI secrets 不打印；secret scan 是质量门禁之一。

## 6. 归档边界

原 `project-discovery` 会被复制到 `archive/project-discovery/` 作为冻结快照。归档用途：

- 追溯原行为、措辞和测试来源。
- 对比迁移时哪些内容被保留、改写或删除。

归档不是权威实现，不应被 agent 在正常任务中读取；正常行为只以 `skill/ai-project-discovery/` 和 companion skill 为准。用户机器上的原目录不删除。
