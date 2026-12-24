# INFORMATION_AUTHORITY

本文件指定多文档项目中关键事实的唯一权威来源，防止多点失步。

| 事实 | 权威来源 | 其他位置规则 |
|---|---|---|
| 当前阶段、验证快照、远端核验状态、未决事项 | [PROJECT_STATUS](PROJECT_STATUS.md) | 其他文档只链接或引用，不复制快照 |
| 用户批准、决策理由、替代方案 | [DECISIONS](DECISIONS.md) | 其他文档引用 D 编号 |
| 项目目标、范围、验收标准 | [PRD](PRD.md) | README 只写摘要 |
| 模块边界、目录结构、安全边界 | [ARCHITECTURE](ARCHITECTURE.md) | 其他文档不另写架构版本 |
| 开发命令和 uv 使用方式 | [DEVELOPMENT](DEVELOPMENT.md) | AGENTS 只写原则 |
| 测试策略 | [TEST_PLAN](TEST_PLAN.md) | PROJECT_STATUS 只写实际执行快照 |
| Git 身份、署名、远端传输、分支保护政策 | [GIT_GOVERNANCE](GIT_GOVERNANCE.md) | AGENTS 只放必须立即看到的摘要 |
| 允许身份名单（roster）实例数据 | authority-registry 的 `identity-roster` 条目 | 其他文档只引用逻辑条目，不复制 roster 路径或条目取值 |
| 多分支并行治理政策、active 分支写入边界、integration queue | [BRANCHING](BRANCHING.md) + `docs/branch-ownership.json` + [PROJECT_STATUS](PROJECT_STATUS.md)「集成队列」 | 其他文档只链接或引用，不复制实时顺序或 ownership 表 |
| commit message 规范 | [COMMIT_MESSAGES](COMMIT_MESSAGES.md) | 不在多处复制正则或细则 |
| CI 政策与触发边界 | [CI_CD](CI_CD.md) | workflow 是实际配置，不代表政策全文 |
| 版本号、tag、release 流程 | [VERSIONING](VERSIONING.md) + 根目录 `VERSION` | `pyproject.toml` 只镜像 `VERSION`；CHANGELOG 只记录变更说明 |
| 许可证选择 | [DECISIONS](DECISIONS.md) D-0003 + [LICENSE](../LICENSE) | README/metadata 只声明同一 SPDX ID |
| skill 行为 | `skill/ai-project-discovery/SKILL.md` 及 references | archive 不作为权威 |
| 旧版行为 | `archive/project-discovery/` | 仅供回溯，不指导新行为 |

机器可解析登记见 `governance/authority-registry.json`。
