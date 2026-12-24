# PRD

## 1. 目标用户与场景

目标用户是使用 Devin、Codex、Claude 或类似 coding agent 的开发者。典型场景：

1. 新项目初始化：需要先做事实发现，再生成项目工作规则和审核门。
2. 既有项目工作流改版：需要保留已有规则、迁移状态和补齐治理。
3. 项目类型不是产品 UI：需要按 CLI/library/backend/skill/文档仓库选择替代验收门。
4. 需要角色/子代理协助：按职责映射真实可用能力，而不是假设第三方角色必然存在。

## 2. 产品目标

- 产出可复用 skill `ai-project-discovery`。
- 将原 `project-discovery` 的发现有价值内容迁移到新架构。
- 遵循 `agents-md-authoring`，避免复制第二套治理真相。
- 通过 governance contract consumer 机制逐项枚举 companion 治理项，防止新项目静默遗漏版本/tag/release、Git、CI、secrets 等关键治理项。
- 用机器验证减少模板占位符、坏链接、秘密泄漏、版本失步、脚本语法和安装行为问题。
- 在发现多分支/worktree/多 agent 并行风险时，提供显式 opt-in 的多分支并行治理能力，而不是默认强加或静默忽略。
- 以仓库为唯一开发源头，支持链接安装到常见 agent skill 目录。

## 3. 范围

### 必做

1. 仓库骨架与自我治理文档。
2. `skill/ai-project-discovery/SKILL.md` 重写。
3. 项目类型到审核门映射。
4. companion governance contract consumer、coverage artifact 与动态渲染审核摘要。
5. 生成目标项目所需模板与 references，包括分发/版本事实发现要求；并行风险适用时提供多分支治理 artifact 模板与 opt-in 编排。
6. 可选 `agency_agents.py` 工具加固：固定上游 commit、显式浮动例外、来源记录。
7. `install.ps1` / `install.sh` 链接安装。
8. `tools/verify.py`、单元测试和 GitHub Actions quality workflow。
9. 原 `project-discovery` 归档到本仓库，且明确冻结/回溯边界。

### 非目标

- 不实现产品 UI、数据库或后端服务。
- 不删除用户机器上的旧 `project-discovery` 目录。
- 不把角色安装器作为核心流程硬依赖。
- 不复制 `agents-md-authoring` 全部模板/规则形成第二治理权威。
- 不在未审核前合并进 main 或替换真实技能库安装。

## 4. 核心流程

1. 读取用户目标、现有 README/docs/Git/代码/测试/CI/相邻代码风格。
2. 输出事实/推断/建议/待确认和证据路径、置信度。
3. 判定项目类型与适用审核门；任何裁剪必须显式记录。
4. 若需要生成/重构 AGENTS 和治理文档，调用或遵循 `agents-md-authoring`。
5. 按项目类型执行审核门；每阶段输出 Review Packet 并停在人工门。
6. 对已批准基线的实质变化建立 CR。

## 5. 验收标准

- skill frontmatter 合法，描述准确，触发边界清晰。
- 模板可实例化且无未替换占位符。
- Markdown 本地链接有效。
- Python 脚本可编译，测试通过。
- 安装脚本在临时 target root 内只创建链接，不复制真实 skill；无 force 时不替换旧副本。
- 生成的项目骨架不把阶段/验证结果写进 AGENTS，而使用 `docs/PROJECT_STATUS.md` 与 `docs/DECISIONS.md`。
- `agency_agents.py` 默认拒绝 floating upstream，除非显式授权参数。
- secrets 扫描通过。
- 首次建项/工作流改版输出逐项枚举 contract items 的 `GOVERNANCE_COVERAGE.json`；公开、分发、安装、库/CLI/skill 或长期维护项目不得静默省略版本/tag/release/CHANGELOG 治理。
- 下游项目显式 opt-in 多分支并行治理后，能实例化 `BRANCHING`、branch ownership registry 与 integration queue；v2 core 未枚举该维度时以 project-specific extension 记录，而不冒充 core/profile obligation。
- 本仓库 `VERSION` 合法且与 `pyproject.toml` version 一致；release tag 检查禁止 `-dev` tag。
- CI workflow 存在且在远端实际运行前不宣称 CI 通过。
